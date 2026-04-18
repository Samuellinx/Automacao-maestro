from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from repo_index import build_repo_index, slugify_name, write_repo_index


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def resolve_suite(index_data: dict[str, Any], identifier: str) -> dict[str, Any]:
    ident = identifier.strip().lower()
    for suite in index_data["suites"]:
        if ident in {
            suite["alias"].lower(),
            suite["name"].lower(),
            suite["folder"].lower(),
            str(suite["number"]),
            f"{suite['number']:03d}",
        }:
            return suite
    raise ValueError(f"Suite nao encontrada: {identifier}")


def next_suite_number(index_data: dict[str, Any]) -> int:
    if not index_data["suites"]:
        return 1
    return max(suite["number"] for suite in index_data["suites"]) + 1


def next_case_number(suite_dir: Path) -> int:
    case_numbers = []
    for file_path in suite_dir.glob("*.yaml"):
        match = re.match(r"^(?P<number>\d{2}) - .+\.ya?ml$", file_path.name)
        if match:
            case_numbers.append(int(match.group("number")))
    return (max(case_numbers) + 1) if case_numbers else 1


def sanitize_case_title(title: str) -> str:
    title = title.strip().replace("/", "-").replace("\\", "-")
    title = re.sub(r"\s+", " ", title)
    title = re.sub(r"[<>:\"|?*]", "", title)
    return title


def build_case_filename(case_number: int, title: str) -> str:
    safe_title = sanitize_case_title(title)
    return f"{case_number:02d} - {safe_title}.yaml"


def preview_case_relative_path(project_root: Path, suite_dir: Path, title: str) -> str:
    case_number = next_case_number(suite_dir)
    filename = build_case_filename(case_number, title)
    return str((suite_dir / filename).relative_to(project_root)).replace("\\", "/")


def runner_command_for_flow(relative_flow_path: str) -> str:
    return f'./scripts/run.sh teste "{relative_flow_path}"'


def create_suite_folder(project_root: Path, number: int, name: str) -> Path:
    folder_name = f"{number:03d} - {name}"
    suite_dir = project_root / "flows" / folder_name
    suite_dir.mkdir(parents=True, exist_ok=False)
    return suite_dir


def create_gitkeep_if_empty(suite_dir: Path) -> None:
    if any(suite_dir.iterdir()):
        return
    write_text(suite_dir / ".gitkeep", "")


def create_case_file(suite_dir: Path, title: str, yaml_content: str) -> Path:
    case_number = next_case_number(suite_dir)
    case_path = suite_dir / build_case_filename(case_number, title)
    if case_path.exists():
        raise FileExistsError(f"O arquivo ja existe: {case_path}")
    write_text(case_path, yaml_content.rstrip() + "\n")
    return case_path


def render_smoke_file(suite: dict[str, Any]) -> str:
    lines = ["appId: com.smartposv2", "---"]
    for case in suite["cases"]:
        lines.append(f"- runFlow: ../{suite['folder']}/{case['filename']}")
    return "\n".join(lines) + "\n"


def render_regressivo(index_data: dict[str, Any]) -> str:
    lines = ["appId: com.smartposv2", "---"]
    for suite in index_data["suites"]:
        for case in suite["cases"]:
            lines.append(f"- runFlow: ../{suite['folder']}/{case['filename']}")
    return "\n".join(lines) + "\n"


def render_config_yaml(index_data: dict[str, Any]) -> str:
    lines = ["flows:"]
    for suite in index_data["suites"]:
        lines.append(f'  - "{suite["folder"]}/*.yaml"')
    return "\n".join(lines) + "\n"


def render_flows_txt(index_data: dict[str, Any], project_root: Path) -> str:
    lines: list[str] = ["ACTIONS"]
    action_dir = project_root / "flows" / "_shared" / "actions"
    for action in sorted(action_dir.glob("*.yaml")):
        lines.append(f"- runFlow: ../_shared/actions/{action.name}")

    lines.extend(["", "CASOS_DE_TESTE"])
    for suite in index_data["suites"]:
        lines.append(f'[{suite["folder"]}]')
        for case in suite["cases"]:
            lines.append(f"- runFlow: ../{suite['folder']}/{case['filename']}")
        lines.append("")

    lines.append("SUITES")
    suite_smoke_names = {f"{suite['alias']}.yaml" for suite in index_data["suites"]}
    for suite in index_data["suites"]:
        lines.append(f"- runFlow: ../Smoke/{suite['alias']}.yaml")
    regressivo = project_root / "flows" / "Smoke" / "regressivo.yaml"
    if regressivo.exists():
        lines.append("- runFlow: ../Smoke/regressivo.yaml")
    for smoke in sorted((project_root / "flows" / "Smoke").glob("*.yaml")):
        if smoke.name in suite_smoke_names or smoke.name == "regressivo.yaml":
            continue
        lines.append(f"- runFlow: ../Smoke/{smoke.name}")

    lines.extend(["", "UTEIS"])
    for util in sorted((project_root / "flows" / "Uteis").glob("*.yaml")):
        lines.append(f"- runFlow: ../Uteis/{util.name}")

    lines.extend(["", "SHARED"])
    for shared in sorted((project_root / "flows" / "_shared").glob("*.yaml")):
        lines.append(f"- runFlow: ../_shared/{shared.name}")

    lines.extend(["", "CONFIG", "- runFlow: ../config.yaml", ""])
    return "\n".join(lines)


def render_comandos_testes(index_data: dict[str, Any], project_root: Path) -> str:
    lines: list[str] = []
    for suite in index_data["suites"]:
        lines.append(suite["name"])
        for case in suite["cases"]:
            lines.append(f'./scripts/run.sh teste "flows/{suite["folder"]}/{case["filename"]}"')
        lines.append("")

    lines.extend(["Uteis"])
    for util in sorted((project_root / "flows" / "Uteis").glob("*.yaml")):
        lines.append(f'./scripts/run.sh teste "flows/Uteis/{util.name}"')

    lines.extend(["", "Smoke (suites)"])
    for suite in index_data["suites"]:
        lines.append(f"./scripts/run.sh suite {suite['alias']}")

    lines.extend(
        [
            "",
            "Regressivo (suite completa)",
            "./scripts/run.sh regressivo",
            "",
            "Modo rapido",
            './scripts/run.sh --fast teste "flows/001 - Ativacao/01 - Ativacao-invalida.yaml"',
            "./scripts/run.sh --fast suite vendas",
            "./scripts/run.sh --fast regressivo",
            "",
            "Modo ultra-rapido",
            './scripts/run.sh --ultra-fast teste "flows/001 - Ativacao/01 - Ativacao-invalida.yaml"',
            "./scripts/run.sh --ultra-fast suite vendas",
            "./scripts/run.sh --ultra-fast regressivo",
            "./scripts/ultra-fast-html.sh suite vendas",
            "./scripts/ultra-fast-html.sh regressivo",
            "./scripts/ultra-fast-pdf.sh suite vendas",
            "./scripts/ultra-fast-pdf.sh regressivo",
            "",
            "Relatorios",
            "./scripts/report-pdf.sh regressivo",
            "",
            "SQL direto",
            'py scripts/autosystem.py exec --sql "select 1"',
            'py scripts/autosystem.py exec --sql "update tabela set coluna = \'valor\' where id = 1"',
            'py scripts/autosystem.py --host localhost --db SmartPOS_automacao --user postgres --password postgres --port 5432 exec --sql "select 1"',
            "",
            "SQL direto (arquivos)",
        ]
    )

    for sql_file in sorted((project_root / "scripts" / "sql").glob("*.sql")):
        lines.append(f'py scripts/autosystem.py exec --sql "$(cat scripts/sql/{sql_file.name})"')

    lines.append("")
    return "\n".join(lines)


def sync_run_sh_suites(run_sh_path: Path, index_data: dict[str, Any]) -> None:
    suite_aliases = [suite["alias"] for suite in index_data["suites"]]
    text = read_text(run_sh_path)

    suite_usage = "|".join(suite_aliases)
    text = re.sub(
        r"(\./scripts/run\.sh \[--fast\] suite <)[^>]+(>)",
        rf"\1{suite_usage}\2",
        text,
        count=1,
    )

    resolver_lines = []
    for suite in index_data["suites"]:
        resolver_lines.append(f'        {suite["alias"]}) echo "flows/Smoke/{suite["alias"]}.yaml" ;;')
    replacement = "\n".join(resolver_lines)
    text = re.sub(
        r"(\n    suite\)\n      if \[\[ -z \"\$\{value\}\" \]\]; then\n        echo \"Informe a suite\.\" >&2\n        return 1\n      fi\n\n      case \"\$\{value,,\}\" in\n)(.*?)(\n        \*\)\n          echo \"Suite invalida: \$\{value\}\" >&2\n          return 1\n          ;;\n      esac)",
        lambda match: match.group(1) + replacement + match.group(3),
        text,
        count=1,
        flags=re.S,
    )

    write_text(run_sh_path, text)


def sync_project_references(project_root: Path, index_path: Path) -> dict[str, Any]:
    index_data = build_repo_index(project_root)
    write_repo_index(index_path, index_data)

    smoke_dir = project_root / "flows" / "Smoke"
    for suite in index_data["suites"]:
        suite_smoke = smoke_dir / f"{suite['alias']}.yaml"
        write_text(suite_smoke, render_smoke_file(suite))

    write_text(smoke_dir / "regressivo.yaml", render_regressivo(index_data))
    write_text(project_root / "flows" / "config.yaml", render_config_yaml(index_data))
    write_text(project_root / "scripts" / "flows.txt", render_flows_txt(index_data, project_root))
    write_text(
        project_root / "scripts" / "comandos-testes.txt",
        render_comandos_testes(index_data, project_root),
    )
    sync_run_sh_suites(project_root / "scripts" / "run.sh", index_data)
    return index_data


def suite_creation_preview(index_data: dict[str, Any], name: str, number: int | None, alias: str | None) -> dict:
    resolved_number = number or next_suite_number(index_data)
    resolved_alias = alias or slugify_name(name)
    return {
        "number": resolved_number,
        "name": name,
        "alias": resolved_alias,
        "folder": f"{resolved_number:03d} - {name}",
        "smoke_file": f"flows/Smoke/{resolved_alias}.yaml",
    }
