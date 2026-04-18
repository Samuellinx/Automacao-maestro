#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEFAULT_OUTPUT_DIR="${ROOT_DIR}/relatorios"
OUT_PATH=""
ARGS=()
PY_BIN="${PY_BIN:-}"
MAESTRO_TESTS_DIR="${HOME}/.maestro/tests"

usage() {
  cat <<'EOF'
Uso:
  ./scripts/report-pdf.sh [--out <caminho>] <modo> [valor]

Exemplos:
  ./scripts/report-pdf.sh regressivo
  ./scripts/report-pdf.sh suite vendas
  ./scripts/report-pdf.sh teste "flows/001 - Ativacao/05 - Ativacao-login-desabilitado.yaml"
  ./scripts/report-pdf.sh --out "relatorios/regressivo.pdf" regressivo
EOF
}

resolve_python_bin() {
  local candidate=""
  local candidates=()

  if [[ -n "${PY_BIN}" ]]; then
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

sanitize_report_name() {
  local value="$1"
  local sanitized="${value//\\/_}"
  sanitized="${sanitized//\//_}"
  sanitized="${sanitized// /_}"
  sanitized="$(printf "%s" "${sanitized}" | sed -E 's/[^A-Za-z0-9_.-]+/_/g')"
  echo "${sanitized}"
}

resolve_target_name() {
  local idx=0
  local token=""

  while [[ ${idx} -lt ${#ARGS[@]} ]]; do
    token="${ARGS[$idx]}"
    case "${token}" in
      --fast|--ultra-fast|--show-tests|--no-show-tests|--show-actions|--no-show-actions|--no-sync|--skip-db-check|--skip-sql-bridge)
        idx=$((idx + 1))
        continue
        ;;
      regressivo)
        echo "flows/Smoke/regressivo.yaml"
        return 0
        ;;
      suite)
        echo "flows/Smoke/${ARGS[$((idx + 1))]:-suite}.yaml"
        return 0
        ;;
      teste)
        echo "${ARGS[$((idx + 1))]:-teste}"
        return 0
        ;;
      *)
        echo "${token}"
        return 0
        ;;
    esac
  done

  echo "flows/Smoke/regressivo.yaml"
}

resolve_target_label() {
  local target_name="$1"
  local base_name=""

  base_name="$(basename "${target_name}")"
  base_name="${base_name%.yaml}"
  base_name="${base_name%.yml}"
  echo "${base_name}"
}

capture_commands_snapshot() {
  local output_file="$1"

  if [[ ! -d "${MAESTRO_TESTS_DIR}" ]]; then
    : > "${output_file}"
    return 0
  fi

  find "${MAESTRO_TESTS_DIR}" -type f -name 'commands-*.json' -print 2>/dev/null | LC_ALL=C sort > "${output_file}"
}

resolve_latest_commands_json() {
  local before_snapshot="$1"
  local after_snapshot="$2"
  local latest=""

  if [[ ! -s "${after_snapshot}" ]]; then
    return 1
  fi

  latest="$(comm -13 "${before_snapshot}" "${after_snapshot}" | tail -n 1 || true)"
  if [[ -n "${latest}" && -f "${latest}" ]]; then
    echo "${latest}"
    return 0
  fi

  latest="$(tail -n 1 "${after_snapshot}" || true)"
  if [[ -n "${latest}" && -f "${latest}" ]]; then
    echo "${latest}"
    return 0
  fi

  return 1
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help)
      usage
      exit 0
      ;;
    --out)
      if [[ -z "${2:-}" ]]; then
        echo "Opcao --out requer um caminho." >&2
        exit 1
      fi
      OUT_PATH="$2"
      shift 2
      ;;
    --)
      shift
      break
      ;;
    *)
      ARGS+=("$1")
      shift
      ;;
  esac
done

if [[ $# -gt 0 ]]; then
  ARGS+=("$@")
fi

if [[ ${#ARGS[@]} -eq 0 ]]; then
  ARGS=("regressivo")
fi

if ! PY_CMD="$(resolve_python_bin)"; then
  echo "Erro: Python nao encontrado para gerar o PDF." >&2
  exit 1
fi

TARGET_NAME="$(resolve_target_name)"
TARGET_LABEL="$(resolve_target_label "${TARGET_NAME}")"
TARGET_SLUG="$(sanitize_report_name "${TARGET_NAME}")"
TIMESTAMP="$(date +%Y%m%d_%H%M%S)"

if [[ -z "${OUT_PATH}" ]]; then
  PDF_OUTPUT="${DEFAULT_OUTPUT_DIR}/${TARGET_SLUG}-${TIMESTAMP}.pdf"
else
  PDF_OUTPUT="${OUT_PATH}"
fi

if [[ "${PDF_OUTPUT}" != *.pdf ]]; then
  PDF_OUTPUT="${PDF_OUTPUT}.pdf"
fi

HTML_OUTPUT="${PDF_OUTPUT%.pdf}.html"

mkdir -p "$(dirname "${PDF_OUTPUT}")"

BEFORE_COMMANDS_SNAPSHOT="$(mktemp)"
AFTER_COMMANDS_SNAPSHOT="$(mktemp)"
cleanup() {
  rm -f "${BEFORE_COMMANDS_SNAPSHOT}" "${AFTER_COMMANDS_SNAPSHOT}"
}
trap cleanup EXIT

capture_commands_snapshot "${BEFORE_COMMANDS_SNAPSHOT}"

echo "Gerando HTML..."
if "${ROOT_DIR}/scripts/run.sh" --report html --report-out "${HTML_OUTPUT}" "${ARGS[@]}"; then
  RUN_EXIT_CODE=0
else
  RUN_EXIT_CODE=$?
fi

capture_commands_snapshot "${AFTER_COMMANDS_SNAPSHOT}"
COMMANDS_JSON=""
if COMMANDS_JSON="$(resolve_latest_commands_json "${BEFORE_COMMANDS_SNAPSHOT}" "${AFTER_COMMANDS_SNAPSHOT}")" && [[ -s "${COMMANDS_JSON}" ]]; then
  echo ""
  echo "Montando HTML detalhado..."
  if ! "${PY_CMD}" "${ROOT_DIR}/scripts/tools/maestro-commands-to-html.py" \
    --commands "${COMMANDS_JSON}" \
    --output "${HTML_OUTPUT}" \
    --title "${TARGET_LABEL}" \
    --source "${TARGET_NAME}"; then
    echo "Aviso: falha ao gerar HTML detalhado. Mantendo o HTML nativo do Maestro." >&2
  fi
else
  echo ""
  echo "Aviso: arquivo commands-*.json nao encontrado. Mantendo o HTML nativo do Maestro." >&2
fi

if [[ ! -f "${HTML_OUTPUT}" ]]; then
  echo ""
  echo "Aviso: arquivo HTML nao foi gerado; pulando conversao para PDF." >&2
  if [[ "${RUN_EXIT_CODE}" -ne 0 ]]; then
    exit "${RUN_EXIT_CODE}"
  fi
  exit 1
fi

echo ""
echo "Convertendo HTML em PDF..."
"${PY_CMD}" "${ROOT_DIR}/scripts/tools/html-to-pdf.py" --input "${HTML_OUTPUT}" --output "${PDF_OUTPUT}"

if [[ "${RUN_EXIT_CODE}" -ne 0 ]]; then
  exit "${RUN_EXIT_CODE}"
fi

echo ""
echo "Relatorios gerados:"
echo "  HTML: ${HTML_OUTPUT}"
echo "  PDF:  ${PDF_OUTPUT}"
