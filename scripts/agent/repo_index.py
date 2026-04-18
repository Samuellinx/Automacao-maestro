from __future__ import annotations

import json
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SUITE_PATTERN = re.compile(r"^(?P<number>\d{3}) - (?P<name>.+)$")
CASE_PATTERN = re.compile(r"^(?P<number>\d{2}) - (?P<title>.+)\.ya?ml$")


def slugify_name(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    ascii_only = normalized.encode("ascii", "ignore").decode("ascii")
    cleaned = re.sub(r"[^A-Za-z0-9]+", "-", ascii_only).strip("-").lower()
    return cleaned or "suite"


def _parse_runflows(smoke_file: Path) -> list[str]:
    runflows: list[str] = []
    for line in smoke_file.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\s*-\s*runFlow:\s*(.+?)\s*$", line)
        if match:
            runflows.append(match.group(1).strip().strip('"').strip("'"))
    return runflows


def _suite_cases(suite_dir: Path) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    for file_path in sorted(suite_dir.glob("*.yaml")):
        match = CASE_PATTERN.match(file_path.name)
        if not match:
            continue
        cases.append(
            {
                "number": int(match.group("number")),
                "title": match.group("title"),
                "filename": file_path.name,
                "path": str(file_path.relative_to(suite_dir.parents[1])).replace("\\", "/"),
            }
        )
    return cases


def build_repo_index(project_root: Path) -> dict[str, Any]:
    flows_dir = project_root / "flows"
    smoke_dir = flows_dir / "Smoke"
    suites: list[dict[str, Any]] = []

    for suite_dir in sorted(flows_dir.iterdir()):
        if not suite_dir.is_dir():
            continue
        match = SUITE_PATTERN.match(suite_dir.name)
        if not match:
            continue

        suite_name = match.group("name")
        alias = slugify_name(suite_name)
        smoke_file = smoke_dir / f"{alias}.yaml"
        smoke_entries = _parse_runflows(smoke_file) if smoke_file.exists() else []

        suites.append(
            {
                "number": int(match.group("number")),
                "name": suite_name,
                "alias": alias,
                "folder": suite_dir.name,
                "path": str(suite_dir.relative_to(project_root)).replace("\\", "/"),
                "smoke_file": str(smoke_file.relative_to(project_root)).replace("\\", "/"),
                "smoke_exists": smoke_file.exists(),
                "smoke_entries": smoke_entries,
                "cases": _suite_cases(suite_dir),
            }
        )

    suites.sort(key=lambda item: item["number"])

    smoke_files = []
    if smoke_dir.exists():
        for smoke_file in sorted(smoke_dir.glob("*.yaml")):
            smoke_files.append(
                {
                    "filename": smoke_file.name,
                    "path": str(smoke_file.relative_to(project_root)).replace("\\", "/"),
                    "runflows": _parse_runflows(smoke_file),
                }
            )

    utilities = [
        str(path.relative_to(project_root)).replace("\\", "/")
        for path in sorted((flows_dir / "Uteis").glob("*.yaml"))
    ]
    shared_actions = [
        str(path.relative_to(project_root)).replace("\\", "/")
        for path in sorted((flows_dir / "_shared" / "actions").glob("*.yaml"))
    ]

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "project_root": str(project_root),
        "suite_count": len(suites),
        "case_count": sum(len(suite["cases"]) for suite in suites),
        "suites": suites,
        "smoke_files": smoke_files,
        "utilities": utilities,
        "shared_actions": shared_actions,
    }


def write_repo_index(index_path: Path, index_data: dict[str, Any]) -> None:
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(
        json.dumps(index_data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def load_repo_index(index_path: Path) -> dict[str, Any]:
    return json.loads(index_path.read_text(encoding="utf-8"))
