#!/usr/bin/env python3
from __future__ import annotations

import argparse
import datetime as dt
import html
from pathlib import Path
from typing import Any, Dict, List, Tuple
from xml.etree import ElementTree as ET


def _to_int(value: str | None, default: int = 0) -> int:
    if value is None or value == "":
        return default
    try:
        return int(float(value))
    except Exception:
        return default


def _to_float(value: str | None, default: float = 0.0) -> float:
    if value is None or value == "":
        return default
    try:
        return float(value)
    except Exception:
        return default


def _suite_name(elem: ET.Element) -> str:
    name = elem.attrib.get("name", "") or ""
    return name.strip() or "(suite)"


def _case_name(elem: ET.Element) -> str:
    name = elem.attrib.get("name", "") or ""
    return name.strip() or "(case)"


def _case_classname(elem: ET.Element) -> str:
    classname = elem.attrib.get("classname", "") or ""
    return classname.strip()


def _case_time(elem: ET.Element) -> float:
    return _to_float(elem.attrib.get("time"), 0.0)


def _case_status(elem: ET.Element) -> Tuple[str, str]:
    # Returns (status, details)
    error = elem.find("error")
    if error is not None:
        msg = error.attrib.get("message", "") or ""
        text = (error.text or "").strip()
        details = msg if msg else text
        if msg and text and msg not in text:
            details = f"{msg}\n{text}"
        return ("error", details)

    failure = elem.find("failure")
    if failure is not None:
        msg = failure.attrib.get("message", "") or ""
        text = (failure.text or "").strip()
        details = msg if msg else text
        if msg and text and msg not in text:
            details = f"{msg}\n{text}"
        return ("failure", details)

    skipped = elem.find("skipped")
    if skipped is not None:
        msg = skipped.attrib.get("message", "") or ""
        text = (skipped.text or "").strip()
        details = msg if msg else text
        return ("skipped", details)

    return ("passed", "")


def _collect_suites(root: ET.Element) -> List[Tuple[ET.Element, str]]:
    suites: List[Tuple[ET.Element, str]] = []

    def walk(suite: ET.Element, prefix: str) -> None:
        name = _suite_name(suite)
        full_name = f"{prefix} / {name}" if prefix else name
        suites.append((suite, full_name))
        for child in suite.findall("testsuite"):
            walk(child, full_name)

    if root.tag == "testsuites":
        for suite in root.findall("testsuite"):
            walk(suite, "")
        return suites

    if root.tag == "testsuite":
        walk(root, "")
        return suites

    raise ValueError(f"Formato JUnit nao suportado: root tag {root.tag!r}")


def _compute_suite_totals(suite: ET.Element | None, cases: List[Dict[str, Any]]) -> Dict[str, Any]:
    if cases:
        return {
            "tests": len(cases),
            "failures": sum(1 for c in cases if c["status"] == "failure"),
            "errors": sum(1 for c in cases if c["status"] == "error"),
            "skipped": sum(1 for c in cases if c["status"] == "skipped"),
            "time": sum(c["time"] for c in cases),
        }

    if suite is None:
        return {"tests": 0, "failures": 0, "errors": 0, "skipped": 0, "time": 0.0}

    return {
        "tests": _to_int(suite.attrib.get("tests")),
        "failures": _to_int(suite.attrib.get("failures")),
        "errors": _to_int(suite.attrib.get("errors")),
        "skipped": _to_int(suite.attrib.get("skipped")),
        "time": _to_float(suite.attrib.get("time")),
    }


def parse_junit(xml_path: Path) -> Dict[str, Any]:
    tree = ET.parse(xml_path)
    root = tree.getroot()

    suites_out: List[Dict[str, Any]] = []
    all_cases: List[Dict[str, Any]] = []

    for suite, suite_name in _collect_suites(root):
        cases: List[Dict[str, Any]] = []
        for case in suite.findall("testcase"):
            status, details = _case_status(case)
            case_info = {
                "name": _case_name(case),
                "classname": _case_classname(case),
                "time": _case_time(case),
                "status": status,
                "details": details,
            }
            cases.append(case_info)
            all_cases.append({**case_info, "suite": suite_name})

        if not cases:
            continue

        totals = _compute_suite_totals(suite, cases)
        suites_out.append(
            {
                "name": suite_name,
                "tests": totals["tests"],
                "failures": totals["failures"],
                "errors": totals["errors"],
                "skipped": totals["skipped"],
                "time": totals["time"],
                "cases": cases,
            }
        )

    total_tests = len(all_cases)
    total_failures = sum(1 for c in all_cases if c["status"] == "failure")
    total_errors = sum(1 for c in all_cases if c["status"] == "error")
    total_skipped = sum(1 for c in all_cases if c["status"] == "skipped")
    total_time = sum(c["time"] for c in all_cases)

    return {
        "totals": {
            "tests": total_tests,
            "failures": total_failures,
            "errors": total_errors,
            "skipped": total_skipped,
            "time": total_time,
        },
        "suites": suites_out,
    }


def _fmt_time(value: float) -> str:
    if value < 0:
        return "0.00s"
    return f"{value:.2f}s"


def _status_label(status: str) -> str:
    if status == "passed":
        return "PASS"
    if status == "failed" or status == "failure":
        return "FAIL"
    if status == "error":
        return "ERROR"
    if status == "skipped":
        return "SKIP"
    return status.upper()


def _fmt_duration(value: float) -> str:
    if value <= 0:
        return "0s"
    total_seconds = int(round(value))
    hours, rem = divmod(total_seconds, 3600)
    minutes, seconds = divmod(rem, 60)
    if hours > 0:
        return f"{hours}h {minutes}m {seconds}s"
    if minutes > 0:
        return f"{minutes}m {seconds}s"
    return f"{seconds}s"


def render_html(data: Dict[str, Any], title: str, source: str | None = None) -> str:
    totals = data["totals"]
    suites = data["suites"]
    generated_at = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    total_tests = totals["tests"]
    total_failures = totals["failures"]
    total_errors = totals["errors"]
    total_skipped = totals["skipped"]
    total_time = totals["time"]
    total_passed = max(total_tests - total_failures - total_errors - total_skipped, 0)
    pass_rate = (total_passed / total_tests * 100.0) if total_tests else 0.0

    if total_tests == 0:
        health_label = "SEM EXECUCAO"
        health_class = "health-idle"
    elif total_failures or total_errors:
        health_label = "ATENCAO"
        health_class = "health-warn"
    else:
        health_label = "OK"
        health_class = "health-ok"

    if total_tests > 0:
        pass_pct = total_passed / total_tests * 100.0
        fail_pct = total_failures / total_tests * 100.0
        error_pct = total_errors / total_tests * 100.0
        skip_pct = total_skipped / total_tests * 100.0
    else:
        pass_pct = fail_pct = error_pct = skip_pct = 0.0

    pass_fail = pass_pct + fail_pct
    pass_fail_error = pass_fail + error_pct
    pass_fail_error_skip = pass_fail_error + skip_pct

    all_cases: List[Dict[str, Any]] = []
    for suite in suites:
        for case in suite["cases"]:
            all_cases.append(
                {
                    "suite": suite["name"],
                    "name": case["name"],
                    "classname": case["classname"],
                    "time": case["time"],
                    "status": case["status"],
                    "details": case["details"],
                }
            )
    all_cases.sort(key=lambda x: (x["suite"].lower(), x["name"].lower()))

    def esc(value: str) -> str:
        return html.escape(value, quote=True)

    lines: List[str] = []
    lines.append("<!doctype html>")
    lines.append("<html lang=\"pt-br\">")
    lines.append("<head>")
    lines.append("<meta charset=\"utf-8\"/>")
    lines.append("<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"/>")
    lines.append(f"<title>{esc(title)}</title>")
    lines.append("<style>")
    lines.append(":root {")
    lines.append("  --bg-1: #f2f7fb;")
    lines.append("  --bg-2: #fff5e9;")
    lines.append("  --card: #ffffff;")
    lines.append("  --text: #0f172a;")
    lines.append("  --muted: #5f6b7a;")
    lines.append("  --border: #e5e7eb;")
    lines.append("  --shadow: 0 12px 30px rgba(15, 23, 42, 0.08);")
    lines.append("  --pass: #1b8a5a;")
    lines.append("  --fail: #d13b3b;")
    lines.append("  --error: #a11a1a;")
    lines.append("  --skip: #b45f06;")
    lines.append("  --accent: #0f766e;")
    lines.append("}")
    lines.append("* { box-sizing: border-box; }")
    lines.append("body { margin: 0; color: var(--text); font-family: \"IBM Plex Sans\", \"Space Grotesk\", \"Segoe UI\", sans-serif; background: radial-gradient(circle at 12% 8%, #e8f3ff 0, transparent 40%), linear-gradient(135deg, var(--bg-1), var(--bg-2)); }")
    lines.append("main { max-width: 1200px; margin: 32px auto 80px auto; padding: 0 20px; }")
    lines.append("h1 { margin: 0 0 8px 0; font-size: 28px; letter-spacing: -0.02em; }")
    lines.append("h2 { margin: 0 0 12px 0; font-size: 20px; }")
    lines.append("h3 { margin: 16px 0 8px 0; font-size: 15px; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); }")
    lines.append(".muted { color: var(--muted); }")
    lines.append(".card { background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 18px; margin-bottom: 18px; box-shadow: var(--shadow); }")
    lines.append(".hero { display: grid; grid-template-columns: 1.2fr 1fr; gap: 20px; align-items: center; }")
    lines.append(".kicker { font-size: 12px; letter-spacing: 0.2em; text-transform: uppercase; color: var(--accent); font-weight: 600; }")
    lines.append(".hero-meta { display: flex; flex-wrap: wrap; gap: 12px; font-size: 13px; }")
    lines.append(".pill { display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 999px; background: #f1f5f9; border: 1px solid var(--border); font-size: 12px; }")
    lines.append(".pill.health-ok { background: rgba(27, 138, 90, 0.12); color: var(--pass); border-color: rgba(27, 138, 90, 0.35); }")
    lines.append(".pill.health-warn { background: rgba(209, 59, 59, 0.12); color: var(--fail); border-color: rgba(209, 59, 59, 0.35); }")
    lines.append(".pill.health-idle { background: rgba(100, 116, 139, 0.12); color: var(--muted); border-color: rgba(100, 116, 139, 0.35); }")
    lines.append(".dashboard { display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 14px; }")
    lines.append(".metric { border-radius: 14px; padding: 14px; border: 1px solid var(--border); background: #f8fafc; }")
    lines.append(".metric .label { font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.12em; }")
    lines.append(".metric .value { font-size: 22px; font-weight: 700; margin-top: 6px; }")
    lines.append(".metric .delta { font-size: 12px; color: var(--muted); }")
    lines.append(".ring-wrap { display: flex; align-items: center; gap: 16px; }")
    lines.append(".ring { --size: 120px; width: var(--size); height: var(--size); border-radius: 50%; background: conic-gradient(var(--pass) 0 calc(var(--pass_pct) * 1%), var(--fail) calc(var(--pass_pct) * 1%) calc(var(--pass_fail_pct) * 1%), var(--error) calc(var(--pass_fail_pct) * 1%) calc(var(--pass_fail_error_pct) * 1%), var(--skip) calc(var(--pass_fail_error_pct) * 1%) calc(var(--pass_fail_error_skip_pct) * 1%)); position: relative; }")
    lines.append(".ring::after { content: \"\"; position: absolute; inset: 12px; background: var(--card); border-radius: 50%; box-shadow: inset 0 0 0 1px var(--border); }")
    lines.append(".ring-center { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 18px; }")
    lines.append(".legend { display: grid; gap: 6px; font-size: 13px; }")
    lines.append(".legend-item { display: flex; align-items: center; gap: 8px; }")
    lines.append(".dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }")
    lines.append(".dot.pass { background: var(--pass); }")
    lines.append(".dot.fail { background: var(--fail); }")
    lines.append(".dot.error { background: var(--error); }")
    lines.append(".dot.skip { background: var(--skip); }")
    lines.append(".section-header { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; margin-bottom: 12px; }")
    lines.append(".table-wrap { overflow-x: auto; border-radius: 12px; border: 1px solid var(--border); }")
    lines.append("table { width: 100%; border-collapse: collapse; font-size: 13px; }")
    lines.append("th, td { border-bottom: 1px solid var(--border); padding: 8px 10px; text-align: left; vertical-align: top; }")
    lines.append("th { background: #f3f6f9; font-size: 12px; text-transform: uppercase; letter-spacing: 0.08em; }")
    lines.append("tbody tr:nth-child(even) { background: #fafafa; }")
    lines.append(".badge { display: inline-flex; align-items: center; padding: 2px 8px; border-radius: 999px; font-weight: 600; font-size: 12px; }")
    lines.append(".badge-pass { background: rgba(27, 138, 90, 0.12); color: var(--pass); }")
    lines.append(".badge-fail { background: rgba(209, 59, 59, 0.12); color: var(--fail); }")
    lines.append(".badge-error { background: rgba(161, 26, 26, 0.12); color: var(--error); }")
    lines.append(".badge-skip { background: rgba(180, 95, 6, 0.12); color: var(--skip); }")
    lines.append(".suite-grid { display: grid; gap: 12px; }")
    lines.append(".suite-card { padding: 14px; border-radius: 12px; border: 1px solid var(--border); background: #fdfdfd; }")
    lines.append(".suite-meta { display: flex; flex-wrap: wrap; gap: 10px; font-size: 12px; color: var(--muted); }")
    lines.append(".bar { height: 8px; background: #e5e7eb; border-radius: 999px; overflow: hidden; margin-top: 8px; }")
    lines.append(".bar > span { display: block; height: 100%; background: linear-gradient(90deg, #1b8a5a, #0f766e); }")
    lines.append("details summary { cursor: pointer; }")
    lines.append("pre { white-space: pre-wrap; word-break: break-word; background: #f8fafc; padding: 10px; border-radius: 8px; border: 1px solid var(--border); }")
    lines.append(".reveal { opacity: 0; transform: translateY(10px); animation: reveal 0.6s ease forwards; animation-delay: calc(var(--i, 0) * 50ms); }")
    lines.append("@keyframes reveal { to { opacity: 1; transform: translateY(0); } }")
    lines.append("@media (max-width: 980px) { .hero { grid-template-columns: 1fr; } .dashboard { grid-template-columns: repeat(3, minmax(0, 1fr)); } }")
    lines.append("@media (max-width: 640px) { main { margin: 20px auto 48px auto; } .dashboard { grid-template-columns: repeat(2, minmax(0, 1fr)); } .ring { --size: 96px; } }")
    lines.append("</style>")
    lines.append("</head>")
    lines.append("<body>")
    lines.append("<main>")
    lines.append("<section class=\"card hero reveal\" style=\"--i: 0\">")
    lines.append("<div>")
    lines.append("<div class=\"kicker\">Relatorio Executivo</div>")
    lines.append(f"<h1>{esc(title)}</h1>")
    lines.append("<div class=\"hero-meta\">")
    lines.append(f"<span class=\"pill\">Gerado em {esc(generated_at)}</span>")
    if source:
        lines.append(f"<span class=\"pill\">Fonte: {esc(source)}</span>")
    lines.append(f"<span class=\"pill {health_class}\">{health_label}</span>")
    lines.append("</div>")
    lines.append("</div>")
    lines.append("<div class=\"ring-wrap\">")
    lines.append(
        "<div class=\"ring\" style=\""
        f"--pass_pct:{pass_pct:.2f};"
        f"--pass_fail_pct:{pass_fail:.2f};"
        f"--pass_fail_error_pct:{pass_fail_error:.2f};"
        f"--pass_fail_error_skip_pct:{pass_fail_error_skip:.2f};"
        "\">"
        f"<div class=\"ring-center\">{pass_rate:.1f}%</div>"
        "</div>"
    )
    lines.append("<div class=\"legend\">")
    lines.append(f"<div class=\"legend-item\"><span class=\"dot pass\"></span>Passou: {total_passed}</div>")
    lines.append(f"<div class=\"legend-item\"><span class=\"dot fail\"></span>Falhou: {total_failures}</div>")
    lines.append(f"<div class=\"legend-item\"><span class=\"dot error\"></span>Erro: {total_errors}</div>")
    lines.append(f"<div class=\"legend-item\"><span class=\"dot skip\"></span>Skipped: {total_skipped}</div>")
    lines.append("</div>")
    lines.append("</div>")
    lines.append("</section>")

    lines.append("<section class=\"card reveal\" style=\"--i: 1\">")
    lines.append("<div class=\"section-header\"><h2>Dashboard</h2><span class=\"muted\">Visao geral dos testes</span></div>")
    lines.append("<div class=\"dashboard\">")
    lines.append(f"<div class=\"metric\"><div class=\"label\">Total</div><div class=\"value\">{total_tests}</div><div class=\"delta\">Suites: {len(suites)}</div></div>")
    lines.append(f"<div class=\"metric\"><div class=\"label\">Passou</div><div class=\"value\">{total_passed}</div><div class=\"delta\">Taxa: {pass_rate:.1f}%</div></div>")
    lines.append(f"<div class=\"metric\"><div class=\"label\">Falhas</div><div class=\"value\">{total_failures}</div><div class=\"delta\">Impacto direto</div></div>")
    lines.append(f"<div class=\"metric\"><div class=\"label\">Erros</div><div class=\"value\">{total_errors}</div><div class=\"delta\">Interrupcoes</div></div>")
    lines.append(f"<div class=\"metric\"><div class=\"label\">Skipped</div><div class=\"value\">{total_skipped}</div><div class=\"delta\">Nao executado</div></div>")
    lines.append(f"<div class=\"metric\"><div class=\"label\">Duracao</div><div class=\"value\">{_fmt_duration(total_time)}</div><div class=\"delta\">{_fmt_time(total_time)}</div></div>")
    lines.append("</div>")
    lines.append("</section>")

    lines.append("<section class=\"card reveal\" style=\"--i: 2\">")
    lines.append("<div class=\"section-header\"><h2>Casos (todos)</h2><span class=\"muted\">Status por teste executado</span></div>")
    lines.append("<div class=\"table-wrap\">")
    lines.append("<table>")
    lines.append("<thead><tr><th>Status</th><th>Teste</th><th>Suite</th><th>Classe</th><th>Time</th><th>Detalhes</th></tr></thead>")
    lines.append("<tbody>")
    for case in all_cases:
        status = case["status"]
        status_label = _status_label(status)
        if status in ("failure", "failed"):
            badge_class = "badge-fail"
        elif status == "error":
            badge_class = "badge-error"
        elif status == "skipped":
            badge_class = "badge-skip"
        else:
            badge_class = "badge-pass"

        details = case["details"]
        if details:
            details_html = f"<details><summary>ver</summary><pre>{esc(details)}</pre></details>"
        else:
            details_html = ""

        lines.append(
            "<tr>"
            f"<td><span class=\"badge {badge_class}\">{status_label}</span></td>"
            f"<td>{esc(case['name'])}</td>"
            f"<td>{esc(case['suite'])}</td>"
            f"<td>{esc(case['classname'])}</td>"
            f"<td>{_fmt_time(case['time'])}</td>"
            f"<td>{details_html}</td>"
            "</tr>"
        )
    lines.append("</tbody>")
    lines.append("</table>")
    lines.append("</div>")
    lines.append("</section>")

    lines.append("<section class=\"card reveal\" style=\"--i: 3\">")
    lines.append("<div class=\"section-header\"><h2>Suites</h2><span class=\"muted\">Resumo por suite</span></div>")
    lines.append("<div class=\"suite-grid\">")
    for suite in suites:
        suite_tests = suite["tests"]
        suite_failures = suite["failures"]
        suite_errors = suite["errors"]
        suite_skipped = suite["skipped"]
        suite_passed = max(suite_tests - suite_failures - suite_errors - suite_skipped, 0)
        suite_rate = (suite_passed / suite_tests * 100.0) if suite_tests else 0.0

        lines.append("<div class=\"suite-card\">")
        lines.append(f"<strong>{esc(suite['name'])}</strong>")
        lines.append("<div class=\"suite-meta\">")
        lines.append(f"<span>Tests: {suite_tests}</span>")
        lines.append(f"<span>Pass: {suite_passed}</span>")
        lines.append(f"<span>Fail: {suite_failures}</span>")
        lines.append(f"<span>Error: {suite_errors}</span>")
        lines.append(f"<span>Skip: {suite_skipped}</span>")
        lines.append(f"<span>Time: {_fmt_time(suite['time'])}</span>")
        lines.append("</div>")
        lines.append("<div class=\"bar\"><span style=\"width: {:.1f}%\"></span></div>".format(suite_rate))
        lines.append("</div>")
    lines.append("</div>")
    lines.append("</section>")

    for idx, suite in enumerate(suites, start=4):
        lines.append("<section class=\"card reveal\" style=\"--i: {}\">".format(idx))
        lines.append(f"<div class=\"section-header\"><h2>{esc(suite['name'])}</h2><span class=\"muted\">Detalhes da suite</span></div>")
        lines.append("<div class=\"table-wrap\">")
        lines.append("<table>")
        lines.append("<thead><tr><th>Tests</th><th>Failures</th><th>Errors</th><th>Skipped</th><th>Time</th></tr></thead>")
        lines.append(
            "<tbody><tr>"
            f"<td>{suite['tests']}</td>"
            f"<td>{suite['failures']}</td>"
            f"<td>{suite['errors']}</td>"
            f"<td>{suite['skipped']}</td>"
            f"<td>{_fmt_time(suite['time'])}</td>"
            "</tr></tbody>"
        )
        lines.append("</table>")
        lines.append("</div>")

        lines.append("<h3>Casos</h3>")
        lines.append("<div class=\"table-wrap\">")
        lines.append("<table>")
        lines.append("<thead><tr><th>Status</th><th>Teste</th><th>Classe</th><th>Time</th><th>Detalhes</th></tr></thead>")
        lines.append("<tbody>")
        for case in suite["cases"]:
            status = case["status"]
            status_label = _status_label(status)
            if status in ("failure", "failed"):
                badge_class = "badge-fail"
            elif status == "error":
                badge_class = "badge-error"
            elif status == "skipped":
                badge_class = "badge-skip"
            else:
                badge_class = "badge-pass"

            details = case["details"]
            if details:
                details_html = f"<details><summary>ver</summary><pre>{esc(details)}</pre></details>"
            else:
                details_html = ""

            lines.append(
                "<tr>"
                f"<td><span class=\"badge {badge_class}\">{status_label}</span></td>"
                f"<td>{esc(case['name'])}</td>"
                f"<td>{esc(case['classname'])}</td>"
                f"<td>{_fmt_time(case['time'])}</td>"
                f"<td>{details_html}</td>"
                "</tr>"
            )
        lines.append("</tbody>")
        lines.append("</table>")
        lines.append("</div>")
        lines.append("</section>")

    lines.append("</main>")
    lines.append("</body>")
    lines.append("</html>")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Converte JUnit XML em relatorio HTML simples.")
    parser.add_argument("--input", "-i", required=True, help="Caminho do arquivo JUnit XML.")
    parser.add_argument("--output", "-o", help="Caminho do HTML de saida.")
    parser.add_argument("--title", default="Relatorio de Testes (JUnit)", help="Titulo do relatorio.")
    args = parser.parse_args()

    xml_path = Path(args.input)
    if not xml_path.exists():
        raise SystemExit(f"Arquivo nao encontrado: {xml_path}")

    output_path = Path(args.output) if args.output else xml_path.with_suffix(".html")

    data = parse_junit(xml_path)
    html_out = render_html(data, args.title, source=xml_path.name)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html_out, encoding="utf-8", newline="\n")

    print(f"Relatorio gerado: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
