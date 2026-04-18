#!/usr/bin/env python3
from __future__ import annotations

import argparse
import html
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any


SUCCESS_STATUSES = {"COMPLETED"}
FAILURE_STATUSES = {"FAILED"}


@dataclass
class Event:
    index: int
    command_type: str
    payload: dict[str, Any]
    status: str
    start_ms: int
    duration_ms: int
    end_ms: int
    error_message: str

    @property
    def is_flow_section(self) -> bool:
        return self.command_type == "runFlowCommand" and bool(self.payload.get("sourceDescription"))

    @property
    def source_description(self) -> str | None:
        value = self.payload.get("sourceDescription")
        if isinstance(value, str) and value.strip():
            return value.replace("\\", "/")
        return None


@dataclass
class FlowSection:
    id: str
    event: Event
    label: str
    path: str
    parent_id: str | None = None
    steps: list[Event] = field(default_factory=list)


def load_events(commands_path: Path) -> list[Event]:
    try:
        raw = json.loads(commands_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            "commands JSON invalido em "
            f"{commands_path}: linha {exc.lineno}, coluna {exc.colno}. "
            "Mantendo HTML nativo do Maestro."
        ) from exc

    events: list[Event] = []

    for index, item in enumerate(raw, start=1):
        command_wrapper = item.get("command")
        if not isinstance(command_wrapper, dict) or not command_wrapper:
            continue

        command_type, payload = next(iter(command_wrapper.items()))
        if not isinstance(payload, dict):
            payload = {}

        metadata = item.get("metadata")
        if not isinstance(metadata, dict):
            metadata = {}

        start_ms = to_int(metadata.get("timestamp"))
        duration_ms = to_int(metadata.get("duration"))
        events.append(
            Event(
                index=index,
                command_type=str(command_type),
                payload=payload,
                status=str(metadata.get("status") or "UNKNOWN").upper(),
                start_ms=start_ms,
                duration_ms=duration_ms,
                end_ms=start_ms + duration_ms,
                error_message=extract_error_message(metadata.get("error")),
            )
        )

    events.sort(key=lambda event: (event.start_ms, event.end_ms, event.index))
    return events


def to_int(value: Any) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def extract_error_message(error: Any) -> str:
    if not isinstance(error, dict):
        return ""

    for key in ("message", "localizedMessage"):
        value = error.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()

    debug_message = error.get("debugMessage")
    if isinstance(debug_message, str) and debug_message.strip():
        return debug_message.strip().splitlines()[0]

    return ""


def contains(container: Event, child: Event) -> bool:
    return container.start_ms <= child.start_ms and container.end_ms >= child.end_ms


def build_sections(events: list[Event]) -> list[FlowSection]:
    flow_events = [event for event in events if event.is_flow_section]
    occurrences: defaultdict[str, int] = defaultdict(int)
    sections: list[FlowSection] = []

    for index, event in enumerate(flow_events, start=1):
        path = event.source_description or "subflow"
        occurrences[path] += 1
        label = Path(path).stem
        if occurrences[path] > 1:
            label = f"{label} #{occurrences[path]}"
        sections.append(
            FlowSection(
                id=f"flow-{index}",
                event=event,
                label=label,
                path=path,
            )
        )

    for section in sections:
        parent_candidates = [
            candidate
            for candidate in sections
            if candidate.id != section.id and contains(candidate.event, section.event)
        ]
        if parent_candidates:
            parent = min(parent_candidates, key=lambda item: (item.event.duration_ms, -item.event.start_ms))
            section.parent_id = parent.id

    for event in events:
        if event.is_flow_section:
            continue

        matching_sections = [section for section in sections if contains(section.event, event)]
        if not matching_sections:
            continue

        owner = min(matching_sections, key=lambda item: (item.event.duration_ms, -item.event.start_ms))
        owner.steps.append(event)

    return sections


def split_root_steps(events: list[Event], sections: list[FlowSection]) -> list[Event]:
    root_steps: list[Event] = []

    for event in events:
        if event.is_flow_section:
            continue

        if any(contains(section.event, event) for section in sections):
            continue

        root_steps.append(event)

    return root_steps


def command_label(command_type: str) -> str:
    label = re.sub(r"Command$", "", command_type)
    label = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", label)
    return label.strip().title() or "Passo"


def describe_selector(selector: Any) -> str:
    if not isinstance(selector, dict):
        return "elemento"

    preferred_keys = (
        ("textRegex", "texto"),
        ("text", "texto"),
        ("idRegex", "id"),
        ("id", "id"),
        ("accessibilityText", "acessibilidade"),
        ("accessibilityTextRegex", "acessibilidade"),
        ("label", "rotulo"),
    )

    for key, label in preferred_keys:
        value = selector.get(key)
        if isinstance(value, str) and value.strip():
            return f'{label} "{value.strip()}"'

    return "elemento"


def describe_condition(condition: Any) -> str:
    if not isinstance(condition, dict) or not condition:
        return "condicao"

    key, value = next(iter(condition.items()))
    key = str(key)

    if key == "visible":
        return f"visibilidade de {describe_selector(value)}"
    if key == "notVisible":
        return f"ausencia de {describe_selector(value)}"
    if key == "true":
        return "condicao verdadeira"

    return key


def describe_input_text(payload: dict[str, Any]) -> str:
    text = payload.get("text")
    if not isinstance(text, str) or not text:
        return "Preencher texto"

    if re.fullmatch(r"\$\{[^}]+\}", text.strip()):
        return f"Preencher texto com variavel {text.strip()}"

    return "Preencher texto"


def describe_step(event: Event) -> str:
    payload = event.payload

    if event.command_type == "tapOnElement":
        prefix = "Pressionar e segurar em" if payload.get("longPress") else "Tocar em"
        return f"{prefix} {describe_selector(payload.get('selector'))}"
    if event.command_type == "assertConditionCommand":
        return f"Validar {describe_condition(payload.get('condition'))}"
    if event.command_type == "inputTextCommand":
        return describe_input_text(payload)
    if event.command_type == "eraseTextCommand":
        return "Limpar campo de texto"
    if event.command_type == "launchAppCommand":
        app_id = payload.get("appId")
        return f"Abrir app {app_id}" if isinstance(app_id, str) and app_id else "Abrir app"
    if event.command_type == "applyConfigurationCommand":
        config = payload.get("config")
        app_id = config.get("appId") if isinstance(config, dict) else None
        return f"Aplicar configuracao para {app_id}" if isinstance(app_id, str) and app_id else "Aplicar configuracao"
    if event.command_type == "defineVariablesCommand":
        env = payload.get("env")
        count = len(env) if isinstance(env, dict) else 0
        return f"Definir variaveis de ambiente ({count})" if count else "Definir variaveis de ambiente"
    if event.command_type == "swipeCommand":
        direction = str(payload.get("direction") or "").upper()
        selector = payload.get("elementSelector")
        if selector:
            return f"Deslizar {direction} em {describe_selector(selector)}"
        return f"Deslizar {direction}" if direction else "Deslizar tela"
    if event.command_type == "waitForAnimationToEndCommand":
        return "Aguardar animacao finalizar"
    if event.command_type == "runScriptCommand":
        script_path = payload.get("script")
        if isinstance(script_path, str) and script_path:
            return f"Executar script {Path(script_path).name}"
        return "Executar script"
    if event.command_type == "backPressCommand":
        return "Acionar voltar"
    if event.command_type == "takeScreenshotCommand":
        return "Capturar screenshot"
    if event.command_type == "runFlowCommand":
        if payload.get("condition"):
            return "Executar subfluxo condicional"
        return "Executar subfluxo"

    return command_label(event.command_type)


def status_label(status: str) -> str:
    if status in SUCCESS_STATUSES:
        return "OK"
    if status in FAILURE_STATUSES:
        return "Falhou"
    if status == "SKIPPED":
        return "Ignorado"
    return status.title() if status else "Desconhecido"


def status_class(status: str) -> str:
    if status in SUCCESS_STATUSES:
        return "ok"
    if status in FAILURE_STATUSES:
        return "fail"
    return "neutral"


def format_clock(timestamp_ms: int) -> str:
    if timestamp_ms <= 0:
        return "--:--:--"
    return datetime.fromtimestamp(timestamp_ms / 1000).strftime("%d/%m/%Y %H:%M:%S")


def format_short_clock(timestamp_ms: int) -> str:
    if timestamp_ms <= 0:
        return "--:--:--"
    return datetime.fromtimestamp(timestamp_ms / 1000).strftime("%H:%M:%S")


def format_duration(duration_ms: int) -> str:
    if duration_ms <= 0:
        return "0s"
    if duration_ms < 1000:
        return f"{duration_ms}ms"

    seconds = duration_ms / 1000
    if seconds < 60:
        return f"{seconds:.1f}s".replace(".0s", "s")

    total_seconds = int(round(seconds))
    minutes, remaining_seconds = divmod(total_seconds, 60)
    hours, remaining_minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}h {remaining_minutes}m {remaining_seconds}s"
    return f"{remaining_minutes}m {remaining_seconds}s"


def escape(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def build_failed_flow_list(sections: list[FlowSection]) -> str:
    failed_sections = [section for section in sections if section.event.status in FAILURE_STATUSES]
    if not failed_sections:
        return ""

    cards: list[str] = []
    for section in failed_sections:
        cards.append(
            f"""
            <div class="failed-card">
              <div class="failed-title">{escape(section.label)}</div>
              <div class="failed-path">{escape(section.path)}</div>
              <div class="failed-error">{escape(section.event.error_message or "Falha sem mensagem detalhada.")}</div>
            </div>
            """
        )

    return f"""
    <section class="panel">
      <div class="section-kicker">Falhas encontradas</div>
      <h2>Fluxos com problema</h2>
      <div class="failed-grid">
        {''.join(cards)}
      </div>
    </section>
    """


def build_step_rows(steps: list[Event]) -> str:
    if not steps:
        return '<div class="empty-steps">Nenhuma etapa registrada neste fluxo.</div>'

    rows: list[str] = []
    for index, step in enumerate(steps, start=1):
        step_status = status_label(step.status)
        error_html = ""
        if step.error_message:
            error_html = f'<div class="step-error">{escape(step.error_message)}</div>'

        rows.append(
            f"""
            <div class="step-row {status_class(step.status)}">
              <div class="step-order">{index:02d}</div>
              <div class="step-content">
                <div class="step-title">{escape(describe_step(step))}</div>
                <div class="step-meta">
                  <span>{escape(command_label(step.command_type))}</span>
                  <span>{escape(format_short_clock(step.start_ms))}</span>
                  <span>{escape(format_duration(step.duration_ms))}</span>
                </div>
                {error_html}
              </div>
              <div class="step-status {status_class(step.status)}">{escape(step_status)}</div>
            </div>
            """
        )

    return "".join(rows)


def build_section_cards(sections: list[FlowSection], section_map: dict[str, FlowSection]) -> str:
    if not sections:
        return ""

    rendered: list[str] = []
    for section in sections:
        counts = Counter(step.status for step in section.steps)
        parent_text = ""
        if section.parent_id and section.parent_id in section_map:
            parent_text = f'<div class="flow-parent">Dentro de {escape(section_map[section.parent_id].label)}</div>'

        rendered.append(
            f"""
            <section class="panel flow-panel">
              <div class="flow-header">
                <div>
                  <div class="section-kicker">Fluxo executado</div>
                  <h2>{escape(section.label)}</h2>
                  <div class="flow-path">{escape(section.path)}</div>
                  {parent_text}
                </div>
                <div class="flow-badges">
                  <span class="badge {status_class(section.event.status)}">{escape(status_label(section.event.status))}</span>
                  <span class="badge neutral">{escape(format_duration(section.event.duration_ms))}</span>
                  <span class="badge neutral">{escape(str(len(section.steps)))} etapas</span>
                  <span class="badge neutral">{escape(str(counts.get('FAILED', 0)))} falhas</span>
                </div>
              </div>
              <div class="steps">
                {build_step_rows(section.steps)}
              </div>
            </section>
            """
        )

    return "".join(rendered)


def build_root_section(root_steps: list[Event]) -> str:
    if not root_steps:
        return ""

    return f"""
    <section class="panel">
      <div class="section-kicker">Preparacao</div>
      <h2>Etapas fora de subfluxos</h2>
      <div class="steps">
        {build_step_rows(root_steps)}
      </div>
    </section>
    """


def render_html(
    *,
    title: str,
    source_name: str,
    commands_path: Path,
    events: list[Event],
    sections: list[FlowSection],
    root_steps: list[Event],
) -> str:
    step_events = [event for event in events if not event.is_flow_section]
    start_ms = min((event.start_ms for event in events if event.start_ms > 0), default=0)
    end_ms = max((event.end_ms for event in events if event.end_ms > 0), default=start_ms)
    total_duration = max(end_ms - start_ms, 0)
    section_map = {section.id: section for section in sections}

    step_counts = Counter(event.status for event in step_events)
    section_counts = Counter(section.event.status for section in sections)
    overall_failed = step_counts.get("FAILED", 0) > 0 or section_counts.get("FAILED", 0) > 0
    overall_result = "Falhou" if overall_failed else "Sucesso"
    overall_class = "fail" if overall_failed else "ok"

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} - Relatorio detalhado Maestro</title>
  <style>
    :root {{
      --bg: #f3f6fb;
      --panel: #ffffff;
      --ink: #152033;
      --muted: #63718a;
      --line: #d8e0ec;
      --ok: #18794e;
      --ok-soft: #e7f7ef;
      --fail: #c53030;
      --fail-soft: #fdecec;
      --neutral: #eef2f7;
      --accent: #0f4c81;
      --shadow: 0 18px 50px rgba(17, 35, 68, 0.08);
    }}

    * {{ box-sizing: border-box; }}

    body {{
      margin: 0;
      font-family: "Segoe UI", "Trebuchet MS", Arial, sans-serif;
      color: var(--ink);
      background:
        radial-gradient(circle at top left, rgba(15, 76, 129, 0.10), transparent 28%),
        linear-gradient(180deg, #f8fbff 0%, var(--bg) 100%);
    }}

    .page {{
      max-width: 1180px;
      margin: 0 auto;
      padding: 28px 28px 40px;
    }}

    .topbar {{
      display: flex;
      justify-content: space-between;
      gap: 16px;
      align-items: center;
      margin-bottom: 18px;
      color: var(--muted);
      font-size: 13px;
      letter-spacing: 0.02em;
    }}

    .hero {{
      background: linear-gradient(135deg, #0f2742 0%, #153b63 62%, #1d5b92 100%);
      color: #fff;
      border-radius: 24px;
      padding: 28px 30px;
      box-shadow: var(--shadow);
      margin-bottom: 22px;
    }}

    .hero-kicker {{
      text-transform: uppercase;
      letter-spacing: 0.16em;
      font-size: 12px;
      opacity: 0.82;
      margin-bottom: 10px;
    }}

    .hero h1 {{
      margin: 0;
      font-size: 38px;
      line-height: 1.05;
    }}

    .hero-subtitle {{
      margin-top: 10px;
      font-size: 15px;
      color: rgba(255, 255, 255, 0.82);
      word-break: break-word;
    }}

    .hero-summary {{
      display: grid;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      gap: 12px;
      margin-top: 24px;
    }}

    .metric {{
      background: rgba(255, 255, 255, 0.10);
      border: 1px solid rgba(255, 255, 255, 0.16);
      border-radius: 18px;
      padding: 14px 16px;
      min-height: 96px;
    }}

    .metric-label {{
      display: block;
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      opacity: 0.80;
      margin-bottom: 10px;
    }}

    .metric-value {{
      display: block;
      font-size: 28px;
      font-weight: 700;
      line-height: 1.05;
    }}

    .metric-value.small {{
      font-size: 22px;
    }}

    .metric-status.ok {{ color: #b7ffcf; }}
    .metric-status.fail {{ color: #ffd1d1; }}

    .panel {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 22px;
      padding: 22px;
      box-shadow: var(--shadow);
      margin-bottom: 18px;
    }}

    .section-kicker {{
      color: var(--accent);
      text-transform: uppercase;
      letter-spacing: 0.14em;
      font-size: 12px;
      font-weight: 700;
      margin-bottom: 8px;
    }}

    .panel h2 {{
      margin: 0 0 12px;
      font-size: 26px;
      line-height: 1.1;
    }}

    .failed-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 12px;
    }}

    .failed-card {{
      border: 1px solid #f1b8b8;
      background: var(--fail-soft);
      border-radius: 18px;
      padding: 16px;
    }}

    .failed-title {{
      font-size: 18px;
      font-weight: 700;
      margin-bottom: 6px;
      color: #8b1e1e;
    }}

    .failed-path,
    .flow-path,
    .flow-parent {{
      color: var(--muted);
      font-size: 13px;
      word-break: break-word;
    }}

    .failed-error {{
      margin-top: 10px;
      color: #722626;
      font-size: 14px;
      line-height: 1.45;
    }}

    .flow-panel {{
      padding-bottom: 16px;
    }}

    .flow-header {{
      display: flex;
      justify-content: space-between;
      gap: 18px;
      align-items: flex-start;
      margin-bottom: 16px;
    }}

    .flow-badges {{
      display: flex;
      flex-wrap: wrap;
      justify-content: flex-end;
      gap: 8px;
      min-width: 240px;
    }}

    .badge {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 34px;
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 13px;
      font-weight: 700;
      border: 1px solid transparent;
    }}

    .badge.ok {{
      background: var(--ok-soft);
      color: var(--ok);
      border-color: #b9e8cc;
    }}

    .badge.fail {{
      background: var(--fail-soft);
      color: var(--fail);
      border-color: #efc3c3;
    }}

    .badge.neutral {{
      background: var(--neutral);
      color: var(--ink);
      border-color: #dfe6f1;
    }}

    .steps {{
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}

    .step-row {{
      display: grid;
      grid-template-columns: 56px minmax(0, 1fr) 108px;
      gap: 14px;
      align-items: start;
      border: 1px solid var(--line);
      border-radius: 18px;
      padding: 14px;
      background: #fbfdff;
    }}

    .step-row.ok {{
      border-left: 6px solid #3caa72;
    }}

    .step-row.fail {{
      border-left: 6px solid #d55a5a;
      background: #fff9f9;
    }}

    .step-row.neutral {{
      border-left: 6px solid #8a98ad;
    }}

    .step-order {{
      width: 40px;
      height: 40px;
      border-radius: 12px;
      background: #edf3fa;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 800;
      color: var(--accent);
      font-size: 14px;
    }}

    .step-title {{
      font-size: 16px;
      font-weight: 700;
      line-height: 1.35;
      margin-bottom: 6px;
    }}

    .step-meta {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px 14px;
      color: var(--muted);
      font-size: 13px;
    }}

    .step-error {{
      margin-top: 10px;
      padding: 10px 12px;
      border-radius: 12px;
      background: var(--fail-soft);
      color: #6f2020;
      font-size: 14px;
      line-height: 1.45;
    }}

    .step-status {{
      min-height: 36px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 6px 10px;
      font-size: 13px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}

    .step-status.ok {{
      background: var(--ok-soft);
      color: var(--ok);
    }}

    .step-status.fail {{
      background: var(--fail-soft);
      color: var(--fail);
    }}

    .step-status.neutral {{
      background: var(--neutral);
      color: #536277;
    }}

    .empty-steps {{
      padding: 14px 16px;
      border: 1px dashed var(--line);
      border-radius: 16px;
      color: var(--muted);
      background: #fbfcfe;
    }}

    @media (max-width: 980px) {{
      .hero-summary {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }}

      .flow-header {{
        flex-direction: column;
      }}

      .flow-badges {{
        justify-content: flex-start;
        min-width: 0;
      }}
    }}

    @media (max-width: 720px) {{
      .page {{
        padding: 18px;
      }}

      .hero {{
        padding: 22px;
      }}

      .hero h1 {{
        font-size: 30px;
      }}

      .hero-summary {{
        grid-template-columns: 1fr;
      }}

      .step-row {{
        grid-template-columns: 1fr;
      }}

      .step-order {{
        width: 36px;
        height: 36px;
      }}

      .step-status {{
        justify-content: flex-start;
      }}
    }}
  </style>
</head>
<body>
  <main class="page">
    <div class="topbar">
      <div>Gerado em {escape(datetime.now().strftime("%d/%m/%Y %H:%M"))}</div>
      <div>Relatorio detalhado Maestro</div>
    </div>

    <section class="hero">
      <div class="hero-kicker">Resumo executivo</div>
      <h1>{escape(title)}</h1>
      <div class="hero-subtitle">{escape(source_name)}</div>
      <div class="hero-summary">
        <div class="metric">
          <span class="metric-label">Resultado</span>
          <span class="metric-value metric-status {overall_class}">{escape(overall_result)}</span>
        </div>
        <div class="metric">
          <span class="metric-label">Inicio</span>
          <span class="metric-value small">{escape(format_clock(start_ms))}</span>
        </div>
        <div class="metric">
          <span class="metric-label">Duracao total</span>
          <span class="metric-value small">{escape(format_duration(total_duration))}</span>
        </div>
        <div class="metric">
          <span class="metric-label">Etapas OK</span>
          <span class="metric-value">{escape(str(step_counts.get("COMPLETED", 0)))}</span>
        </div>
        <div class="metric">
          <span class="metric-label">Etapas com falha</span>
          <span class="metric-value">{escape(str(step_counts.get("FAILED", 0)))}</span>
        </div>
      </div>
    </section>

    <section class="panel">
      <div class="section-kicker">Indicadores</div>
      <h2>Visao geral da execucao</h2>
      <div class="hero-summary">
        <div class="metric">
          <span class="metric-label">Subfluxos detalhados</span>
          <span class="metric-value">{escape(str(len(sections)))}</span>
        </div>
        <div class="metric">
          <span class="metric-label">Subfluxos com falha</span>
          <span class="metric-value">{escape(str(section_counts.get("FAILED", 0)))}</span>
        </div>
        <div class="metric">
          <span class="metric-label">Etapas registradas</span>
          <span class="metric-value">{escape(str(len(step_events)))}</span>
        </div>
        <div class="metric">
          <span class="metric-label">Arquivo de comandos</span>
          <span class="metric-value small">{escape(commands_path.name)}</span>
        </div>
        <div class="metric">
          <span class="metric-label">Ultima atualizacao</span>
          <span class="metric-value small">{escape(datetime.fromtimestamp(commands_path.stat().st_mtime).strftime("%d/%m/%Y %H:%M"))}</span>
        </div>
      </div>
    </section>

    {build_failed_flow_list(sections)}
    {build_root_section(root_steps)}
    {build_section_cards(sections, section_map)}
  </main>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Gera HTML detalhado a partir do commands JSON do Maestro.")
    parser.add_argument("--commands", required=True, help="Arquivo commands-*.json do Maestro.")
    parser.add_argument("--output", required=True, help="Arquivo HTML de saida.")
    parser.add_argument("--title", default="Relatorio Maestro", help="Titulo principal do relatorio.")
    parser.add_argument("--source", default="", help="Nome ou caminho do alvo executado.")
    args = parser.parse_args()

    commands_path = Path(args.commands)
    if not commands_path.exists():
        raise SystemExit(f"Arquivo de comandos nao encontrado: {commands_path}")

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        events = load_events(commands_path)
        sections = build_sections(events)
        root_steps = split_root_steps(events, sections)
        title = args.title.strip() or "Relatorio Maestro"
        source_name = args.source.strip() or commands_path.name

        html_content = render_html(
            title=title,
            source_name=source_name,
            commands_path=commands_path,
            events=events,
            sections=sections,
            root_steps=root_steps,
        )
        output_path.write_text(html_content, encoding="utf-8")
    except RuntimeError as exc:
        print(f"Aviso: {exc}")
        return 1

    print(f"HTML detalhado gerado: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
