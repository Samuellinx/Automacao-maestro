from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from config import AgentRuntimeConfig


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def ensure_memory_store(config: AgentRuntimeConfig) -> None:
    config.memory_root.mkdir(parents=True, exist_ok=True)
    config.chat_history_root.mkdir(parents=True, exist_ok=True)
    for path in (config.action_log_path, config.feedback_log_path):
        if not path.exists():
            path.write_text("", encoding="utf-8")
    if not config.lessons_path.exists():
        config.lessons_path.write_text(
            "# Aprendizados do agente\n\nAinda nao ha acoes suficientes registradas.\n",
            encoding="utf-8",
        )


def new_action_id() -> str:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"act_{stamp}_{uuid4().hex[:8]}"


def _append_jsonl(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, ensure_ascii=False) + "\n")


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    items: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        items.append(json.loads(line))
    return items


def summarize_args(args) -> dict[str, Any]:
    ignore = {"command"}
    payload: dict[str, Any] = {}
    for key, value in vars(args).items():
        if key in ignore:
            continue
        if isinstance(value, Path):
            payload[key] = str(value)
        else:
            payload[key] = value
    return payload


def record_action(
    config: AgentRuntimeConfig,
    *,
    action_id: str,
    workflow: str,
    inputs: dict[str, Any],
    status: str,
    result: dict[str, Any] | None = None,
    error: str | None = None,
) -> dict[str, Any]:
    ensure_memory_store(config)
    payload = {
        "action_id": action_id,
        "timestamp": _now_iso(),
        "workflow": workflow,
        "inputs": inputs,
        "status": status,
        "result": result or {},
        "error": error,
    }
    _append_jsonl(config.action_log_path, payload)
    synthesize_lessons(config)
    return payload


def record_feedback(
    config: AgentRuntimeConfig,
    *,
    action_id: str,
    verdict: str,
    notes: str,
    author: str = "user",
) -> dict[str, Any]:
    ensure_memory_store(config)
    known_actions = load_actions(config)
    if not any(item["action_id"] == action_id for item in known_actions):
        raise ValueError(f"Acao nao encontrada para feedback: {action_id}")

    payload = {
        "feedback_id": f"fb_{uuid4().hex[:10]}",
        "timestamp": _now_iso(),
        "action_id": action_id,
        "verdict": verdict,
        "notes": notes.strip(),
        "author": author,
    }
    _append_jsonl(config.feedback_log_path, payload)
    synthesize_lessons(config)
    return payload


def load_actions(config: AgentRuntimeConfig) -> list[dict[str, Any]]:
    ensure_memory_store(config)
    return _load_jsonl(config.action_log_path)


def load_feedback(config: AgentRuntimeConfig) -> list[dict[str, Any]]:
    ensure_memory_store(config)
    return _load_jsonl(config.feedback_log_path)


def _sanitize_session_id(session_id: str) -> str:
    sanitized = re.sub(r"[^A-Za-z0-9._-]+", "-", session_id.strip())
    sanitized = sanitized.strip(".-")
    return sanitized or f"chat-{uuid4().hex[:8]}"


def chat_session_path(config: AgentRuntimeConfig, session_id: str) -> Path:
    ensure_memory_store(config)
    return config.chat_history_root / f"{_sanitize_session_id(session_id)}.jsonl"


def load_chat_history(
    config: AgentRuntimeConfig,
    *,
    session_id: str,
    limit: int = 6,
) -> list[dict[str, Any]]:
    history_path = chat_session_path(config, session_id)
    items = _load_jsonl(history_path)
    return items[-limit:]


def append_chat_turn(
    config: AgentRuntimeConfig,
    *,
    session_id: str,
    question: str,
    answer: str,
    references: list[str],
    summary: str = "",
    self_review: str = "",
    improvement_suggestions: list[str] | None = None,
    memory_note: str = "",
    action_id: str | None = None,
) -> dict[str, Any]:
    history_path = chat_session_path(config, session_id)
    payload = {
        "chat_id": f"chat_{uuid4().hex[:10]}",
        "timestamp": _now_iso(),
        "session_id": _sanitize_session_id(session_id),
        "action_id": action_id,
        "question": question.strip(),
        "summary": summary.strip(),
        "answer": answer.strip(),
        "references": references,
        "self_review": self_review.strip(),
        "improvement_suggestions": improvement_suggestions or [],
        "memory_note": memory_note.strip(),
    }
    _append_jsonl(history_path, payload)
    return payload


def _feedback_by_action(feedback_items: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in feedback_items:
        grouped[item["action_id"]].append(item)
    return grouped


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9-]+", text.lower()))


def synthesize_lessons(config: AgentRuntimeConfig) -> str:
    ensure_memory_store(config)
    actions = load_actions(config)
    feedback_items = load_feedback(config)
    feedback_map = _feedback_by_action(feedback_items)

    success_by_workflow = Counter()
    failure_by_workflow = Counter()
    success_by_suite = Counter()
    validation_commands = Counter()
    accepted_notes: list[str] = []
    rejected_notes: list[str] = []
    chat_memory_notes: list[str] = []
    chat_improvement_notes: list[str] = []

    for action in actions:
        workflow = action.get("workflow", "unknown")
        suite = (action.get("result", {}) or {}).get("suite") or (action.get("inputs", {}) or {}).get("suite")
        status = action.get("status")
        if status in {"success", "applied", "preview"}:
            success_by_workflow[workflow] += 1
            if suite:
                success_by_suite[str(suite)] += 1
            validation = (action.get("result", {}) or {}).get("validation_command")
            if validation:
                validation_commands[validation] += 1
            if workflow == "chat":
                memory_note = (action.get("result", {}) or {}).get("memory_note")
                if memory_note:
                    chat_memory_notes.append(memory_note)
                for suggestion in (action.get("result", {}) or {}).get("improvement_suggestions", []):
                    if suggestion:
                        chat_improvement_notes.append(suggestion)
        elif status == "failed":
            failure_by_workflow[workflow] += 1

    for item in feedback_items:
        verdict = item.get("verdict")
        note = item.get("notes", "").strip()
        if not note:
            continue
        if verdict == "accepted":
            accepted_notes.append(note)
        else:
            rejected_notes.append(note)

    lines = ["# Aprendizados do agente", ""]
    lines.append("## Resumo")
    lines.append(f"- Acoes registradas: {len(actions)}")
    lines.append(f"- Feedbacks registrados: {len(feedback_items)}")
    if success_by_workflow:
        lines.append("- Workflows com mais sucesso:")
        for workflow, count in success_by_workflow.most_common(5):
            lines.append(f"  - {workflow}: {count}")
    if failure_by_workflow:
        lines.append("- Workflows com mais falhas:")
        for workflow, count in failure_by_workflow.most_common(5):
            lines.append(f"  - {workflow}: {count}")

    lines.extend(["", "## Heuristicas automaticas"])
    if success_by_suite:
        lines.append("- Suites com mais historico util:")
        for suite, count in success_by_suite.most_common(5):
            lines.append(f"  - {suite}: {count} acoes bem-sucedidas")
    if validation_commands:
        lines.append("- Comandos de validacao mais recorrentes:")
        for command, count in validation_commands.most_common(5):
            lines.append(f"  - {command} ({count})")
    if not success_by_suite and not validation_commands:
        lines.append("- Ainda nao ha historico suficiente para gerar heuristicas automaticas.")

    lines.extend(["", "## Autoaprendizado do chatbot"])
    if chat_memory_notes:
        lines.append("- Memorias sintetizadas pelo proprio IAI:")
        for note in chat_memory_notes[-10:]:
            lines.append(f"  - {note}")
    else:
        lines.append("- Ainda nao ha memoria sintetizada pelo chatbot.")

    if chat_improvement_notes:
        lines.append("- Melhorias sugeridas pelo proprio IAI:")
        for note in chat_improvement_notes[-10:]:
            lines.append(f"  - {note}")

    lines.extend(["", "## Feedback explicito aceito"])
    if accepted_notes:
        for note in accepted_notes[-10:]:
            lines.append(f"- {note}")
    else:
        lines.append("- Nenhum feedback aceito registrado.")

    lines.extend(["", "## Feedback explicito para evitar"])
    if rejected_notes:
        for note in rejected_notes[-10:]:
            lines.append(f"- {note}")
    else:
        lines.append("- Nenhum feedback corretivo registrado.")

    lines.extend(["", "## Acoes recentes"])
    for action in actions[-10:]:
        result = action.get("result", {}) or {}
        suite = result.get("suite") or (action.get("inputs", {}) or {}).get("suite") or "-"
        summary = result.get("summary") or result.get("suite_summary") or result.get("analysis") or "-"
        lines.append(
            f"- {action['timestamp']} | {action['workflow']} | status={action['status']} | suite={suite} | action_id={action['action_id']}"
        )
        if summary and summary != "-":
            lines.append(f"  - resumo: {summary}")
        if action.get("error"):
            lines.append(f"  - erro: {action['error']}")

    content = "\n".join(lines) + "\n"
    config.lessons_path.write_text(content, encoding="utf-8")
    return content


def relevant_memory_context(
    config: AgentRuntimeConfig,
    *,
    workflow: str,
    suite: str | None,
    request_text: str,
    limit: int = 5,
) -> str:
    ensure_memory_store(config)
    actions = load_actions(config)
    feedback_items = load_feedback(config)
    feedback_map = _feedback_by_action(feedback_items)
    request_tokens = _tokenize(request_text)

    scored: list[tuple[int, dict[str, Any]]] = []
    for action in actions:
        score = 0
        if action.get("workflow") == workflow:
            score += 5
        action_suite = (action.get("result", {}) or {}).get("suite") or (action.get("inputs", {}) or {}).get("suite")
        if suite and action_suite and str(action_suite).lower() == suite.lower():
            score += 4

        haystack = " ".join(
            [
                str(action_suite or ""),
                json.dumps(action.get("inputs", {}), ensure_ascii=False),
                json.dumps(action.get("result", {}), ensure_ascii=False),
                str(action.get("error") or ""),
            ]
        )
        score += len(request_tokens.intersection(_tokenize(haystack)))
        if score > 0:
            scored.append((score, action))

    scored.sort(key=lambda item: (item[0], item[1].get("timestamp", "")), reverse=True)

    lines: list[str] = []
    if config.lessons_path.exists():
        lessons = config.lessons_path.read_text(encoding="utf-8").strip()
        if lessons:
            lines.append("Licoes sintetizadas:")
            lines.append(lessons[:2500])

    if scored:
        lines.append("")
        lines.append("Experiencias relevantes:")
        for _, action in scored[:limit]:
            result = action.get("result", {}) or {}
            lines.append(
                f"- action_id={action['action_id']} workflow={action['workflow']} status={action['status']} suite={result.get('suite') or action.get('inputs', {}).get('suite') or '-'}"
            )
            if result.get("summary"):
                lines.append(f"  resumo: {result['summary']}")
            if result.get("analysis"):
                lines.append(f"  analise: {result['analysis']}")
            if result.get("self_review"):
                lines.append(f"  autoanalise: {result['self_review']}")
            if result.get("memory_note"):
                lines.append(f"  memoria: {result['memory_note']}")
            if result.get("validation_command"):
                lines.append(f"  validacao: {result['validation_command']}")

            for item in feedback_map.get(action["action_id"], [])[-2:]:
                lines.append(f"  feedback {item['verdict']}: {item['notes']}")

    return "\n".join(lines).strip()


def memory_report(
    config: AgentRuntimeConfig,
    *,
    workflow: str | None = None,
    suite: str | None = None,
    limit: int = 10,
) -> dict[str, Any]:
    actions = load_actions(config)
    feedback_items = load_feedback(config)

    filtered_actions = []
    for action in actions:
        action_suite = (action.get("result", {}) or {}).get("suite") or (action.get("inputs", {}) or {}).get("suite")
        if workflow and action.get("workflow") != workflow:
            continue
        if suite and str(action_suite or "").lower() != suite.lower():
            continue
        filtered_actions.append(action)

    filtered_feedback = []
    valid_action_ids = {action["action_id"] for action in filtered_actions}
    for item in feedback_items:
        if workflow or suite:
            if item["action_id"] not in valid_action_ids:
                continue
        filtered_feedback.append(item)

    lessons = config.lessons_path.read_text(encoding="utf-8") if config.lessons_path.exists() else ""
    return {
        "actions": filtered_actions[-limit:],
        "feedback": filtered_feedback[-limit:],
        "lessons_excerpt": lessons[:4000],
    }
