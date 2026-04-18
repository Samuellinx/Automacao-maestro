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
from prompts import build_video_to_tests_prompts, format_case_examples, load_standards
from repo_index import load_repo_index


VIDEO_TO_TESTS_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "suite_summary": {"type": "string"},
        "cases": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "case_title": {"type": "string"},
                    "goal": {"type": "string"},
                    "yaml_content": {"type": "string"},
                },
                "required": ["case_title", "goal", "yaml_content"],
            },
        },
    },
    "required": ["suite_summary", "cases"],
}


def run(config: AgentRuntimeConfig, args) -> dict:
    index_data = load_repo_index(config.index_path)
    suite = resolve_suite(index_data, args.suite)
    standards = load_standards(config.standards_path)
    notes = Path(args.notes_file).read_text(encoding="utf-8")
    learned_context = relevant_memory_context(
        config,
        workflow="video-to-tests",
        suite=suite["alias"],
        request_text=notes,
    )

    examples = suite["cases"][-min(len(suite["cases"]), args.example_limit) :]
    examples_text = format_case_examples(examples, config.project_root)
    system_prompt, user_prompt = build_video_to_tests_prompts(
        standards=standards,
        learned_context=learned_context,
        suite=suite,
        examples_text=examples_text,
        notes=notes,
    )

    response = ResponsesClient(config).complete_json(
        schema_name="maestro_video_to_tests",
        schema=VIDEO_TO_TESTS_SCHEMA,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
    )

    result = {
        "suite": suite["alias"],
        "suite_summary": response["suite_summary"],
        "cases": response["cases"],
    }

    if args.apply:
        suite_dir = config.project_root / suite["path"]
        created_files = []
        for case in response["cases"]:
            created_path = create_case_file(suite_dir, case["case_title"], case["yaml_content"])
            created_relative = str(created_path.relative_to(config.project_root)).replace("\\", "/")
            case["created_file"] = created_relative
            case["validation_command"] = runner_command_for_flow(created_relative)
            created_files.append(created_relative)
        sync_project_references(config.project_root, config.index_path)
        result["created_files"] = created_files
        result["mode"] = "applied"
    else:
        suite_dir = config.project_root / suite["path"]
        preview_commands = []
        for case in response["cases"]:
            target_relative = preview_case_relative_path(config.project_root, suite_dir, case["case_title"])
            case["target_file"] = target_relative
            case["validation_command"] = runner_command_for_flow(target_relative)
            preview_commands.append(case["validation_command"])
        result["validation_commands"] = preview_commands
        result["mode"] = "preview"

    return result
