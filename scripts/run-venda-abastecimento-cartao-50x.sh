#!/usr/bin/env bash
set -uo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FLOW="flows/010 - Vendas/06 - Venda-abastecimento-cartao.yaml"
SETUP_FLOW="flows/Uteis/Setup-inteligente.yaml"
REPETICOES="${REPETICOES:-50}"
PREPARAR_AMBIENTE="${PREPARAR_AMBIENTE:-1}"
STOP_ON_FAIL="${STOP_ON_FAIL:-0}"
RUN_FAST="${RUN_FAST:-1}"
GENERATE_PDF_REPORT="${GENERATE_PDF_REPORT:-1}"
REPORT_DIR="${REPORT_DIR:-${PROJECT_ROOT}/relatorios}"
REPORT_TIMESTAMP="${REPORT_TIMESTAMP:-$(date +%Y%m%d_%H%M%S)}"
REPORT_BASENAME="${REPORT_BASENAME:-venda-abastecimento-cartao-${REPETICOES}x-${REPORT_TIMESTAMP}}"
HTML_REPORT="${HTML_REPORT:-${REPORT_DIR}/${REPORT_BASENAME}.html}"
PDF_REPORT="${PDF_REPORT:-${REPORT_DIR}/${REPORT_BASENAME}.pdf}"

RUN_ARGS=()
if [[ "${RUN_FAST}" == "1" ]]; then
  RUN_ARGS+=(--fast)
fi
RUN_ARGS+=("$@")

if ! [[ "${REPETICOES}" =~ ^[0-9]+$ ]] || [[ "${REPETICOES}" -lt 1 ]]; then
  echo "REPETICOES deve ser um numero inteiro maior que zero." >&2
  exit 2
fi

if [[ ! -f "${PROJECT_ROOT}/${FLOW}" ]]; then
  echo "Fluxo nao encontrado: ${PROJECT_ROOT}/${FLOW}" >&2
  exit 2
fi

passed=0
failed=0
failed_runs=()
run_statuses=()
run_started_labels=()
run_finished_labels=()
run_durations=()
setup_status="Nao executado"
setup_started_label=""
setup_finished_label=""
setup_duration=0
started_at="$(date +%s)"
started_label="$(date '+%Y-%m-%d %H:%M:%S')"

is_truthy() {
  local value="${1:-}"
  case "${value,,}" in
    1|true|yes|y|on|sim|s)
      return 0
      ;;
    *)
      return 1
      ;;
  esac
}

resolve_python_bin() {
  local candidate=""
  local candidates=()

  if [[ -n "${PY_BIN:-}" ]]; then
    candidates+=("${PY_BIN}")
  fi

  candidates+=("py" "python" "python3")

  for candidate in "${candidates[@]}"; do
    [[ -z "${candidate}" ]] && continue
    if "${candidate}" -c "import sys; print(sys.executable)" >/dev/null 2>&1; then
      echo "${candidate}"
      return 0
    fi
  done

  return 1
}

html_escape() {
  local value="${1:-}"
  value="${value//&/&amp;}"
  value="${value//</&lt;}"
  value="${value//>/&gt;}"
  value="${value//\"/&quot;}"
  value="${value//\'/&#39;}"
  printf "%s" "${value}"
}

format_duration() {
  local total_seconds="${1:-0}"
  local hours=0
  local minutes=0
  local seconds=0

  if [[ -z "${total_seconds}" || ! "${total_seconds}" =~ ^[0-9]+$ ]]; then
    total_seconds=0
  fi

  hours=$((total_seconds / 3600))
  minutes=$(((total_seconds % 3600) / 60))
  seconds=$((total_seconds % 60))

  if ((hours > 0)); then
    echo "${hours}h ${minutes}m ${seconds}s"
  elif ((minutes > 0)); then
    echo "${minutes}m ${seconds}s"
  else
    echo "${seconds}s"
  fi
}

report_status_class() {
  case "${1:-}" in
    OK) echo "ok" ;;
    FALHOU) echo "failed" ;;
    *) echo "neutral" ;;
  esac
}

append_report_row() {
  local label="$1"
  local status="$2"
  local started="$3"
  local finished="$4"
  local duration="$5"
  local details="$6"
  local status_class=""

  status_class="$(report_status_class "${status}")"
  {
    printf '      <tr class="%s">\n' "${status_class}"
    printf '        <td>%s</td>\n' "$(html_escape "${label}")"
    printf '        <td><span class="badge %s">%s</span></td>\n' "${status_class}" "$(html_escape "${status}")"
    printf '        <td>%s</td>\n' "$(html_escape "${started}")"
    printf '        <td>%s</td>\n' "$(html_escape "${finished}")"
    printf '        <td>%s</td>\n' "$(html_escape "$(format_duration "${duration}")")"
    printf '        <td>%s</td>\n' "$(html_escape "${details}")"
    printf '      </tr>\n'
  } >> "${HTML_REPORT}"
}

generate_html_report() {
  local finished_label="$1"
  local elapsed="$2"
  local failed_runs_label=""
  local report_title="Venda abastecimento cartao - ${REPETICOES} execucoes"
  local run_args_label="${RUN_ARGS[*]:-(nenhum)}"

  mkdir -p "$(dirname "${HTML_REPORT}")"

  if [[ "${failed}" -gt 0 ]]; then
    failed_runs_label="${failed_runs[*]}"
  else
    failed_runs_label="Nenhuma"
  fi

  cat > "${HTML_REPORT}" <<EOF
<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <title>${report_title}</title>
  <style>
    :root {
      color: #172026;
      font-family: Arial, Helvetica, sans-serif;
      background: #f4f6f8;
    }
    body {
      margin: 0;
      padding: 32px;
      background: #f4f6f8;
    }
    main {
      max-width: 1120px;
      margin: 0 auto;
      background: #ffffff;
      border: 1px solid #d9e0e7;
      border-radius: 8px;
      padding: 28px;
    }
    h1 {
      margin: 0 0 8px;
      font-size: 24px;
    }
    .subtitle {
      margin: 0 0 24px;
      color: #5b6875;
      font-size: 13px;
    }
    .summary {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 12px;
      margin-bottom: 24px;
    }
    .metric {
      border: 1px solid #d9e0e7;
      border-radius: 8px;
      padding: 14px;
    }
    .metric strong {
      display: block;
      font-size: 22px;
      margin-bottom: 4px;
    }
    .metric span {
      color: #5b6875;
      font-size: 12px;
      text-transform: uppercase;
    }
    .metadata {
      width: 100%;
      border-collapse: collapse;
      margin-bottom: 24px;
      font-size: 13px;
    }
    .metadata th {
      width: 180px;
      text-align: left;
      color: #5b6875;
      font-weight: 600;
      padding: 6px 10px 6px 0;
      vertical-align: top;
    }
    .metadata td {
      padding: 6px 0;
      word-break: break-word;
    }
    table.results {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }
    .results th,
    .results td {
      border-bottom: 1px solid #d9e0e7;
      padding: 10px;
      text-align: left;
      vertical-align: top;
    }
    .results th {
      color: #5b6875;
      font-size: 12px;
      text-transform: uppercase;
    }
    .badge {
      display: inline-block;
      border-radius: 8px;
      padding: 3px 8px;
      font-size: 12px;
      font-weight: 700;
    }
    .badge.ok {
      background: #dff4e7;
      color: #146c2e;
    }
    .badge.failed {
      background: #fde2e1;
      color: #9f1d1d;
    }
    .badge.neutral {
      background: #eef2f6;
      color: #44515f;
    }
    tr.failed td {
      background: #fff7f7;
    }
    @media print {
      body {
        padding: 0;
        background: #ffffff;
      }
      main {
        max-width: none;
        border: 0;
        padding: 0;
      }
    }
  </style>
</head>
<body>
  <main>
    <h1>${report_title}</h1>
    <p class="subtitle">Relatorio consolidado gerado ao final do loop de vendas.</p>

    <section class="summary">
      <div class="metric"><strong>${REPETICOES}</strong><span>Planejadas</span></div>
      <div class="metric"><strong>${passed}</strong><span>Passaram</span></div>
      <div class="metric"><strong>${failed}</strong><span>Falharam</span></div>
      <div class="metric"><strong>$(html_escape "$(format_duration "${elapsed}")")</strong><span>Tempo total</span></div>
    </section>

    <table class="metadata">
      <tr><th>Fluxo</th><td>$(html_escape "${FLOW}")</td></tr>
      <tr><th>Setup</th><td>$(html_escape "${SETUP_FLOW}")</td></tr>
      <tr><th>Inicio</th><td>$(html_escape "${started_label}")</td></tr>
      <tr><th>Fim</th><td>$(html_escape "${finished_label}")</td></tr>
      <tr><th>Runner args</th><td>$(html_escape "${run_args_label}")</td></tr>
      <tr><th>Falhas</th><td>$(html_escape "${failed_runs_label}")</td></tr>
    </table>

    <table class="results">
      <thead>
        <tr>
          <th>Etapa</th>
          <th>Status</th>
          <th>Inicio</th>
          <th>Fim</th>
          <th>Duracao</th>
          <th>Detalhes</th>
        </tr>
      </thead>
      <tbody>
EOF

  if [[ "${PREPARAR_AMBIENTE}" == "1" ]]; then
    append_report_row "Preparacao" "${setup_status}" "${setup_started_label}" "${setup_finished_label}" "${setup_duration}" "${SETUP_FLOW}"
  fi

  for ((idx = 0; idx < ${#run_statuses[@]}; idx++)); do
    append_report_row \
      "Execucao $((idx + 1))/${REPETICOES}" \
      "${run_statuses[$idx]}" \
      "${run_started_labels[$idx]}" \
      "${run_finished_labels[$idx]}" \
      "${run_durations[$idx]}" \
      "${FLOW}"
  done

  cat >> "${HTML_REPORT}" <<EOF
      </tbody>
    </table>
  </main>
</body>
</html>
EOF
}

generate_final_report() {
  local finished_label="$1"
  local elapsed="$2"
  local py_cmd=""

  if ! is_truthy "${GENERATE_PDF_REPORT}"; then
    return 0
  fi

  echo ""
  echo "Gerando relatorio consolidado..."
  generate_html_report "${finished_label}" "${elapsed}"
  echo "HTML gerado: ${HTML_REPORT}"

  if ! py_cmd="$(resolve_python_bin)"; then
    echo "Erro: Python nao encontrado para converter o HTML em PDF." >&2
    return 1
  fi

  echo "Convertendo HTML em PDF..."
  if ! "${py_cmd}" "${PROJECT_ROOT}/scripts/tools/html-to-pdf.py" --input "${HTML_REPORT}" --output "${PDF_REPORT}"; then
    echo "Erro: falha ao gerar PDF: ${PDF_REPORT}" >&2
    return 1
  fi

  echo "PDF gerado: ${PDF_REPORT}"
  return 0
}

echo "Executando ${REPETICOES}x: ${FLOW}"
echo "Runner args: ${RUN_ARGS[*]:-(nenhum)}"
if is_truthy "${GENERATE_PDF_REPORT}"; then
  echo "Relatorio PDF final: ${PDF_REPORT}"
fi
echo ""

if [[ "${PREPARAR_AMBIENTE}" == "1" ]]; then
  setup_started_at="$(date +%s)"
  setup_started_label="$(date '+%Y-%m-%d %H:%M:%S')"
  echo "Preparando ambiente uma vez antes do loop..."
  if ! "${PROJECT_ROOT}/scripts/run.sh" "${RUN_ARGS[@]}" teste "${SETUP_FLOW}"; then
    setup_finished_at="$(date +%s)"
    setup_finished_label="$(date '+%Y-%m-%d %H:%M:%S')"
    setup_duration=$((setup_finished_at - setup_started_at))
    setup_status="FALHOU"
    echo "Falha ao preparar ambiente: ${SETUP_FLOW}" >&2
    finished_at="$(date +%s)"
    finished_label="$(date '+%Y-%m-%d %H:%M:%S')"
    elapsed=$((finished_at - started_at))
    generate_final_report "${finished_label}" "${elapsed}" || true
    exit 1
  fi
  setup_finished_at="$(date +%s)"
  setup_finished_label="$(date '+%Y-%m-%d %H:%M:%S')"
  setup_duration=$((setup_finished_at - setup_started_at))
  setup_status="OK"
  echo ""
fi

for ((run = 1; run <= REPETICOES; run++)); do
  run_started_at="$(date +%s)"
  run_started_label="$(date '+%Y-%m-%d %H:%M:%S')"
  echo "====================================="
  echo "Execucao ${run}/${REPETICOES}"
  echo "====================================="

  if "${PROJECT_ROOT}/scripts/run.sh" "${RUN_ARGS[@]}" teste "${FLOW}"; then
    run_finished_at="$(date +%s)"
    run_finished_label="$(date '+%Y-%m-%d %H:%M:%S')"
    run_duration=$((run_finished_at - run_started_at))
    run_statuses+=("OK")
    run_started_labels+=("${run_started_label}")
    run_finished_labels+=("${run_finished_label}")
    run_durations+=("${run_duration}")
    passed=$((passed + 1))
    echo "Execucao ${run}/${REPETICOES}: OK"
  else
    run_finished_at="$(date +%s)"
    run_finished_label="$(date '+%Y-%m-%d %H:%M:%S')"
    run_duration=$((run_finished_at - run_started_at))
    run_statuses+=("FALHOU")
    run_started_labels+=("${run_started_label}")
    run_finished_labels+=("${run_finished_label}")
    run_durations+=("${run_duration}")
    failed=$((failed + 1))
    failed_runs+=("${run}")
    echo "Execucao ${run}/${REPETICOES}: FALHOU"

    if [[ "${STOP_ON_FAIL}" == "1" ]]; then
      echo "STOP_ON_FAIL=1 ativo; interrompendo na primeira falha."
      break
    fi
  fi

  echo ""
done

finished_at="$(date +%s)"
finished_label="$(date '+%Y-%m-%d %H:%M:%S')"
elapsed=$((finished_at - started_at))

echo "====================================="
echo "Resumo"
echo "====================================="
echo "Passou: ${passed}"
echo "Falhou: ${failed}"
echo "Tempo total: ${elapsed}s"

report_exit_code=0
if ! generate_final_report "${finished_label}" "${elapsed}"; then
  report_exit_code=1
fi

if [[ "${failed}" -gt 0 ]]; then
  echo "Execucoes com falha: ${failed_runs[*]}"
  exit 1
fi

if [[ "${report_exit_code}" -ne 0 ]]; then
  exit "${report_exit_code}"
fi

exit 0
