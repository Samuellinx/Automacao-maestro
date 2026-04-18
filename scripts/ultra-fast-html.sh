#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ $# -eq 0 ]]; then
  echo "Uso:"
  echo "  ./scripts/ultra-fast-html.sh suite vendas"
  echo "  ./scripts/ultra-fast-html.sh regressivo"
  echo "  ./scripts/ultra-fast-html.sh teste \"flows/001 - Ativacao/02 - Ativacao_homologacao.yaml\""
  exit 1
fi

REPORT_HTML_MODE=maestro "${PROJECT_ROOT}/scripts/run.sh" --ultra-fast --report html "$@"
