from __future__ import annotations

import re
from pathlib import Path
from typing import Any


TEXT_SUFFIXES = {
    ".cmd",
    ".json",
    ".md",
    ".ps1",
    ".py",
    ".sh",
    ".sql",
    ".txt",
    ".yaml",
    ".yml",
}
IGNORED_DIRS = {
    ".git",
    "__pycache__",
    ".venv",
    "node_modules",
    "relatorios",
    "scripts/apks",
}
PRIORITY_FILES = {
    "README.md",
    "agent/README.md",
    "agent/comandos-agente.md",
    "agent/prompts-prontos.md",
    "agent/repo_index.json",
    "flows/config.yaml",
    "scripts/run.sh",
    "scripts/flows.txt",
    "scripts/comandos-testes.txt",
}


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9-]+", text.lower()))


def _should_ignore(relative_path: Path) -> bool:
    normalized = str(relative_path).replace("\\", "/")
    for ignored in IGNORED_DIRS:
        if normalized == ignored or normalized.startswith(f"{ignored}/"):
            return True
    return False


def _iter_candidate_files(project_root: Path) -> list[Path]:
    candidates: list[Path] = []
    for path in project_root.rglob("*"):
        if not path.is_file():
            continue
        relative_path = path.relative_to(project_root)
        if _should_ignore(relative_path):
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if path.stat().st_size > 200_000:
            continue
        if path.name == ".agent.local.env":
            continue
        candidates.append(path)
    return candidates


def _extract_snippet(text: str, question_tokens: set[str], max_chars: int = 1600) -> str:
    lines = text.splitlines()
    if not lines:
        return ""

    matching_indexes = []
    for index, line in enumerate(lines):
        if question_tokens.intersection(_tokenize(line)):
            matching_indexes.append(index)

    if not matching_indexes:
        return text[:max_chars].strip()

    selected: list[str] = []
    used_indexes: set[int] = set()
    for hit_index in matching_indexes[:3]:
        start = max(0, hit_index - 2)
        end = min(len(lines), hit_index + 3)
        for current in range(start, end):
            if current in used_indexes:
                continue
            used_indexes.add(current)
            selected.append(lines[current])
            if len("\n".join(selected)) >= max_chars:
                return "\n".join(selected)[:max_chars].strip()

    return "\n".join(selected)[:max_chars].strip()


def _score_file(relative_path: str, content: str, question_tokens: set[str]) -> int:
    path_tokens = _tokenize(relative_path)
    content_tokens = _tokenize(content)
    score = 0
    score += len(question_tokens.intersection(path_tokens)) * 4
    score += len(question_tokens.intersection(content_tokens))
    if relative_path in PRIORITY_FILES:
        score += 1
    return score


def build_project_overview(index_data: dict[str, Any]) -> str:
    lines = [
        "Fonte estrutural: agent/repo_index.json",
        f"Suites totais: {index_data['suite_count']}",
        f"Casos totais: {index_data['case_count']}",
        "Suites cadastradas:",
    ]

    for suite in index_data["suites"]:
        lines.append(
            f"- [{suite['number']:03d}] {suite['name']} | alias={suite['alias']} | casos={len(suite['cases'])} | pasta={suite['path']}"
        )

    return "\n".join(lines)


def _relevant_suites(index_data: dict[str, Any], question_tokens: set[str], limit: int = 3) -> str:
    scored: list[tuple[int, dict[str, Any]]] = []

    for suite in index_data["suites"]:
        suite_text = " ".join(
            [
                suite["name"],
                suite["alias"],
                suite["folder"],
                " ".join(case["title"] for case in suite["cases"]),
            ]
        )
        score = len(question_tokens.intersection(_tokenize(suite_text)))
        if score > 0:
            scored.append((score, suite))

    if not scored:
        return ""

    scored.sort(key=lambda item: (item[0], item[1]["number"]), reverse=True)

    lines = []
    for _, suite in scored[:limit]:
        lines.append(
            f"- [{suite['number']:03d}] {suite['name']} ({suite['alias']}), pasta={suite['path']}, smoke={suite['smoke_file']}"
        )
        case_titles = [case["title"] for case in suite["cases"][:8]]
        if case_titles:
            lines.append(f"  Casos: {', '.join(case_titles)}")

    return "\n".join(lines)


def _file_snippets(project_root: Path, question: str, *, limit: int = 6) -> list[dict[str, str]]:
    question_tokens = _tokenize(question)
    ranked: list[tuple[int, str, str]] = []

    for path in _iter_candidate_files(project_root):
        relative_path = str(path.relative_to(project_root)).replace("\\", "/")
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        score = _score_file(relative_path, content, question_tokens)
        if score <= 0:
            continue

        snippet = _extract_snippet(content, question_tokens)
        if not snippet:
            continue

        ranked.append((score, relative_path, snippet))

    ranked.sort(key=lambda item: (item[0], item[1] in PRIORITY_FILES, item[1]), reverse=True)

    snippets: list[dict[str, str]] = []
    for _, relative_path, snippet in ranked[:limit]:
        snippets.append({"path": relative_path, "snippet": snippet})
    return snippets


def build_chat_context(
    *,
    project_root: Path,
    index_data: dict[str, Any],
    question: str,
    extra_context: str = "",
) -> str:
    question_tokens = _tokenize(question)
    overview = build_project_overview(index_data)
    suite_context = _relevant_suites(index_data, question_tokens)
    snippets = _file_snippets(project_root, question)

    lines = ["Resumo estrutural do projeto:", overview]

    if suite_context:
        lines.extend(["", "Suites mais relacionadas com a pergunta:", suite_context])

    if snippets:
        lines.append("")
        lines.append("Trechos relevantes do repositorio:")
        for item in snippets:
            lines.append(f"Arquivo: {item['path']}")
            lines.append(item["snippet"])
            lines.append("")

    if extra_context.strip():
        lines.extend(["Contexto adicional fornecido pelo usuario:", extra_context.strip()])

    return "\n".join(lines).strip()
