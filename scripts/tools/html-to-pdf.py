#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path


WINDOWS_BROWSERS = (
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
)

POSIX_BROWSERS = (
    "microsoft-edge",
    "google-chrome",
    "chromium",
    "chromium-browser",
)

PDF_EXPORT_STYLE = """
<style id="pdf-export-style">
  @page { size: A4 portrait; margin: 12mm; }
  body { background: #ffffff !important; }
  main { max-width: none !important; margin: 0 auto !important; padding-bottom: 0 !important; }
  .reveal { opacity: 1 !important; transform: none !important; animation: none !important; }
  .table-wrap { overflow: visible !important; }
  details { display: block !important; }
  details > summary { display: none !important; }
  .card, .suite-card, table, thead, tbody, tr, td, th, pre { break-inside: avoid-page; page-break-inside: avoid; }
</style>
<script>
  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("details").forEach(function (node) {
      node.setAttribute("open", "open");
    });
  });
</script>
"""

PDF_WRITE_TIMEOUT_SECONDS = 15.0
PDF_WRITE_POLL_INTERVAL_SECONDS = 0.25


def resolve_browser(explicit: str | None = None) -> str:
    candidates: list[str] = []

    if explicit:
        candidates.append(explicit)

    env_browser = os.getenv("REPORT_PDF_BROWSER", "").strip()
    if env_browser:
        candidates.append(env_browser)

    if os.name == "nt":
        candidates.extend(WINDOWS_BROWSERS)
    else:
        candidates.extend(POSIX_BROWSERS)

    for candidate in candidates:
        if not candidate:
            continue
        candidate_path = Path(candidate)
        if candidate_path.exists():
            return str(candidate_path)
        found = shutil.which(candidate)
        if found:
            return found

    raise FileNotFoundError(
        "Nenhum navegador compativel encontrado. "
        "Defina REPORT_PDF_BROWSER ou instale Microsoft Edge / Google Chrome."
    )


def build_printable_html(source_html: str) -> str:
    html = re.sub(r"<details(?![^>]*\bopen\b)", "<details open", source_html)

    if "</head>" in html:
        return html.replace("</head>", f"{PDF_EXPORT_STYLE}\n</head>", 1)

    return f"{PDF_EXPORT_STYLE}\n{html}"


def prepare_temp_html(html_path: Path) -> Path:
    source_html = html_path.read_text(encoding="utf-8")
    printable_html = build_printable_html(source_html)

    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        suffix=".html",
        prefix="report-pdf-",
        delete=False,
    ) as handle:
        handle.write(printable_html)
        return Path(handle.name)


def wait_for_pdf_output(pdf_path: Path) -> bool:
    deadline = time.monotonic() + PDF_WRITE_TIMEOUT_SECONDS

    while time.monotonic() < deadline:
        if pdf_path.exists() and pdf_path.stat().st_size > 0:
            return True
        time.sleep(PDF_WRITE_POLL_INTERVAL_SECONDS)

    return pdf_path.exists() and pdf_path.stat().st_size > 0


def convert_html_to_pdf(html_path: Path, pdf_path: Path, browser: str) -> None:
    temp_html_path = prepare_temp_html(html_path)
    html_uri = temp_html_path.resolve().as_uri()
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    if pdf_path.exists():
        pdf_path.unlink()

    cmd = [
        browser,
        "--headless",
        "--disable-gpu",
        "--hide-scrollbars",
        "--allow-file-access-from-files",
        "--run-all-compositor-stages-before-draw",
        "--virtual-time-budget=12000",
        "--print-to-pdf-no-header",
        f"--print-to-pdf={pdf_path.resolve()}",
        html_uri,
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0:
            stderr = (result.stderr or "").strip()
            stdout = (result.stdout or "").strip()
            detail = stderr or stdout or "falha desconhecida"
            raise RuntimeError(f"Falha ao gerar PDF via navegador headless: {detail}")

        if not wait_for_pdf_output(pdf_path):
            stderr = (result.stderr or "").strip()
            stdout = (result.stdout or "").strip()
            detail = stderr or stdout
            if detail:
                raise RuntimeError(f"O navegador finalizou sem gerar o arquivo PDF. Detalhes: {detail}")
            raise RuntimeError("O navegador finalizou sem gerar o arquivo PDF dentro do tempo esperado.")
    finally:
        temp_html_path.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Converte HTML local em PDF usando navegador headless.")
    parser.add_argument("--input", "-i", required=True, help="Arquivo HTML de entrada.")
    parser.add_argument("--output", "-o", required=True, help="Arquivo PDF de saida.")
    parser.add_argument("--browser", help="Caminho explicito do navegador.")
    args = parser.parse_args()

    html_path = Path(args.input)
    if not html_path.exists():
        raise SystemExit(f"Arquivo HTML nao encontrado: {html_path}")

    pdf_path = Path(args.output)
    browser = resolve_browser(args.browser)
    convert_html_to_pdf(html_path=html_path, pdf_path=pdf_path, browser=browser)

    print(f"Navegador usado: {browser}")
    print(f"PDF gerado: {pdf_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
