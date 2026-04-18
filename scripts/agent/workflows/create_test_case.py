from __future__ import annotations

from pathlib import Path

from config import AgentRuntimeConfig
from llm_client import ResponsesClient
from memory import relevant_memory_context
from project_ops import (
    create_case_file,
    preview_case_relative_path,
    resolve_suite,
    runner_command_for_flow,
    sync_project_references,
)
from prompts import build_create_case_prompts, format_case_examples, load_standards
from repo_index import load_repo_index


CREATE_CASE_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "case_title": {"type": "string"},
        "summary": {"type": "string"},
        "yaml_content": {"type": "string"},
    },
    "required": ["case_title", "summary", "yaml_content"],
}


def run(config: AgentRuntimeConfig, args) -> dict:
    index_data = load_repo_index(config.index_path)
    suite = resolve_suite(index_data, args.suite)
    standards = load_standards(config.standards_path)
    request_text = f"{args.title}\n{args.goal}"
    learned_context = relevant_memory_context(
        config,
        workflow="create-case",
        suite=suite["alias"],
        request_text=request_text,
    )

    examples = suite["cases"][-min(len(suite["cases"]), args.example_limit) :]
    examples_text = format_case_examples(examples, config.project_root)
    notes = Path(args.notes_file).read_text(encoding="utf-8") if args.notes_file else ""

    system_prompt, user_prompt = build_create_case_prompts(
        standards=standards,
        learned_context=learned_context,
        suite=suite,
        examples_text=examples_text,
        title=args.title,
        goal=args.goal,
        notes=notes,
    )

    response = ResponsesClient(config).complete_json(
        schema_name="maestro_create_case",
        schema=CREATE_CASE_SCHEMA,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
    )

    suite_dir = config.project_root / suite["path"]

    result = {
        "suite": suite["alias"],
        "case_title": response["case_title"],
        "summary": response["summary"],
    }

    if args.apply:
        created_file = create_case_file(suite_dir, response["case_title"], response["yaml_content"])
        sync_project_references(config.project_root, config.index_path)
        created_relative = str(created_file.relative_to(config.project_root)).replace("\\", "/")
        result["created_file"] = created_relative
        result["validation_command"] = runner_command_for_flow(created_relative)
        result["mode"] = "applied"
    else:
        target_relative = preview_case_relative_path(config.project_root, suite_dir, response["case_title"])
        result["target_file"] = target_relative
        result["validation_command"] = runner_command_for_flow(target_relative)
        result["yaml_content"] = response["yaml_content"]
        result["mode"] = "preview"

    return result
