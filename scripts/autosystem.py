#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import argparse
import psycopg2


def get_connection_autosystem(
    host: str,
    database: str,
    user: str,
    password: str,
    port: int,
):
    return psycopg2.connect(
        host=host,
        database=database,
        user=user,
        password=password,
        port=port,
    )


def exec_sql(conn, sql: str):
    with conn.cursor() as cursor:
        cursor.execute(sql)
    conn.commit()


def main():
    parser = argparse.ArgumentParser(
        description="Utilitarios do banco AutoSystem (Postgres) para uso com Maestro"
    )

    # Defaults podem vir do env (bom para Maestro/run.sh)
    parser.add_argument("--host", default=os.getenv("AS3_HOST", "localhost"))
    parser.add_argument("--db", default=os.getenv("AS3_DB", "AutomacaoSmart"))
    parser.add_argument("--user", default=os.getenv("AS3_USER", "postgres"))
    parser.add_argument("--password", default=os.getenv("AS3_PASSWORD", "postgres"))
    parser.add_argument("--port", type=int, default=int(os.getenv("AS3_PORT", "5432")))

    sub = parser.add_subparsers(dest="cmd", required=True)

    p_exec = sub.add_parser("exec", help="Executa um SQL (INSERT/UPDATE/DELETE/DDL).")
    p_exec.add_argument("--sql", required=True, help="SQL para executar. Use aspas.")

    args = parser.parse_args()

    conn = None
    try:
        conn = get_connection_autosystem(
            host=args.host,
            database=args.db,
            user=args.user,
            password=args.password,
            port=args.port,
        )

        if args.cmd == "exec":
            exec_sql(conn, args.sql)
            print("OK: SQL executado com sucesso.")
        else:
            print("Comando nao implementado.")
            return 2

        return 0

    except Exception as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 1

    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
