from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
AGENT_ROOT = PROJECT_ROOT / "agent"
INDEX_PATH = AGENT_ROOT / "repo_index.json"
STANDARDS_PATH = AGENT_ROOT / "standards.md"
MEMORY_ROOT = AGENT_ROOT / "memory"
ACTION_LOG_PATH = MEMORY_ROOT / "actions.jsonl"
FEEDBACK_LOG_PATH = MEMORY_ROOT / "feedback.jsonl"
LESSONS_PATH = MEMORY_ROOT / "lessons.md"
CHAT_HISTORY_ROOT = MEMORY_ROOT / "chat"


@dataclass(frozen=True)
class AgentRuntimeConfig:
    project_root: Path
    agent_root: Path
    index_path: Path
    standards_path: Path
    memory_root: Path
    action_log_path: Path
    feedback_log_path: Path
    lessons_path: Path
    chat_history_root: Path
    model: str
    api_key: str | None
    base_url: str
    request_timeout: int
    max_output_tokens: int


def load_runtime_config() -> AgentRuntimeConfig:
    return AgentRuntimeConfig(
        project_root=PROJECT_ROOT,
        agent_root=AGENT_ROOT,
        index_path=INDEX_PATH,
        standards_path=STANDARDS_PATH,
        memory_root=MEMORY_ROOT,
        action_log_path=ACTION_LOG_PATH,
        feedback_log_path=FEEDBACK_LOG_PATH,
        lessons_path=LESSONS_PATH,
        chat_history_root=CHAT_HISTORY_ROOT,
        model=os.getenv("OPENAI_MODEL", "gpt-5.4-mini"),
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        request_timeout=int(os.getenv("OPENAI_REQUEST_TIMEOUT", "120")),
        max_output_tokens=int(os.getenv("OPENAI_MAX_OUTPUT_TOKENS", "4000")),
    )
