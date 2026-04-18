from __future__ import annotations

from config import AgentRuntimeConfig
from project_ops import create_gitkeep_if_empty, create_suite_folder, suite_creation_preview, sync_project_references
from repo_index import load_repo_index


def run(config: AgentRuntimeConfig, args) -> dict:
    index_data = load_repo_index(config.index_path)
    preview = suite_creation_preview(index_data, args.name, args.number, args.alias)

    if not args.apply:
        return {"mode": "preview", "suite": preview}

    suite_dir = create_suite_folder(config.project_root, preview["number"], preview["name"])
    create_gitkeep_if_empty(suite_dir)
    sync_project_references(config.project_root, config.index_path)

    return {
        "mode": "applied",
        "suite": preview,
        "created_path": str(suite_dir.relative_to(config.project_root)).replace("\\", "/"),
        "summary": f"Suite {preview['alias']} criada e referencias sincronizadas.",
    }
