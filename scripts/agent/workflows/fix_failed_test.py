from __future__ import annotations

from pathlib import Path

from config import AgentRuntimeConfig
from llm_client import ResponsesClient
from memory import relevant_memory_context
from project_ops import write_text
from prompts import build_fix_failed_test_prompts, format_case_examples, load_standards
from repo_index import load_repo_index


FIX_FAILED_TEST_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "analysis": {"type": "string"},
        "should_update_file": {"type": "boolean"},
        "updated_content": {"type": "string"},
        "validation_command": {"type": "string"},
    },
    "required": ["analysis", "should_update_file", "updated_content", "validation_command"],
}


def run(config: AgentRuntimeConfig, args) -> dict:
    target_path = Path(args.target)
    if not target_path.is_absolute():
        target_path = config.project_root / target_path
    if not target_path.exists():
        raise FileNotFoundError(f"Arquivo alvo nao encontrado: {target_path}")

    failure_text = args.failure_text
    if args.failure_file:
        failure_text = Path(args.failure_file).read_text(encoding="utf-8")
    if not failure_text:
        raise ValueError("Informe --failure-text ou --failure-file.")

    target_content = target_path.read_text(encoding="utf-8")
    standards = load_standards(config.standards_path)
    index_data = load_repo_index(config.index_path)

    target_suite = None
    for suite in index_data["suites"]:
        suite_prefix = (config.project_root / suite["path"]).as_posix()
        if target_path.as_posix().startswith(suite_prefix):
            target_suite = suite
            break

    sibling_examples = target_suite["cases"][-min(len(target_suite["cases"]), args.example_limit) :] if target_suite else []
    examples_text = format_case_examples(sibling_examples, config.project_root)
    learned_context = relevant_memory_context(
        config,
        workflow="fix-failed-test",
        suite=target_suite["alias"] if target_suite else None,
        request_text=f"{failure_text}\n{target_content}",
    )
    system_prompt, user_prompt = build_fix_failed_test_prompts(
        standards=standards,
        learned_context=learned_context,
        target_path=str(target_path.relative_to(config.project_root)).replace("\\", "/"),
        target_content=target_content,
        sibling_examples_text=examples_text,
        failure_text=failure_text,
    )

    response = ResponsesClient(config).complete_json(
        schema_name="maestro_fix_failed_test",
        schema=FIX_FAILED_TEST_SCHEMA,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
    )

    result = {
        "target": str(target_path.relative_to(config.project_root)).replace("\\", "/"),
        "analysis": response["analysis"],
        "validation_command": response["validation_command"],
        "should_update_file": response["should_update_file"],
    }

    if args.apply and response["should_update_file"]:
        write_text(target_path, response["updated_content"].rstrip() + "\n")
        result["applied"] = True
        result["mode"] = "applied"
    elif not args.apply:
        result["updated_content"] = response["updated_content"]
        result["mode"] = "preview"
    else:
        result["mode"] = "skipped"

    return result
