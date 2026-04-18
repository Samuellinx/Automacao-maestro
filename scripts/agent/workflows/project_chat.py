from __future__ import annotations

from pathlib import Path

from config import AgentRuntimeConfig
from llm_client import ResponsesClient
from memory import load_chat_history, relevant_memory_context
from project_context import build_chat_context
from prompts import build_project_chat_prompts, format_chat_history, load_standards
from repo_index import load_repo_index


PROJECT_CHAT_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "summary": {"type": "string"},
        "answer": {"type": "string"},
        "references": {
            "type": "array",
            "items": {"type": "string"},
        },
        "follow_up_suggestions": {
            "type": "array",
            "items": {"type": "string"},
        },
        "self_review": {"type": "string"},
        "improvement_suggestions": {
            "type": "array",
            "items": {"type": "string"},
        },
        "memory_note": {"type": "string"},
    },
    "required": [
        "summary",
        "answer",
        "references",
        "follow_up_suggestions",
        "self_review",
        "improvement_suggestions",
        "memory_note",
    ],
}


def run(config: AgentRuntimeConfig, args) -> dict:
    standards = load_standards(config.standards_path)
    index_data = load_repo_index(config.index_path)
    extra_context = Path(args.context_file).read_text(encoding="utf-8") if args.context_file else ""
    learned_context = relevant_memory_context(
        config,
        workflow="chat",
        suite=None,
        request_text=args.question,
    )

    history_items = (
        load_chat_history(
            config,
            session_id=args.session_id,
            limit=args.history_limit,
        )
        if args.session_id
        else []
    )

    project_context = build_chat_context(
        project_root=config.project_root,
        index_data=index_data,
        question=args.question,
        extra_context=extra_context,
    )

    system_prompt, user_prompt = build_project_chat_prompts(
        standards=standards,
        learned_context=learned_context,
        chat_history=format_chat_history(history_items),
        project_context=project_context,
        question=args.question,
    )

    response = ResponsesClient(config).complete_json(
        schema_name="maestro_project_chat",
        schema=PROJECT_CHAT_SCHEMA,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
    )

    return {
        "mode": "success",
        "question": args.question,
        "session_id": args.session_id,
        "summary": response["summary"],
        "answer": response["answer"],
        "references": response["references"],
        "follow_up_suggestions": response["follow_up_suggestions"],
        "self_review": response["self_review"],
        "improvement_suggestions": response["improvement_suggestions"],
        "memory_note": response["memory_note"],
    }
