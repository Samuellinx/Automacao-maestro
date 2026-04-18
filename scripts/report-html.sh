#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_PATH=""
ARGS=()

usage() {
  cat <<'EOF'
Uso:
  ./scripts/report-html.sh [--out <caminho>] <modo> [valor]

Exemplos:
  ./scripts/report-html.sh regressivo
  ./scripts/report-html.sh suite vendas
  ./scripts/report-html.sh teste "flows/001 - Ativacao/05 - Ativacao-login-desabilitado.yaml"
  ./scripts/report-html.sh --out relatorios/regressivo.html regressivo
EOF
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

CMD=("${ROOT_DIR}/scripts/run.sh" --report html)
if [[ -n "${OUT_PATH}" ]]; then
  CMD+=(--report-out "${OUT_PATH}")
fi
CMD+=("${ARGS[@]}")

exec "${CMD[@]}"
