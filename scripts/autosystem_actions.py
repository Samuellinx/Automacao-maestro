#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import argparse
import psycopg2
from typing import Dict, List, Callable


# -------------------------
# Conexão AutoSystem
# -------------------------
def connect():
    return psycopg2.connect(
        host=os.getenv("AS3_HOST", "localhost"),
        database=os.getenv("AS3_DB", "AutomacaoSmart"),
        user=os.getenv("AS3_USER", "postgres"),
        password=os.getenv("AS3_PASSWORD", "postgres"),
        port=int(os.getenv("AS3_PORT", "5432")),
    )


def exec_many(conn, statements: List[str]) -> None:
    with conn.cursor() as cur:
        for sql in statements:
            cur.execute(sql)
    conn.commit()


def _get_config_columns(conn) -> set:
    with conn.cursor() as cur:
        cur.execute(
            "select column_name from information_schema.columns where table_name='config';"
        )
        return {row[0] for row in cur.fetchall()}


def _insert_login_config(conn, value: str) -> None:
    cols = _get_config_columns(conn)
    extras: List[str] = []
    if "estacao" in cols:
        extras.append("estacao")
    if "usuario" in cols:
        extras.append("usuario")

    insert_cols = ["empresa", "chave", "tipo", "valor", "descricao", "grid"] + extras
    distinct_cols = ["empresa"] + extras
    select_distinct = f"select distinct {', '.join(distinct_cols)} from config"

    select_list = [
        "empresa",
        "'smartpos_tef_login'",
        "'boolean'",
        f"'{value}'",
        "''",
        "1::int8",
    ] + extras

    sql = (
        f"insert into config ({', '.join(insert_cols)}) "
        f"select {', '.join(select_list)} from ({select_distinct}) c;"
    )
    exec_many(conn, [sql])


# -------------------------
# Actions (seus comandos)
# -------------------------
def actions() -> Dict[str, Callable[[psycopg2.extensions.connection, argparse.Namespace], None]]:
    def simple(sqls: List[str]):
        def _run(conn, args):
            exec_many(conn, sqls)
        return _run

    def prepara_linx_smart_order(conn, args):
        ip_local = os.getenv("IP_LOCAL", "127.0.0.1")
        with conn.cursor() as cur:
            cur.execute(
                """
                update terminal
                   set ip = %s
                 where grid in (
                       select terminal
                         from smartpostef_config
                        where coalesce(modo_gerenciamento_comandas, false)
                          and terminal is not null
                          and not coalesce(inativo, false)
                 );
                """,
                (ip_local,),
            )
            cur.execute(
                """
                update smartpostef_config
                   set modo_gerenciamento_comandas = true
                 where terminal in (
                       select terminal
                         from smartpostef_config
                        where coalesce(modo_gerenciamento_comandas, false)
                          and terminal is not null
                          and not coalesce(inativo, false)
                 );
                """
            )
            cur.execute(
                """
                update caixa_conf cc
                   set permite_visualizacao_comanda = true
                  from smartpostef_config sptc
                 where cc.conta = sptc.conta
                   and coalesce(sptc.modo_gerenciamento_comandas, false)
                   and sptc.terminal is not null
                   and not coalesce(sptc.inativo, false);
                """
            )
        conn.commit()

    return {
        "AberturaCaixa": simple([
            "insert into caixa (data, turno, conta, pessoa, usuario, empresa, abertura) "
            "values (now(),"
            "(select coalesce(max(turno),0)+1 from caixa GROUP by caixa.data order by caixa.data desc limit 1), "
            "'1.1.2.1', '3509476', 'Samuel', '1', now());"
        ]),
        "FechamentoCaixa": simple([
            "update caixa set fechamento=now() where fechamento is null;"
        ]),

        "SolicitaLoginSmart": simple([
            "delete from config where chave='smartpos_tef_login';",
            "insert into config (empresa,chave,tipo,valor,descricao,grid) "
            "select distinct empresa, 'smartpos_tef_login','boolean','TRUE','',1::int8 "
            "from config;"
        ]),
        "NaoSolicitaLoginSmart": simple([
            "delete from config where chave='smartpos_tef_login';",
            "insert into config (empresa,chave,tipo,valor,descricao,grid) "
            "select distinct empresa, 'smartpos_tef_login','boolean','FALSE','',1::int8 "
            "from config;"
        ]),

        "NaoPermiteEstoqueNegativo": simple([
            "delete from config where chave='smartpos_tef_estoque';",
            "insert into config (empresa,chave,tipo,valor,descricao,grid) "
            "values ('1','smartpos_tef_estoque','boolean','TRUE','','1');"
        ]),
        "PermiteEstoqueNegativo": simple([
            "delete from config where chave='smartpos_tef_estoque';"
        ]),

        "EstoqueNegativoProdutoSim": simple([
            "update produto set estoque_negativo='1' where codigo='555';"
        ]),
        "EstoqueNegativoProdutoNao": simple([
            "update produto set estoque_negativo='2' where codigo='555';"
        ]),

        "BloqueioRegradePreco": simple([
            "delete from config where chave='smartpos_tef_bloqueio_regra_preco';",
            "insert into config (empresa,chave,tipo,valor,descricao,grid) "
            "values ('1','smartpos_tef_bloqueio_regra_preco','boolean','TRUE','','1');"
        ]),
        "AtivaRegradePreco": simple([
            "delete from config where chave='smartpos_tef_bloqueio_regra_preco';"
        ]),

        "HabilitaAgrupamentoCx": simple([
            "insert into config (chave,tipo,valor,empresa,usuario,estacao) "
            "values ('smartpos_tef_movto_usuario','boolean','TRUE',1::int8,NULL,NULL);"
        ]),
        "DesabilitaAgrupamentoCx": simple([
            "delete from config where chave='smartpos_tef_movto_usuario' and empresa=1;"
        ]),

        "HabilitaAgrupamentoCxSenha": simple([
            "insert into config (empresa,chave,tipo,valor) "
            "values ('1','smartpos_tef_movto_usuario_senha','boolean','TRUE');"
        ]),
        "DesabilitaAgrupamentoCxSenha": simple([
            "delete from config where chave='smartpos_tef_movto_usuario_senha';"
        ]),

        "HabilitaFormaPagtoDinheiro": simple([
            "update config set valor='[{\"id\": 1}, {\"id\": 2}, {\"id\": 3}]' "
            "where chave='smartpos_tef_forma_pgto' and empresa=1;"
        ]),
        "DesabilitaFormaPagtoDinheiro": simple([
            "update config set valor='[{\"id\": 2}, {\"id\": 3}]' "
            "where chave='smartpos_tef_forma_pgto' and empresa=1;"
        ]),
        "HabilitaFormasPagtos": simple([
            "update config set valor='[{\"id\": 1}, {\"id\": 2}, {\"id\": 3}, {\"id\": 4}]' "
            "where chave='smartpos_tef_forma_pgto' and empresa=1;"
        ]),
        "HabilitaFormaPagtoQRLinx": simple([
            "update config set valor='[{\"id\": 1}, {\"id\": 2}, {\"id\": 3}, {\"id\": 7}]' "
            "where chave='smartpos_tef_forma_pgto' and empresa=1;"
        ]),
        # "DesabilitaFormaPagtoPrazo" na prática chama HabilitaFormaPagtoDinheiro
        "DesabilitaFormaPagtoPrazo": simple([
            "update config set valor='[{\"id\": 1}, {\"id\": 2}, {\"id\": 3}]' "
            "where chave='smartpos_tef_forma_pgto' and empresa=1;"
        ]),

        "HabilitaFormaOutrasPix": simple([
            "insert into config (empresa,chave,tipo,valor) "
            "values ('1','smartpos_tef_outra_pgto','string','[{\"codigo\": 190, \"id\": 7}]');"
        ]),
        "DesabilitaFormaOutras": simple([
            "delete from config where chave='smartpos_tef_outra_pgto' and empresa=1;"
        ]),

        "HabilitaCombustivel": simple([
            "insert into config (empresa,chave,tipo,valor) "
            "values ('1','smartpos_tef_abast','boolean','TRUE');"
        ]),
        "DesabilitaCombustivel": simple([
            "delete from config where chave='smartpos_tef_abast' and empresa=1;"
        ]),
        "InserirCombustivel": simple([
            "insert into abastecimento (bico,quantidade,preco_unit,valor,hora,encerrante_inicial,encerrante) "
            "values ('04', 5, 5, 5, now(), 1, 5);"
        ]),

        "AtivaProdutosSemEAN": simple([
            "insert into config (empresa,chave,tipo,valor) "
            "values ('1','smartpos_tef_sem_codigo_barra','boolean','TRUE');"
        ]),
        "DesativaProdutosSemEAN": simple([
            "delete from config where chave='smartpos_tef_sem_codigo_barra' and empresa=1;"
        ]),

        "BaixaCombustivelDataHabilitado": simple([
            "insert into config (empresa,chave,tipo,valor) "
            "values ('1','smartpos_tef_bloqueio_baixa_abast','boolean','TRUE');"
        ]),
        "BaixaCombustivelDataDesabilitado": simple([
            "delete from config where chave='smartpos_tef_bloqueio_baixa_abast' and empresa=1;"
        ]),

        "HabilitaProdutos": simple([
            "insert into config (empresa,chave,tipo,valor) "
            "values ('1','smartpos_tef_produto','boolean','TRUE');"
        ]),
        "DesabilitaProdutos": simple([
            "delete from config where chave='smartpos_tef_produto' and empresa=1;"
        ]),
        "PreparaLinxSmartOrder": prepara_linx_smart_order,
    }


# -------------------------
# Cliente Ativa/Desativa {campo}
# Segurança: whitelist de campos
# -------------------------
ALLOWED_PESSOA_FIELDS = {
    # coloque aqui os campos reais que vocês usam
    # exemplos:
    "bloqueado",
    "inativo",
    "permite_credito",
    "permite_debito",
}


def action_cliente_ativa(conn, args):
    campo = args.campo
    if campo not in ALLOWED_PESSOA_FIELDS:
        raise ValueError(f"Campo nao permitido: {campo}. Atualize ALLOWED_PESSOA_FIELDS.")
    exec_many(conn, [f"update pessoa set {campo}='TRUE' where cpf='54.429.788/0001-85';"])


def action_cliente_desativa(conn, args):
    campo = args.campo
    if campo not in ALLOWED_PESSOA_FIELDS:
        raise ValueError(f"Campo nao permitido: {campo}. Atualize ALLOWED_PESSOA_FIELDS.")
    exec_many(conn, [f"update pessoa set {campo}='FALSE' where cpf='54.429.788/0001-85';"])


def main():
    parser = argparse.ArgumentParser(description="Acoes AutoSystem (Postgres) para preparar dados antes/depois de flows Maestro.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="Lista actions disponiveis.")
    p_run = sub.add_parser("run", help="Executa 1 ou mais actions (em ordem).")
    p_run.add_argument("names", nargs="+", help="Nomes das actions. Ex: AberturaCaixa SolicitaLoginSmart")

    p_ca = sub.add_parser("cliente-ativa", help="Cliente Ativa <campo> (whitelist).")
    p_ca.add_argument("--campo", required=True)

    p_cd = sub.add_parser("cliente-desativa", help="Cliente Desativa <campo> (whitelist).")
    p_cd.add_argument("--campo", required=True)

    args = parser.parse_args()

    act = actions()

    if args.cmd == "list":
        for name in sorted(list(act.keys()) + ["ClienteAtiva", "ClienteDesativa"]):
            print(name)
        return 0

    conn = None
    try:
        conn = connect()

        if args.cmd == "run":
            for name in args.names:
                if name not in act:
                    raise KeyError(f"Action desconhecida: {name}")
                act[name](conn, args)
                print(f"OK: {name}")
            return 0

        if args.cmd == "cliente-ativa":
            action_cliente_ativa(conn, args)
            print("OK: ClienteAtiva")
            return 0

        if args.cmd == "cliente-desativa":
            action_cliente_desativa(conn, args)
            print("OK: ClienteDesativa")
            return 0

        return 2

    except Exception as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 1

    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
