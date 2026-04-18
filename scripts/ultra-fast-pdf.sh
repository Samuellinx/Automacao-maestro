#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ $# -eq 0 ]]; then
  echo "Uso:"
  echo "  ./scripts/ultra-fast-pdf.sh suite vendas"
  echo "  ./scripts/ultra-fast-pdf.sh regressivo"
  echo "  ./scripts/ultra-fast-pdf.sh teste \"flows/001 - Ativacao/02 - Ativacao_homologacao.yaml\""
  echo "  ./scripts/ultra-fast-pdf.sh --out \"relatorios/vendas-ultra-fast.pdf\" suite vendas"
  exit 1
fi

exec "${PROJECT_ROOT}/scripts/report-pdf.sh" --ultra-fast "$@"
