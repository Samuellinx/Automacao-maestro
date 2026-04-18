from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parent))

from config import load_runtime_config
from llm_client import LLMClientError
from memory import (
    append_chat_turn,
    ensure_memory_store,
    memory_report,
    new_action_id,
    record_action,
    record_feedback,
    summarize_args,
    synthesize_lessons,
)
from project_ops import sync_project_references
from repo_index import build_repo_index, write_repo_index
from workflows import create_suite, create_test_case, fix_failed_test, project_chat, video_to_tests


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Agente local para criacao e manutencao dos testes Maestro deste repositorio."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("build-index", help="Gera agent/repo_index.json a partir da estrutura atual.")
    sub.add_parser(
        "sync-references",
        help="Reconstroi smoke, regressivo, config e arquivos auxiliares a partir do filesystem.",
    )
    sub.add_parser("rebuild-lessons", help="Regera o resumo de aprendizados a partir dos logs.")

    memory_parser = sub.add_parser("show-memory", help="Mostra a memoria recente do agente.")
    memory_parser.add_argument("--workflow", help="Filtra por workflow.")
    memory_parser.add_argument("--suite", help="Filtra por suite.")
    memory_parser.add_argument("--limit", type=int, default=10, help="Quantidade de itens.")

    feedback_parser = sub.add_parser("record-feedback", help="Registra feedback humano para uma acao anterior.")
    feedback_parser.add_argument("--action-id", required=True, help="ID da acao retornado pelo agente.")
    feedback_parser.add_argument(
        "--verdict",
        required=True,
        choices=["accepted", "rejected", "improve"],
        help="Resultado humano da acao.",
    )
    feedback_group = feedback_parser.add_mutually_exclusive_group(required=True)
    feedback_group.add_argument("--notes", help="Observacao curta do feedback.")
    feedback_group.add_argument("--notes-file", help="Arquivo de texto com o feedback.")

    suite_parser = sub.add_parser("create-suite", help="Cria uma nova suite numerada.")
    suite_parser.add_argument("--name", required=True, help="Nome visivel da suite.")
    suite_parser.add_argument("--number", type=int, help="Numero da suite. Se omitido, usa o proximo.")
    suite_parser.add_argument("--alias", help="Alias usado em flows/Smoke e no run.sh.")
    suite_parser.add_argument("--apply", action="store_true", help="Aplica as alteracoes no projeto.")

    case_parser = sub.add_parser("create-case", help="Gera um novo caso via LLM para uma suite existente.")
    case_parser.add_argument("--suite", required=True, help="Alias, nome ou numero da suite.")
    case_parser.add_argument("--title", required=True, help="Titulo desejado para o novo caso.")
    case_parser.add_argument("--goal", required=True, help="Objetivo funcional do caso.")
    case_parser.add_argument("--notes-file", help="Arquivo .md/.txt com notas extras.")
    case_parser.add_argument("--example-limit", type=int, default=3, help="Quantidade de exemplos da suite.")
    case_parser.add_argument("--apply", action="store_true", help="Escreve o arquivo e sincroniza referencias.")

    video_parser = sub.add_parser(
        "video-to-tests",
        help="Transforma notas/transcricao de video em varios casos de teste via LLM.",
    )
    video_parser.add_argument("--suite", required=True, help="Alias, nome ou numero da suite.")
    video_parser.add_argument("--notes-file", required=True, help="Arquivo com notas ou transcricao.")
    video_parser.add_argument("--example-limit", type=int, default=3, help="Quantidade de exemplos da suite.")
    video_parser.add_argument("--apply", action="store_true", help="Escreve os arquivos e sincroniza referencias.")

    fix_parser = sub.add_parser("fix-failed-test", help="Analisa uma falha e sugere correcao para um arquivo.")
    fix_parser.add_argument("--target", required=True, help="Arquivo YAML alvo.")
    fix_group = fix_parser.add_mutually_exclusive_group(required=True)
    fix_group.add_argument("--failure-text", help="Texto bruto da falha.")
    fix_group.add_argument("--failure-file", help="Arquivo contendo a falha.")
    fix_parser.add_argument("--example-limit", type=int, default=3, help="Quantidade de exemplos correlatos.")
    fix_parser.add_argument("--apply", action="store_true", help="Escreve a correcao no arquivo alvo.")

    chat_parser = sub.add_parser("chat", help="Responde perguntas sobre o projeto com contexto local.")
    chat_parser.add_argument("--question", required=True, help="Pergunta sobre o projeto.")
    chat_parser.add_argument("--session-id", help="ID opcional para manter historico de conversa.")
    chat_parser.add_argument(
        "--history-limit",
        type=int,
        default=6,
        help="Quantidade de trocas anteriores reaproveitadas na sessao.",
    )
    chat_parser.add_argument("--context-file", help="Arquivo .txt/.md opcional com contexto adicional.")
    chat_parser.add_argument(
        "--plain",
        action="store_true",
        help="Imprime a resposta formatada em texto em vez de JSON.",
    )

    return parser


def _print_chat_plain(result: dict) -> None:
    print(result["answer"])


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    config = load_runtime_config()
    ensure_memory_store(config)
    action_id = new_action_id()

    try:
        if args.command != "build-index" and not config.index_path.exists():
            index_data = build_repo_index(config.project_root)
            write_repo_index(config.index_path, index_data)

        if args.command == "build-index":
            index_data = build_repo_index(config.project_root)
            write_repo_index(config.index_path, index_data)
            result = {
                "action_id": action_id,
                "mode": "applied",
                "summary": "Indice do repositorio atualizado.",
                "suite_count": index_data["suite_count"],
                "case_count": index_data["case_count"],
            }
            record_action(
                config,
                action_id=action_id,
                workflow="build-index",
                inputs=summarize_args(args),
                status="applied",
                result=result,
            )
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0

        if args.command == "sync-references":
            index_data = sync_project_references(config.project_root, config.index_path)
            result = {
                "action_id": action_id,
                "mode": "applied",
                "summary": "Referencias do projeto resincronizadas.",
                "suite_count": index_data["suite_count"],
                "case_count": index_data["case_count"],
            }
            record_action(
                config,
                action_id=action_id,
                workflow="sync-references",
                inputs=summarize_args(args),
                status="applied",
                result=result,
            )
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0

        if args.command == "rebuild-lessons":
            content = synthesize_lessons(config)
            result = {
                "action_id": action_id,
                "mode": "applied",
                "summary": "Licoes do agente regeneradas.",
                "lessons_path": str(config.lessons_path.relative_to(config.project_root)).replace("\\", "/"),
                "content": content,
            }
            record_action(
                config,
                action_id=action_id,
                workflow="rebuild-lessons",
                inputs=summarize_args(args),
                status="applied",
                result={"summary": result["summary"], "lessons_path": result["lessons_path"]},
            )
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0

        if args.command == "show-memory":
            result = {
                "action_id": action_id,
                "mode": "preview",
                **memory_report(
                    config,
                    workflow=args.workflow,
                    suite=args.suite,
                    limit=args.limit,
                ),
            }
            record_action(
                config,
                action_id=action_id,
                workflow="show-memory",
                inputs=summarize_args(args),
                status="preview",
                result={"summary": "Memoria consultada."},
            )
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0

        if args.command == "record-feedback":
            notes = args.notes
            if args.notes_file:
                notes = Path(args.notes_file).read_text(encoding="utf-8")
            result = record_feedback(
                config,
                action_id=args.action_id,
                verdict=args.verdict,
                notes=notes or "",
            )
            result["feedback_for_action_id"] = args.action_id
            result["action_id"] = action_id
            record_action(
                config,
                action_id=action_id,
                workflow="record-feedback",
                inputs=summarize_args(args),
                status="applied",
                result={"summary": f"Feedback {args.verdict} registrado para {args.action_id}."},
            )
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0

        if args.command == "create-suite":
            result = create_suite.run(config, args)
            status = "applied" if result.get("mode") == "applied" else "preview"
            result["action_id"] = action_id
            record_action(
                config,
                action_id=action_id,
                workflow="create-suite",
                inputs=summarize_args(args),
                status=status,
                result=result,
            )
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0

        if args.command == "create-case":
            result = create_test_case.run(config, args)
            status = "applied" if result.get("mode") == "applied" else "preview"
            result["action_id"] = action_id
            record_action(
                config,
                action_id=action_id,
                workflow="create-case",
                inputs=summarize_args(args),
                status=status,
                result=result,
            )
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0

        if args.command == "video-to-tests":
            result = video_to_tests.run(config, args)
            status = "applied" if result.get("mode") == "applied" else "preview"
            result["action_id"] = action_id
            record_action(
                config,
                action_id=action_id,
                workflow="video-to-tests",
                inputs=summarize_args(args),
                status=status,
                result=result,
            )
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0

        if args.command == "fix-failed-test":
            result = fix_failed_test.run(config, args)
            mode = result.get("mode")
            if mode == "applied":
                status = "applied"
            elif mode == "preview":
                status = "preview"
            else:
                status = "success"
            result["action_id"] = action_id
            record_action(
                config,
                action_id=action_id,
                workflow="fix-failed-test",
                inputs=summarize_args(args),
                status=status,
                result=result,
            )
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0

        if args.command == "chat":
            result = project_chat.run(config, args)
            result["action_id"] = action_id
            record_action(
                config,
                action_id=action_id,
                workflow="chat",
                inputs=summarize_args(args),
                status="success",
                result=result,
            )
            if args.session_id:
                append_chat_turn(
                    config,
                    session_id=args.session_id,
                    question=args.question,
                    summary=result.get("summary", ""),
                    answer=result["answer"],
                    references=result["references"],
                    self_review=result.get("self_review", ""),
                    improvement_suggestions=result.get("improvement_suggestions", []),
                    memory_note=result.get("memory_note", ""),
                    action_id=action_id,
                )
            if args.plain:
                _print_chat_plain(result)
            else:
                print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0
    except (ValueError, FileNotFoundError, FileExistsError, LLMClientError) as exc:
        record_action(
            config,
            action_id=action_id,
            workflow=args.command,
            inputs=summarize_args(args),
            status="failed",
            error=str(exc),
        )
        print(f"ERRO: {exc}", file=sys.stderr)
        return 1

    print(f"Comando nao suportado: {args.command}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
