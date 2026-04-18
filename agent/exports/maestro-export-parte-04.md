# Exportacao Maestro - Parte 04

Arquivos de configuracao e execucao, em ordem.

## flows/config.yaml

`$lang
flows:
  - "001 - Ativacao/*.yaml"
  - "002 - Login/*.yaml"
  - "003 - Consulta/*.yaml"
  - "004 - Credito/*.yaml"
  - "005 - Sangria/*.yaml"
  - "006 - Suprimento/*.yaml"
  - "007 - Configuracoes/*.yaml"
  - "008 - Menu-atendimento/*.yaml"
  - "009 - Carrinho/*.yaml"
  - "010 - Vendas/*.yaml"
```

## scripts/run.sh

`$lang
#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="${PROJECT_ROOT}/default.env"
RUNTIME_ENV_FILE="${PROJECT_ROOT}/.runtime.env"
ACTIVE_ENV_FILE="${ENV_FILE}"
PROJECT_ROOT_WIN="$(powershell.exe -NoProfile -Command "(Resolve-Path .).Path" | tr -d '\r')"
if [[ -z "${PROJECT_ROOT_WIN}" ]]; then
  PROJECT_ROOT_WIN="${PROJECT_ROOT}"
fi
ADB_BIN=""
PY_BIN="${PY_BIN:-}"
ALLURE_BIN="${ALLURE_BIN:-}"
FAST_MODE=0
REPORT_FORMAT="${REPORT_FORMAT:-}"
REPORT_OUTPUT="${REPORT_OUTPUT:-}"
REPORT_DIR="${REPORT_DIR:-}"
REPORT_HTML_MODE="${REPORT_HTML_MODE:-maestro}"
SHOW_TESTS="${SHOW_TESTS:-auto}"
SHOW_ACTIONS="${SHOW_ACTIONS:-auto}"
FLOW_SLUG=""
SKIP_DB_CHECK="${SKIP_DB_CHECK:-0}"
SKIP_SQL_BRIDGE="${SKIP_SQL_BRIDGE:-0}"
ULTRA_FAST="${ULTRA_FAST:-0}"
APK_DRIVE_FOLDER_URL="${APK_DRIVE_FOLDER_URL:-https://drive.google.com/drive/folders/10HXEoAH7LpFrECi3yq1zrdRWBiaF57BF?usp=sharing}"

usage() {
  cat <<'EOF'
Uso:
  ./scripts/run.sh [--fast] teste "flows/001 - Ativacao/02 - Ativacao_homologacao.yaml"
  ./scripts/run.sh [--fast] suite <ativacao|login|consulta|credito|sangria|suprimento|configuracoes|menu-atendimento|carrinho|vendas>
  ./scripts/run.sh [--fast] regressivo

Compatibilidade:
  ./scripts/run.sh "flows/001 - Ativacao/02 - Ativacao_homologacao.yaml"

Opcoes:
  --fast   Pula validacao/instalacao de APK para reduzir tempo de bootstrap.
  --ultra-fast           Preset rapido: --fast --skip-db-check --skip-sql-bridge.
  --report <html|junit|allure>   Gera relatorio no formato escolhido.
  --report-out <caminho>  Caminho do relatorio (opcional).
  --show-tests            Mostra os testes em execucao (padrao para suite/regressivo).
  --no-show-tests         Desativa exibicao dos testes em execucao.
  --show-actions          Mostra as acoes basicas dos testes (tap/input/assert).
  --no-show-actions       Desativa exibicao das acoes dos testes.
  --skip-db-check         Pula o teste de conexao com o banco.
  --skip-sql-bridge       Nao inicia o SQL bridge.

Variaveis de ambiente:
  KEEP_SQL_BRIDGE=1      Mantem o SQL bridge ativo apos a execucao.
  APK_DRIVE_FOLDER_URL   URL da pasta publica de APKs no Google Drive.
  REPORT_FORMAT          Formato do relatorio (html|junit).
  REPORT_OUTPUT          Caminho do relatorio.
  REPORT_DIR             Diretorio base para relatorios (padrao: relatorios).
  REPORT_HTML_MODE       maestro (qualquer outro valor usa o html nativo com aviso).
  ALLURE_BIN             Caminho do executavel do Allure (opcional).
  SHOW_TESTS             auto|1|0 (auto habilita para suite/regressivo/pastas).
  SHOW_ACTIONS           auto|1|0 (auto segue SHOW_TESTS).
  SKIP_DB_CHECK          1|0 (pula checagem do banco).
  SKIP_SQL_BRIDGE        1|0 (pula SQL bridge).
  ULTRA_FAST             1|0 (preset rapido).
EOF
}

is_truthy() {
  local value="${1:-}"
  case "${value,,}" in
        ativacao) echo "flows/Smoke/ativacao.yaml" ;;
        login) echo "flows/Smoke/login.yaml" ;;
        consulta) echo "flows/Smoke/consulta.yaml" ;;
        credito) echo "flows/Smoke/credito.yaml" ;;
        sangria) echo "flows/Smoke/sangria.yaml" ;;
        suprimento) echo "flows/Smoke/suprimento.yaml" ;;
        configuracoes) echo "flows/Smoke/configuracoes.yaml" ;;
        menu-atendimento) echo "flows/Smoke/menu-atendimento.yaml" ;;
        carrinho) echo "flows/Smoke/carrinho.yaml" ;;
        vendas) echo "flows/Smoke/vendas.yaml" ;;
        *)
          echo "Suite invalida: ${value}" >&2
          return 1
          ;;
      esac
      ;;
    teste|test|single)
      if [[ -z "${value}" ]]; then
        echo "Informe o caminho do teste." >&2
        return 1
      fi
      echo "${value}"
      ;;
    *)
      echo "${mode}"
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
    if is_working_python "${candidate}"; then
      echo "${candidate}"
      return 0
    fi
  done

  return 1
}

is_working_python() {
  local candidate="$1"

  [[ -z "${candidate}" ]] && return 1

  if ! "${candidate}" -c "import sys; print(sys.executable)" >/dev/null 2>&1; then
    return 1
  fi

  return 0
}

ensure_python_bin() {
  if [[ -n "${PY_BIN:-}" ]]; then
    if is_working_python "${PY_BIN}"; then
      return 0
    fi
    return 1
  fi

  if PY_BIN="$(resolve_python_bin)"; then
    return 0
  fi

  return 1
}

resolve_python_bin_win() {
  if [[ -z "${PY_BIN:-}" ]]; then
    return 1
  fi

  if [[ "${PY_BIN}" == */* || "${PY_BIN}" == *\\* ]]; then
    if command -v cygpath >/dev/null 2>&1; then
      cygpath -w "${PY_BIN}"
      return 0
    fi

    powershell.exe -NoProfile -Command "(Resolve-Path -LiteralPath '${PY_BIN}').Path" | tr -d '\r'
    return 0
  fi

  echo "${PY_BIN}"
  return 0
}

resolve_allure_bin() {
  local candidate=""
  local candidates=()

  if [[ -n "${ALLURE_BIN:-}" ]]; then
    candidates+=("${ALLURE_BIN}")
  fi

  candidates+=("allure" "allure.cmd" "allure.bat")

  for candidate in "${candidates[@]}"; do
    [[ -z "${candidate}" ]] && continue
    if [[ "${candidate}" == */* || "${candidate}" == *\\* ]]; then
      [[ -f "${candidate}" ]] || continue
      echo "${candidate}"
      return 0
    fi

    if command -v "${candidate}" >/dev/null 2>&1; then
      echo "${candidate}"
      return 0
    fi
  done

  return 1
}

ensure_allure_bin() {
  if ALLURE_BIN="$(resolve_allure_bin)"; then
    return 0
  fi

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

get_maestro_tests_dir() {
  if [[ -n "${HOME:-}" ]]; then
    echo "${HOME}/.maestro/tests"
    return 0
  fi
  if [[ -n "${USERPROFILE:-}" ]]; then
    echo "${USERPROFILE}/.maestro/tests"
    return 0
  fi
  return 1
}

start_maestro_log_tail() {
  local tests_dir=""
  local before=""

  tests_dir="$(get_maestro_tests_dir || true)"
  if [[ -z "${tests_dir}" || ! -d "${tests_dir}" ]]; then
    return 0
  fi

  before="$(ls -1 "${tests_dir}" 2>/dev/null | sort | tail -n1)"

  (
    local new_dir=""
    local log_file=""

    for _ in {1..400}; do
      new_dir="$(ls -1 "${tests_dir}" 2>/dev/null | sort | tail -n1)"
      if [[ -n "${new_dir}" && "${new_dir}" != "${before}" ]]; then
        break
      fi
      sleep 0.1
    done

    [[ -z "${new_dir}" ]] && exit 0

    log_file="${tests_dir}/${new_dir}/maestro.log"
    for _ in {1..400}; do
      [[ -f "${log_file}" ]] && break
      sleep 0.1
    done

    [[ ! -f "${log_file}" ]] && exit 0

    echo ""
    echo "Testes em execucao:"

    tail -n 0 -F "${log_file}" 2>/dev/null \
      | grep --line-buffered -E "Run .*\\.yaml" \
      | sed -E 's/.*Run (.+) metadata.*/\1/' \
      | sed -E 's#\\\\#/#g' \
      | grep --line-buffered -v -E "(/|^)[.]{0,2}/_shared/|(/|^)[.]{0,2}/Smoke/" \
      | awk '{print " - " $0}'
  ) &

  MAESTRO_TAIL_PID=$!
}

stop_maestro_log_tail() {
  if [[ -n "${MAESTRO_TAIL_PID:-}" ]]; then
    kill "${MAESTRO_TAIL_PID}" >/dev/null 2>&1 || true
  fi
}

start_maestro_action_log_tail() {
  local tests_dir=""
  local before=""

  tests_dir="$(get_maestro_tests_dir || true)"
  if [[ -z "${tests_dir}" || ! -d "${tests_dir}" ]]; then
    return 0
  fi

  before="$(ls -1 "${tests_dir}" 2>/dev/null | sort | tail -n1)"

  (
    local new_dir=""
    local log_file=""

    for _ in {1..400}; do
      new_dir="$(ls -1 "${tests_dir}" 2>/dev/null | sort | tail -n1)"
      if [[ -n "${new_dir}" && "${new_dir}" != "${before}" ]]; then
        break
      fi
      sleep 0.1
    done

    [[ -z "${new_dir}" ]] && exit 0

    log_file="${tests_dir}/${new_dir}/maestro.log"
    for _ in {1..400}; do
      [[ -f "${log_file}" ]] && break
      sleep 0.1
    done

    [[ ! -f "${log_file}" ]] && exit 0

    tail -n 0 -F "${log_file}" 2>/dev/null | filter_known_maestro_noise | format_maestro_actions
  ) &

  MAESTRO_ACTION_TAIL_PID=$!
}

stop_maestro_action_log_tail() {
  if [[ -n "${MAESTRO_ACTION_TAIL_PID:-}" ]]; then
    kill "${MAESTRO_ACTION_TAIL_PID}" >/dev/null 2>&1 || true
  fi
}

filter_known_maestro_noise() {
  awk '
    BEGIN {
      pending_exec_error = 0
      skip_trace = 0
    }
    {
      line = $0
      sub(/\r$/, "", line)

      if (skip_trace) {
        if (line ~ /^[[:space:]]+at / || line ~ /^Caused by:/ || line ~ /^java\./ || line ~ /^[[:space:]]*\.\.\. [0-9]+ more$/) {
          next
        }
        skip_trace = 0
      }

      if (pending_exec_error) {
        if (line ~ /^java\.lang\.IllegalArgumentException: Unknown permission: android\.permission\.READ_MEDIA_[A-Z_]+$/) {
          pending_exec_error = 0
          skip_trace = 1
          next
        }

        print "Exception occurred while executing:"
        fflush()
        pending_exec_error = 0
      }

      if (line ~ /^Exception occurred while executing:$/) {
        pending_exec_error = 1
        next
      }

      if (line ~ /^java\.lang\.IllegalArgumentException: Unknown permission: android\.permission\.READ_MEDIA_[A-Z_]+$/) {
        skip_trace = 1
        next
      }

      print line
      fflush()
    }
    END {
      if (pending_exec_error) {
        print "Exception occurred while executing:"
        fflush()
      }
    }
  '
}

format_maestro_actions() {
  awk '
    BEGIN {
      esc = sprintf("%c", 27)
      command_pattern = "^([0-9]{2}:[0-9]{2}:[0-9]{2}\\.[0-9]{3}) \\[[^]]+\\] [^[:space:]]+: (.*) (RUNNING|COMPLETED|FAILED|SKIPPED)$"
    }
    {
      line = $0
      sub(/\r$/, "", line)
      gsub(esc "\\[[0-9;?]*[ -/]*[@-~]", "", line)

      if (match(line, /^([[:space:]]*)> Flow (.*)$/, m)) {
        print "FLOW | " m[2]
        fflush()
        next
      }

      if (match(line, /^([[:space:]]*)Run (.*)\.\.\.$/, m)) {
        print m[1] "RUN  | " m[2]
        fflush()
        next
      }

      if (match(line, /^([[:space:]]*)(.*)\.\.\. (COMPLETED|FAILED|SKIPPED)$/, m)) {
        status = m[3]
        label = status
        if (status == "COMPLETED") {
          label = "OK"
        } else if (status == "FAILED") {
          label = "FAIL"
        } else if (status == "SKIPPED") {
          label = "SKIP"
        }

        print m[1] "[" label "] " m[2]
        fflush()
        next
      }

      if (match(line, command_pattern, m)) {
        ts = m[1]
        action = m[2]
        status = m[3]

        if (action ~ / metadata$/) { next }
        if (action ~ /^Run flow /) { next }

        gsub(/[[:space:]]+$/, "", action)

        if (action ~ /^Run .*\.ya?ml$/) {
          sub(/^Run /, "", action)

          if (status == "RUNNING") {
            print ts " | FLOW | " action
            fflush()
          } else if (status == "FAILED") {
            print ts " | FAIL | " action
            fflush()
          } else if (status == "SKIPPED") {
            print ts " | SKIP | " action
            fflush()
          }
          next
        }

        if (status == "RUNNING") {
          print ts " | RUN  | " action
          fflush()
          next
        }

        if (status == "FAILED") {
          print ts " | FAIL | " action
          fflush()
          next
        }

        if (status == "SKIPPED") {
          print ts " | SKIP | " action
          fflush()
          next
        }

        next
      }

      if (line ~ /^\[(Passed|Failed|Skipped)\]/ || line ~ /^[0-9]+\/[0-9]+ Flows /) {
        print line
        fflush()
        next
      }

      if (line ~ /^(Element not found:|Assertion is false:|Possible causes:|==== Debug output \(logs & screenshots\) ====|Debug output:|java\.|Error:|Exception|FATAL|Caused by:|C:[\\/])/) {
        print line
        fflush()
        next
      }
    }
  '
}

format_flow_duration() {
  local total_seconds="${1:-0}"
  local hours=0
  local minutes=0
  local seconds=0

  if [[ -z "${total_seconds}" || "${total_seconds}" -lt 0 ]]; then
    total_seconds=0
  fi

  hours=$(( total_seconds / 3600 ))
  minutes=$(( (total_seconds % 3600) / 60 ))
  seconds=$(( total_seconds % 60 ))

  if (( hours > 0 )); then
    echo "${hours}h ${minutes}m ${seconds}s"
  elif (( minutes > 0 )); then
    echo "${minutes}m ${seconds}s"
  else
    echo "${seconds}s"
  fi
}

list_directory_flows() {
  local dir="$1"

  find "${dir}" -type f \( -name '*.yaml' -o -name '*.yml' \) \
    | grep -v -E '(^|/)(_shared|Smoke)(/|$)' \
    | sort
}

is_smoke_suite_file() {
  local file="$1"

  [[ -f "${file}" ]] || return 1

  case "${file}" in
    "${PROJECT_ROOT}/flows/Smoke/"*.yaml|"${PROJECT_ROOT}/flows/Smoke/"*.yml) ;;
    *) return 1 ;;
  esac

  grep -Eq '^[[:space:]]*-[[:space:]]*runFlow:[[:space:]]*.+$' "${file}"
}

list_smoke_suite_runflows() {
  local file="$1"

  sed -nE 's/^[[:space:]]*-[[:space:]]*runFlow:[[:space:]]*(.+)[[:space:]]*$/\1/p' "${file}"
}

resolve_suite_child_path() {
  local suite_file="$1"
  local child="$2"
  local base_dir=""

  child="${child%\"}"
  child="${child#\"}"
  child="${child%\'}"
  child="${child#\'}"
  child="${child//$'\r'/}"

  if [[ "${child}" == /* || "${child}" =~ ^[A-Za-z]:[\\/].* ]]; then
    echo "${child}"
    return 0
  fi

  base_dir="$(dirname "${suite_file}")"

  if command -v realpath >/dev/null 2>&1; then
    realpath -m "${base_dir}/${child}"
    return 0
  fi

  (
    cd "${base_dir}" &&
    cd "$(dirname "${child}")" &&
    printf "%s/%s\n" "$(pwd)" "$(basename "${child}")"
  )
}

list_smoke_leaf_flows() {
  local suite_file="$1"
  local child=""
  local child_path=""

  while IFS= read -r child; do
    [[ -z "${child}" ]] && continue

    child_path="$(resolve_suite_child_path "${suite_file}" "${child}")"
    if [[ ! -f "${child_path}" ]]; then
      echo "Fluxo referenciado nao encontrado: ${child_path}" >&2
      return 1
    fi

    if is_smoke_suite_file "${child_path}"; then
      list_smoke_leaf_flows "${child_path}" || return 1
    else
      echo "${child_path}"
    fi
  done < <(list_smoke_suite_runflows "${suite_file}")
}

run_single_flow_with_actions() {
  local file="$1"
  shift
  local extra_args=("$@")
  local flow_started_at=0
  local flow_finished_at=0
  local flow_elapsed=0
  local flow_name=""

  flow_name="$(basename "${file%.*}")"
  flow_started_at="$(date +%s)"

  if maestro test "${file}" "${ENV_ARGS[@]}" "${extra_args[@]}" 2>&1 | filter_known_maestro_noise | format_maestro_actions; then
    flow_finished_at="$(date +%s)"
    flow_elapsed=$((flow_finished_at - flow_started_at))
    echo "[Passed] ${flow_name} ($(format_flow_duration "${flow_elapsed}"))"
    return 0
  fi

  flow_finished_at="$(date +%s)"
  flow_elapsed=$((flow_finished_at - flow_started_at))
  echo "[Failed] ${flow_name} ($(format_flow_duration "${flow_elapsed}"))"
  return 1
}

run_flow_list_with_actions() {
  local extra_args=("$@")
  local total=0
  local passed=0
  local failed=0
  local file=""
  local suite_started_at=0
  local suite_finished_at=0
  local suite_elapsed=0

  suite_started_at="$(date +%s)"

  while IFS= read -r file; do
    [[ -z "${file}" ]] && continue

    total=$((total + 1))

    if run_single_flow_with_actions "${file}" "${extra_args[@]}"; then
      passed=$((passed + 1))
    else
      failed=$((failed + 1))
    fi
  done

  if [[ "${total}" -eq 0 ]]; then
    echo "Nenhum fluxo encontrado para execucao." >&2
    return 1
  fi

  suite_finished_at="$(date +%s)"
  suite_elapsed=$((suite_finished_at - suite_started_at))

  echo ""

  if [[ "${failed}" -eq 0 ]]; then
    echo "${passed}/${total} Flows Passed in $(format_flow_duration "${suite_elapsed}")"
    return 0
  fi

  if [[ "${passed}" -eq 0 ]]; then
    echo "${failed}/${total} Flows Failed"
  else
    echo "${passed}/${total} Flows Passed, ${failed}/${total} Failed in $(format_flow_duration "${suite_elapsed}")"
  fi

  return 1
}

run_directory_flows_with_actions() {
  local dir="$1"

  run_flow_list_with_actions < <(list_directory_flows "${dir}")
}

run_smoke_suite_with_actions() {
  local suite_file="$1"

  run_flow_list_with_actions < <(list_smoke_leaf_flows "${suite_file}")
}

on_exit() {
  if ! is_truthy "${KEEP_SQL_BRIDGE}"; then
    stop_sql_bridge
  fi
  stop_maestro_log_tail
  stop_maestro_action_log_tail
}

detect_local_ip() {
  powershell.exe -NoProfile -Command '
    function Get-IPv4($wifiOnly) {
      $q = Get-NetIPAddress -AddressFamily IPv4 |
        Where-Object {
          $_.IPAddress -ne "127.0.0.1" -and
          $_.IPAddress -notlike "169.254.*"
        }

      if ($wifiOnly) {
        $q = $q | Where-Object { $_.InterfaceAlias -match "Wi-?Fi|WLAN" }
      }

      $ip = $q |
        Sort-Object -Property InterfaceMetric, PrefixLength |
        Select-Object -First 1 -ExpandProperty IPAddress

      return $ip
    }

    $ip = Get-IPv4 $true
    if (-not $ip) { $ip = Get-IPv4 $false }

    if (-not $ip) { exit 1 }
    Write-Output $ip
  ' | tr -d "\r"
}

read_env_key() {
  local file="$1"
  local key="$2"

  [[ -f "${file}" ]] || return 1

  awk -v key="${key}" '
    BEGIN { found = 0 }
    {
      line = $0
      sub(/\r$/, "", line)

      if (line ~ ("^" key "=")) {
        print substr(line, index(line, "=") + 1)
        found = 1
        exit
      }
    }
    END {
      if (!found) {
        exit 1
      }
    }
  ' "${file}"
}

upsert_env_key() {
  local env_file="$1"
  local key="$2"
  local val="$3"
  local tmp_file="${env_file}.tmp"

  awk -v key="${key}" -v val="${val}" '
    BEGIN { replaced = 0 }
    {
      line = $0
      sub(/\r$/, "", line)

      if (line ~ ("^" key "=")) {
        print key "=" val
        replaced = 1
      } else {
        print line
      }
    }
    END {
      if (replaced == 0) {
        print key "=" val
      }
    }
  ' "${env_file}" > "${tmp_file}"

  mv "${tmp_file}" "${env_file}"
}

extract_flow_refs() {
  local file="$1"

  awk '
    {
      line = $0
      sub(/\r$/, "", line)
      sub(/[[:space:]]+#.*/, "", line)
      if (line ~ /\.ya?ml/) {
        n = split(line, parts, /["'\"']/)
        for (i = 1; i <= n; i++) {
          if (parts[i] ~ /\.ya?ml$/) {
            print parts[i]
          }
        }
        while (match(line, /[A-Za-z0-9_./\\ -]+\.ya?ml/)) {
          ref = substr(line, RSTART, RLENGTH)
          print ref
          line = substr(line, RSTART + RLENGTH)
        }
      }
    }
  ' "${file}" | sed 's#\\\\#/#g' | sed 's/^[[:space:]]*//;s/[[:space:]]*$//' | grep -E '\.ya?ml$' || true
}

extract_env_keys() {
  local file="$1"

  grep -oE '\$\{[A-Za-z_][A-Za-z0-9_]*\}' "${file}" 2>/dev/null \
    | sed -E 's/^\$\{(.*)\}$/\1/' \
    | sort -u || true
}

collect_flow_context() {
  local root="$1"
  local -a queue=()
  local -A seen_files=()

  FLOW_FILES=()
  ENV_USED_KEYS=()

  queue+=("${root}")

  while [[ "${#queue[@]}" -gt 0 ]]; do
    local file="${queue[0]}"
    queue=("${queue[@]:1}")

    [[ -z "${file}" ]] && continue
    if [[ -n "${seen_files[$file]+x}" ]]; then
      continue
    fi
    seen_files[$file]=1

    if [[ -d "${file}" ]]; then
      while IFS= read -r nested_file; do
        [[ -z "${nested_file}" ]] && continue
        queue+=("${nested_file}")
      done < <(find "${file}" -type f \( -name '*.yaml' -o -name '*.yml' \) | sort)
      continue
    fi

    if [[ ! -f "${file}" ]]; then
      continue
    fi

    FLOW_FILES+=("${file}")

    while IFS= read -r key; do
      [[ -z "${key}" ]] && continue
      ENV_USED_KEYS["${key}"]=1
    done < <(extract_env_keys "${file}")

    local dir
    dir="$(dirname "${file}")"
    while IFS= read -r ref; do
      [[ -z "${ref}" ]] && continue
      local candidate="${ref}"
      if [[ "${ref}" != /* && "${ref}" != [A-Za-z]:* ]]; then
        candidate="${dir}/${ref}"
      fi
      queue+=("${candidate}")
    done < <(extract_flow_refs "${file}")
  done
}

flow_requires_sql_bridge() {
  local file=""

  for file in "${FLOW_FILES[@]}"; do
    [[ -f "${file}" ]] || continue

    if grep -Eq 'run_autosystem_actions\.js' "${file}"; then
      return 0
    fi
  done

  return 1
}

cleanup_legacy_env_arg_caches() {
  local legacy_file=""

  shopt -s nullglob
  for legacy_file in "${PROJECT_ROOT}"/.runtime.env.args*.sh; do
    [[ -f "${legacy_file}" ]] || continue
    rm -f "${legacy_file}"
  done
  shopt -u nullglob
}

apply_env_value() {
  local key="$1"
  local val="$2"

  if [[ -n "${ENV_SCRIPT_KEYS[$key]+x}" ]]; then
    export "${key}=${val}"
  else
    printf -v "${key}" '%s' "${val}"
  fi

  if [[ -n "${ENV_ARGS_KEYS[$key]+x}" ]]; then
    if [[ -n "${ENV_INDEX[$key]+x}" ]]; then
      ENV_ARGS[${ENV_INDEX[$key]}]="${key}=${val}"
    else
      ENV_ARGS+=(--env "${key}=${val}")
      ENV_INDEX["$key"]=$(( ${#ENV_ARGS[@]} - 1 ))
    fi
  fi
}

load_env_args_in_memory() {
  local env_file="$1"
  local rawline=""
  local line=""
  local key=""
  local val=""

  [[ -f "${env_file}" ]] || return 1

  while IFS= read -r rawline || [[ -n "$rawline" ]]; do
    line="$(printf "%s" "$rawline" | tr -d '\r')"
    line="$(echo "$line" | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//')"

    [[ -z "$line" ]] && continue
    [[ "${line:0:1}" == "#" ]] && continue
    [[ "$line" =~ ^[^=]+=.*$ ]] || continue

    key="${line%%=*}"
    val="${line#*=}"

    key="$(echo "$key" | xargs)"
    val="$(echo "$val" | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//')"

    if [[ "$val" =~ ^\".*\"$ ]]; then val="${val:1:${#val}-2}"; fi
    if [[ "$val" =~ ^\'.*\'$ ]]; then val="${val:1:${#val}-2}"; fi

    apply_env_value "${key}" "${val}"
  done < "${env_file}"
}

runtime_env_is_valid() {
  local file="$1"

  [[ -f "${file}" ]] || return 1
  grep -Eq "^IP_LOCAL=.+$" "${file}" || return 1
  grep -Eq "^[^#[:space:]][^=]*=" "${file}" || return 1
}

build_runtime_env() {
  local ip="$1"
  local tmp_file="${RUNTIME_ENV_FILE}.tmp"

  {
    echo "# Arquivo gerado automaticamente por scripts/run.sh"
    echo "# Fonte: default.env + IP_LOCAL detectado"
    echo "# Remova este arquivo para forcar nova deteccao"

    awk '
      {
        line = $0
        sub(/\r$/, "", line)
      }
      /^[[:space:]]*#/ { next }
      /^[[:space:]]*$/ { next }
      line !~ /^[^=]+=.*$/ { next }
      {
        key = line
        sub(/=.*/, "", key)
        gsub(/^[[:space:]]+|[[:space:]]+$/, "", key)
        if (key == "" || key == "IP_LOCAL") {
          next
        }

        value = substr(line, index(line, "=") + 1)
        print key "=" value
      }
    ' "${ENV_FILE}"

    echo "IP_LOCAL=${ip}"
  } > "${tmp_file}"

  mv "${tmp_file}" "${RUNTIME_ENV_FILE}"
}

ensure_runtime_env() {
  local rebuild_cache="0"
  local detected_ip=""
  local runtime_ip=""
  local default_ip=""

  if [[ ! -f "${RUNTIME_ENV_FILE}" ]]; then
    rebuild_cache="1"
  elif [[ "${ENV_FILE}" -nt "${RUNTIME_ENV_FILE}" ]]; then
    rebuild_cache="1"
  elif ! runtime_env_is_valid "${RUNTIME_ENV_FILE}"; then
    rebuild_cache="1"
  fi

  detected_ip="$(detect_local_ip || true)"
  if [[ -n "${detected_ip}" ]]; then
    default_ip="$(read_env_key "${ENV_FILE}" "IP_LOCAL" || true)"
    if [[ "${default_ip}" != "${detected_ip}" ]]; then
      upsert_env_key "${ENV_FILE}" "IP_LOCAL" "${detected_ip}"
      echo "IP_LOCAL atualizado no default.env: ${detected_ip}"
    fi
  fi

  if [[ -f "${RUNTIME_ENV_FILE}" ]]; then
    runtime_ip="$(read_env_key "${RUNTIME_ENV_FILE}" "IP_LOCAL" || true)"
  fi

  if [[ -n "${detected_ip}" && "${runtime_ip}" != "${detected_ip}" ]]; then
    rebuild_cache="1"
  fi

  if [[ "${rebuild_cache}" -eq 0 ]]; then
    ACTIVE_ENV_FILE="${RUNTIME_ENV_FILE}"
    echo "Cache de ambiente reutilizado: ${RUNTIME_ENV_FILE}"
    return 0
  fi

  if [[ -z "${detected_ip}" ]]; then
    echo "Nao foi possivel detectar o IP."
    exit 1
  fi

  echo "Gerando cache de ambiente..."
  echo "IP detectado: ${detected_ip}"

  build_runtime_env "${detected_ip}"
  ACTIVE_ENV_FILE="${RUNTIME_ENV_FILE}"
  echo "Cache de ambiente atualizado: ${RUNTIME_ENV_FILE}"
}

download_latest_apk_from_drive() {
  local apk_dir="${PROJECT_ROOT}/scripts/apks"
  local download_script="${PROJECT_ROOT}/scripts/tools/download-latest-apk.py"
  local latest=""

  if [[ ! -f "${download_script}" ]]; then
    echo "Erro: script de download de APK nao encontrado: ${download_script}" >&2
    return 1
  fi

  if ! ensure_python_bin; then
    echo "Erro: Python nao encontrado para baixar APK do Google Drive." >&2
    return 1
  fi

  mkdir -p "${apk_dir}"
  if ! latest="$("${PY_BIN}" "${download_script}" --folder-url "${APK_DRIVE_FOLDER_URL}" --output-dir "${apk_dir}" | tr -d '\r')"; then
    return 1
  fi

  if [[ -z "${latest}" || ! -f "${latest}" ]]; then
    echo "Erro: caminho da APK retornado e invalido: ${latest}" >&2
    return 1
  fi

  echo "${latest}"
}

find_latest_apk() {
  download_latest_apk_from_drive
}

get_file_mtime_epoch() {
  local file_path="$1"
  local out=""

  [[ -f "${file_path}" ]] || return 1

  if out="$(stat -c %Y "${file_path}" 2>/dev/null)"; then
    printf "%s\n" "${out}"
    return 0
  fi

  if out="$(stat -f %m "${file_path}" 2>/dev/null)"; then
    printf "%s\n" "${out}"
    return 0
  fi

  return 1
}

format_epoch_utc() {
  local epoch="${1:-}"

  [[ -n "${epoch}" ]] || return 1

  if date -u -d "@${epoch}" "+%Y-%m-%d %H:%M:%S UTC" >/dev/null 2>&1; then
    date -u -d "@${epoch}" "+%Y-%m-%d %H:%M:%S UTC"
    return 0
  fi

  if date -u -r "${epoch}" "+%Y-%m-%d %H:%M:%S UTC" >/dev/null 2>&1; then
    date -u -r "${epoch}" "+%Y-%m-%d %H:%M:%S UTC"
    return 0
  fi

  printf "%s\n" "${epoch}"
}

timestamps_match() {
  local left="${1:-}"
  local right="${2:-}"
  local tolerance="${3:-2}"
  local diff

  [[ "${left}" =~ ^[0-9]+$ ]] || return 1
  [[ "${right}" =~ ^[0-9]+$ ]] || return 1

  diff=$((left - right))
  if (( diff < 0 )); then
    diff=$((diff * -1))
  fi

  (( diff <= tolerance ))
}

get_installed_base_apk_path() {
  local device="$1"
  local package_name="$2"
  local out=""
  local path=""

  out="$("${ADB_BIN}" -s "${device}" shell pm path "${package_name}" 2>/dev/null | tr -d '\r')"
  if [[ -z "${out}" ]]; then
    return 1
  fi

  path="$(printf "%s\n" "${out}" | sed -n 's/^package://p' | grep '/base\.apk$' | head -n1)"
  if [[ -z "${path}" ]]; then
    path="$(printf "%s\n" "${out}" | sed -n 's/^package://p' | head -n1)"
  fi

  [[ -n "${path}" ]] || return 1
  printf "%s\n" "${path}"
}

get_device_file_mtime_epoch() {
  local device="$1"
  local device_path="$2"
  local out=""

  out="$("${ADB_BIN}" -s "${device}" shell stat -c %Y "${device_path}" 2>/dev/null | tr -d '\r')" || true
  out="$(printf "%s\n" "${out}" | awk '/^[0-9]+$/ {print; exit}')"
  if [[ -n "${out}" ]]; then
    printf "%s\n" "${out}"
    return 0
  fi

  out="$("${ADB_BIN}" -s "${device}" shell toybox stat -c %Y "${device_path}" 2>/dev/null | tr -d '\r')" || true
  out="$(printf "%s\n" "${out}" | awk '/^[0-9]+$/ {print; exit}')"
  if [[ -n "${out}" ]]; then
    printf "%s\n" "${out}"
    return 0
  fi

  return 1
}

get_apk_install_state_file() {
  local device="$1"
  local package_name="$2"
  local state_dir="${PROJECT_ROOT}/scripts/apks/.install-state"
  local safe_name=""

  safe_name="$(sanitize_report_name "${device}__${package_name}")"
  printf "%s/%s.env\n" "${state_dir}" "${safe_name}"
}

load_apk_install_state() {
  local state_file="$1"
  local apk_remote_mtime_epoch=""
  local apk_version_name=""
  local apk_version_code=""

  APK_STATE_REMOTE_MTIME_EPOCH=""
  APK_STATE_VERSION_NAME=""
  APK_STATE_VERSION_CODE=""

  [[ -f "${state_file}" ]] || return 1

  # shellcheck disable=SC1090
  source "${state_file}"

  APK_STATE_REMOTE_MTIME_EPOCH="${apk_remote_mtime_epoch:-}"
  APK_STATE_VERSION_NAME="${apk_version_name:-}"
  APK_STATE_VERSION_CODE="${apk_version_code:-}"
  return 0
}

save_apk_install_state() {
  local state_file="$1"
  local remote_mtime_epoch="$2"
  local apk_version_name="$3"
  local apk_version_code="$4"

  mkdir -p "$(dirname "${state_file}")"
  {
    printf "apk_remote_mtime_epoch=%q\n" "${remote_mtime_epoch}"
    printf "apk_version_name=%q\n" "${apk_version_name}"
    printf "apk_version_code=%q\n" "${apk_version_code}"
  } > "${state_file}"
}

clear_apk_install_state() {
  local state_file="$1"
  rm -f "${state_file}"
}

get_single_adb_device() {
  local devices
  local count

  devices="$(
    "${ADB_BIN}" devices | tr -d '\r' | awk 'NR>1 && $2=="device" {print $1}'
  )"

  count="$(printf "%s\n" "${devices}" | sed '/^[[:space:]]*$/d' | wc -l | tr -d ' ')"

  if [[ "${count}" -eq 0 ]]; then
    echo "Nenhum dispositivo ADB conectado." >&2
    return 1
  fi

  if [[ "${count}" -gt 1 ]]; then
    echo "Mais de um dispositivo ADB conectado. Conecte apenas um." >&2
    return 1
  fi

  echo "${devices}"
}

to_unix_path() {
  local win_path="$1"
  if [[ -z "${win_path}" ]]; then
    return 1
  fi

  if command -v cygpath >/dev/null 2>&1; then
    cygpath -u "${win_path}"
  else
    echo "${win_path}"
  fi
}

resolve_adb_bin() {
  local candidates=()
  local adb_from_path
  local sdk_win
  local sdk_path
  local candidate
  local best=""
  local best_ver=""

  if [[ -n "${ADB_BIN:-}" ]]; then
    candidates+=("${ADB_BIN}")
  fi

  if adb_from_path="$(command -v adb 2>/dev/null)"; then
    candidates+=("${adb_from_path}")
  fi

  sdk_win="$(
    powershell.exe -NoProfile -Command '
      $p = Join-Path $env:LOCALAPPDATA "Android\\Sdk\\platform-tools\\adb.exe"
      if (Test-Path $p) { $p }
    ' | tr -d "\r"
  )"
  if [[ -n "${sdk_win}" ]]; then
    sdk_path="$(to_unix_path "${sdk_win}")"
    candidates+=("${sdk_path}")
  fi

  for candidate in "${candidates[@]}"; do
    [[ -z "${candidate}" ]] && continue
    if [[ "${candidate}" != "adb" && ! -f "${candidate}" ]]; then
      continue
    fi

    local out
    local ver
    out="$("${candidate}" version 2>/dev/null | tr -d '\r')"
    ver="$(printf "%s\n" "${out}" | awk '/^Version / {print $2; exit}')"
    [[ -z "${ver}" ]] && continue
    ver="${ver%%-*}"

    if [[ -z "${best_ver}" || "$(printf '%s\n' "${best_ver}" "${ver}" | sort -V | tail -n1)" == "${ver}" ]]; then
      best="${candidate}"
      best_ver="${ver}"
    fi
  done

  if [[ -n "${best}" ]]; then
    echo "${best}"
    return 0
  fi

  return 1
}

resolve_aapt_bin() {
  local sdk_root="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"
  local bt_dirs=()
  local bt=""

  if command -v aapt >/dev/null 2>&1; then
    echo "aapt"
    return 0
  fi

  if [[ -z "${sdk_root}" && -n "${ADB_BIN:-}" ]]; then
    if [[ "${ADB_BIN}" == */platform-tools/adb || "${ADB_BIN}" == */platform-tools/adb.exe ]]; then
      sdk_root="$(dirname "$(dirname "${ADB_BIN}")")"
    fi
  fi

  if [[ -n "${sdk_root}" ]]; then
    shopt -s nullglob
    bt_dirs=("${sdk_root}"/build-tools/*)
    shopt -u nullglob

    if [[ ${#bt_dirs[@]} -gt 0 ]]; then
      bt="$(printf "%s\n" "${bt_dirs[@]}" | sort -V | tail -n1)"
      if [[ -f "${bt}/aapt" ]]; then
        echo "${bt}/aapt"
        return 0
      fi
      if [[ -f "${bt}/aapt.exe" ]]; then
        echo "${bt}/aapt.exe"
        return 0
      fi
    fi
  fi

  return 1
}

read_apk_badging_field() {
  local badging_line="$1"
  local field_name="$2"

  printf "%s\n" "${badging_line}" | awk -v field="${field_name}" '
    {
      for (i = 1; i <= NF; i++) {
        prefix = field "='\''"
        if (index($i, prefix) == 1) {
          value = substr($i, length(prefix) + 1)
          sub(/'\''$/, "", value)
          print value
          exit
        }
      }
    }
  '
}

get_apk_version_info() {
  local apk_path="$1"
  local aapt_bin
  local line=""
  local pkg=""
  local version_name=""
  local version_code=""

  if ! aapt_bin="$(resolve_aapt_bin)"; then
    return 1
  fi

  line="$("${aapt_bin}" dump badging "${apk_path}" 2>/dev/null | tr -d '\r' | awk '/^package: / {print; exit}')"
  if [[ -z "${line}" ]]; then
    return 1
  fi

  pkg="$(read_apk_badging_field "${line}" "name")"
  version_name="$(read_apk_badging_field "${line}" "versionName")"
  version_code="$(read_apk_badging_field "${line}" "versionCode")"

  if [[ -z "${pkg}" && -z "${version_name}" && -z "${version_code}" ]]; then
    return 1
  fi

  printf "%s|%s|%s\n" "${pkg}" "${version_name}" "${version_code}"
}

get_installed_version_info() {
  local device="$1"
  local package_name="$2"
  local out=""
  local version_name=""
  local version_code=""

  out="$("${ADB_BIN}" -s "${device}" shell dumpsys package "${package_name}" 2>/dev/null | tr -d '\r')"
  if [[ -z "${out}" ]]; then
    return 1
  fi

  version_name="$(printf "%s\n" "${out}" | sed -n "s/.*versionName=\\([^ ]*\\).*/\\1/p" | head -n1)"
  version_code="$(printf "%s\n" "${out}" | sed -n "s/.*versionCode=\\([^ ]*\\).*/\\1/p" | head -n1)"

  printf "%s|%s\n" "${version_name}" "${version_code}"
}

install_apk_on_device() {
  local device="$1"
  local apk_path="$2"
  local mode="${3:-replace}"
  local output=""
  local -a cmd=("${ADB_BIN}" -s "${device}" install)

  if [[ "${mode}" == "replace" ]]; then
    cmd+=(-r)
  fi
  cmd+=("${apk_path}")

  if output="$("${cmd[@]}" 2>&1 | tr -d '\r')"; then
    printf "%s\n" "${output}"
    return 0
  fi

  printf "%s\n" "${output}"
  return 1
}

set_adb_env() {
  local adb_dir
  local adb_root

  adb_dir="$(dirname "${ADB_BIN}")"
  if [[ -n "${adb_dir}" && "${adb_dir}" != "." ]]; then
    case ":${PATH}:" in
      *":${adb_dir}:"*) ;;
      *) export PATH="${adb_dir}:${PATH}" ;;
    esac
  fi

  if [[ "${ADB_BIN}" == */platform-tools/adb || "${ADB_BIN}" == */platform-tools/adb.exe ]]; then
    adb_root="$(dirname "${adb_dir}")"
    if [[ -n "${adb_root}" ]]; then
      export ANDROID_HOME="${ANDROID_HOME:-${adb_root}}"
      export ANDROID_SDK_ROOT="${ANDROID_SDK_ROOT:-${adb_root}}"
    fi
  fi
}

ensure_adb_server() {
  local adb_out

  if ! "${ADB_BIN}" start-server >/dev/null 2>&1; then
    echo "Erro: nao foi possivel iniciar o daemon do adb."
    exit 1
  fi

  adb_out="$("${ADB_BIN}" devices 2>&1 | tr -d '\r')"
  if printf "%s" "${adb_out}" | grep -qi "server version"; then
    echo "Conflito de versoes do adb detectado. Tentando reiniciar daemon..."
    powershell.exe -NoProfile -Command "Get-Process adb -ErrorAction SilentlyContinue | Stop-Process -Force" >/dev/null 2>&1 || true
    "${ADB_BIN}" kill-server >/dev/null 2>&1 || true
    if ! "${ADB_BIN}" start-server >/dev/null 2>&1; then
      echo "Erro: nao foi possivel reiniciar o daemon do adb."
      exit 1
    fi

    adb_out="$("${ADB_BIN}" devices 2>&1 | tr -d '\r')"
  fi

  if printf "%s" "${adb_out}" | grep -qi "server version"; then
    echo "Erro: conflito de versoes do adb detectado."
    echo "${adb_out}"
    echo "Feche qualquer ferramenta que esteja usando outro adb (ex.: Minimal ADB) e tente novamente."
    exit 1
  fi
}

ensure_adb_ready() {
  if [[ -z "${ADB_BIN:-}" ]]; then
    if ! ADB_BIN="$(resolve_adb_bin)"; then
      echo "Erro: comando \"adb\" nao encontrado no PATH do Git Bash."
      echo "Teste: adb --version"
      exit 1
    fi
  fi
  set_adb_env
  ensure_adb_server
}

log_adb_info() {
  local adb_out
  local pid

  echo "ADB bin: ${ADB_BIN}"
  adb_out="$("${ADB_BIN}" version | tr -d '\r')"
  echo "ADB version:"
  echo "${adb_out}"

  pid="$(
    powershell.exe -NoProfile -Command "Get-Process adb -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty Id" | tr -d '\r'
  )"
  if [[ -n "${pid}" ]]; then
    echo "ADB server PID: ${pid}"
  else
    echo "ADB server PID: (nao encontrado)"
  fi
}

ensure_apk_installed() {
  local apk_path=""
  local apk_info=""
  local apk_package=""
  local apk_version_name=""
  local apk_version_code=""
  local apk_remote_mtime_epoch=""
  local apk_remote_mtime_label=""
  local package_name="com.smartposv2"
  local device
  local state_file=""
  local installed_info=""
  local installed_version_name=""
  local installed_version_code=""
  local installed_base_apk_path=""
  local installed_apk_mtime_epoch=""
  local installed_apk_mtime_label=""
  local state_matches_latest="0"
  local versions_known="0"
  local versions_match_latest="0"
  local install_output=""
  local uninstall_output=""

  ensure_adb_ready
  log_adb_info

  if ! apk_path="$(find_latest_apk)"; then
    exit 1
  fi

  if apk_info="$(get_apk_version_info "${apk_path}")"; then
    IFS="|" read -r apk_package apk_version_name apk_version_code <<< "${apk_info}"
    if [[ -n "${apk_package}" ]]; then
      package_name="${apk_package}"
    fi
  fi

  if ! apk_remote_mtime_epoch="$(get_file_mtime_epoch "${apk_path}")"; then
    echo "Erro: nao foi possivel obter a data de modificacao da APK selecionada: ${apk_path}"
    exit 1
  fi
  apk_remote_mtime_label="$(format_epoch_utc "${apk_remote_mtime_epoch}")"

  device="$(get_single_adb_device)"
  state_file="$(get_apk_install_state_file "${device}" "${package_name}")"

  echo "APK selecionada: ${apk_path}"
  echo "APK mais recente do Drive (modificada em): ${apk_remote_mtime_label}"

  if "${ADB_BIN}" -s "${device}" shell pm list packages "${package_name}" | tr -d '\r' | grep -q "package:${package_name}"; then
    if installed_info="$(get_installed_version_info "${device}" "${package_name}")"; then
      IFS="|" read -r installed_version_name installed_version_code <<< "${installed_info}"
    fi

    if [[ -n "${apk_version_name:-}" || -n "${apk_version_code:-}" ]]; then
      echo "Versao APK do Drive: code=${apk_version_code:-?} name=${apk_version_name:-?}"
    fi
    if [[ -n "${installed_version_name:-}" || -n "${installed_version_code:-}" ]]; then
      echo "Versao instalada: code=${installed_version_code:-?} name=${installed_version_name:-?}"
    fi

    if installed_base_apk_path="$(get_installed_base_apk_path "${device}" "${package_name}")"; then
      echo "APK instalada no dispositivo: ${installed_base_apk_path}"
      if installed_apk_mtime_epoch="$(get_device_file_mtime_epoch "${device}" "${installed_base_apk_path}")"; then
        installed_apk_mtime_label="$(format_epoch_utc "${installed_apk_mtime_epoch}")"
        echo "APK instalada (modificada em): ${installed_apk_mtime_label}"

        if timestamps_match "${installed_apk_mtime_epoch}" "${apk_remote_mtime_epoch}"; then
          echo "APK instalada ja corresponde a APK mais recente do Drive."
          save_apk_install_state "${state_file}" "${apk_remote_mtime_epoch}" "${apk_version_name}" "${apk_version_code}"
          return 0
        fi
      else
        echo "Aviso: nao foi possivel obter a data de modificacao da APK instalada no dispositivo."
      fi
    else
      echo "Aviso: nao foi possivel identificar o caminho da APK instalada no dispositivo."
    fi

    if load_apk_install_state "${state_file}"; then
      if timestamps_match "${APK_STATE_REMOTE_MTIME_EPOCH}" "${apk_remote_mtime_epoch}"; then
        state_matches_latest="1"
      fi

      if [[ -n "${apk_version_name:-}${apk_version_code:-}${installed_version_name:-}${installed_version_code:-}" ]]; then
        versions_known="1"
        if [[ "${apk_version_name:-}" == "${installed_version_name:-}" && "${apk_version_code:-}" == "${installed_version_code:-}" ]]; then
          versions_match_latest="1"
        fi
      fi

      if [[ "${state_matches_latest}" -eq 1 && ( "${versions_known}" -eq 0 || "${versions_match_latest}" -eq 1 ) ]]; then
        echo "APK instalada confirmada pelo cache local de instalacao."
        return 0
      fi
    fi

    echo "APK instalada nao corresponde a APK mais recente do Drive."
    echo "Desinstalando ${package_name} do dispositivo ${device}..."
    if ! uninstall_output="$("${ADB_BIN}" -s "${device}" uninstall "${package_name}" 2>&1 | tr -d '\r')"; then
      echo "${uninstall_output}"
      exit 1
    fi
    echo "${uninstall_output}"
    clear_apk_install_state "${state_file}"
  else
    clear_apk_install_state "${state_file}"
    echo "APK nao instalada. Instalando no dispositivo ${device}..."
  fi

  if ! install_output="$(install_apk_on_device "${device}" "${apk_path}" "fresh")"; then
    echo "${install_output}"
    exit 1
  fi

  echo "${install_output}"
  save_apk_install_state "${state_file}" "${apk_remote_mtime_epoch}" "${apk_version_name}" "${apk_version_code}"
}

while [[ $# -gt 0 ]]; do
  case "${1}" in
    -h|--help|help)
      usage
      exit 0
      ;;
    --fast)
      FAST_MODE=1
      shift
      ;;
    --ultra-fast)
      ULTRA_FAST="1"
      shift
      ;;
    --report)
      if [[ -z "${2:-}" ]]; then
        echo "Opcao --report requer um valor (html|junit)." >&2
        exit 1
      fi
      REPORT_FORMAT="${2}"
      shift 2
      ;;
    --report-out)
      if [[ -z "${2:-}" ]]; then
        echo "Opcao --report-out requer um caminho." >&2
        exit 1
      fi
      REPORT_OUTPUT="${2}"
      shift 2
      ;;
    --show-tests)
      SHOW_TESTS="1"
      shift
      ;;
    --no-show-tests)
      SHOW_TESTS="0"
      shift
      ;;
    --show-actions)
      SHOW_ACTIONS="1"
      shift
      ;;
    --no-show-actions)
      SHOW_ACTIONS="0"
      shift
      ;;
    --skip-db-check)
      SKIP_DB_CHECK="1"
      shift
      ;;
    --skip-sql-bridge)
      SKIP_SQL_BRIDGE="1"
      shift
      ;;
    --)
      shift
      break
      ;;
    -*)
      echo "Opcao invalida: ${1}" >&2
      usage
      exit 1
      ;;
    *)
      break
      ;;
  esac
done

if [[ $# -eq 0 ]]; then
  usage
  exit 1
fi

MODE="${1:-}"
VALUE="${2:-}"
FLOW="$(resolve_flow "${MODE}" "${VALUE}")"
FLOW_PATH="${PROJECT_ROOT}/${FLOW}"
FLOW_SLUG="$(sanitize_report_name "${FLOW}")"
FLOW_IS_SMOKE_SUITE=0
FLOW_IS_DIRECTORY=0

if is_truthy "${ULTRA_FAST}"; then
  FAST_MODE=1
  SKIP_DB_CHECK=1
  SKIP_SQL_BRIDGE=1
fi

if [[ "${SHOW_TESTS}" == "auto" ]]; then
  if [[ "${MODE}" == "suite" || "${MODE}" == "regressivo" || -d "${FLOW_PATH}" ]]; then
    SHOW_TESTS="1"
  else
    SHOW_TESTS="0"
  fi
fi

if [[ "${SHOW_ACTIONS}" == "auto" ]]; then
  SHOW_ACTIONS="0"
fi

if [[ ! -e "${FLOW_PATH}" ]]; then
  echo "Fluxo nao encontrado: ${FLOW}"
  usage
  exit 1
fi

if [[ -d "${FLOW_PATH}" ]]; then
  FLOW_IS_DIRECTORY=1
fi

if is_smoke_suite_file "${FLOW_PATH}"; then
  FLOW_IS_SMOKE_SUITE=1
fi

echo ""
echo "====================================="
echo "Maestro runner - LOCAL"
echo "Flow: ${FLOW}"
echo "Env base : ${ENV_FILE}"
echo "Env cache: ${RUNTIME_ENV_FILE}"
if [[ "${FAST_MODE}" -eq 1 ]]; then
  echo "Modo     : FAST (sem validacao/instalacao de APK)"
fi
echo "====================================="
echo ""

if ! command -v maestro >/dev/null 2>&1; then
  echo "Erro: comando 'maestro' nao encontrado no PATH do Git Bash."
  echo "Teste: maestro --version"
  exit 1
fi

if [[ ! -f "${ENV_FILE}" ]]; then
  echo "Arquivo default.env nao encontrado: ${ENV_FILE}"
  exit 1
fi

# ==================================================
# 0) Validar ADB e instalar APK (se necessario)
# ==================================================
if [[ "${FAST_MODE}" -eq 1 ]]; then
  echo "Modo rapido: pulando validacao/instalacao de APK."
  ensure_adb_ready
  log_adb_info
  get_single_adb_device >/dev/null
else
  ensure_apk_installed
fi

# ==================================================
# 2) Preparar cache de ambiente (carrega IP/vars uma vez)
# ==================================================
ensure_runtime_env
echo "Env ativo: ${ACTIVE_ENV_FILE}"

# ==================================================
# 3) Montar argumentos --env KEY=VALUE para Maestro
#    (resolve 'undefined' com 100% de garantia)
# ==================================================
echo "Carregando variaveis e injetando no Maestro..."

ENV_ARGS=()
declare -A ENV_INDEX=()
ENV_SCRIPT_KEYS=()
ENV_ARGS_KEYS=()
ENV_USED_KEYS=()

ENV_SCRIPT_KEYS["AS3_HOST"]=1
ENV_SCRIPT_KEYS["AS3_DB"]=1
ENV_SCRIPT_KEYS["AS3_USER"]=1
ENV_SCRIPT_KEYS["AS3_PASSWORD"]=1
ENV_SCRIPT_KEYS["AS3_PORT"]=1
ENV_SCRIPT_KEYS["SQL_BRIDGE_HOST"]=1
ENV_SCRIPT_KEYS["SQL_BRIDGE_PORT"]=1
ENV_SCRIPT_KEYS["KEEP_SQL_BRIDGE"]=1
ENV_SCRIPT_KEYS["IP_LOCAL"]=1
ENV_SCRIPT_KEYS["SERVICE_PROCESS_NAME"]=1
ENV_SCRIPT_KEYS["SERVICE_START_CMD"]=1
ENV_SCRIPT_KEYS["SERVICE_START_CWD"]=1
ENV_SCRIPT_KEYS["SERVICE_START_WAIT_MS"]=1
ENV_SCRIPT_KEYS["SERVICE_START_WAIT_HOST"]=1
ENV_SCRIPT_KEYS["SERVICE_START_WAIT_PORT"]=1

collect_flow_context "${FLOW_PATH}"

if is_truthy "${ULTRA_FAST}" && flow_requires_sql_bridge; then
  SKIP_SQL_BRIDGE=0
  echo "Fluxo usa acoes SQL; mantendo SQL bridge ativo mesmo em --ultra-fast."
fi

for key in "${!ENV_USED_KEYS[@]}"; do
  ENV_ARGS_KEYS["$key"]=1
done

cleanup_legacy_env_arg_caches
load_env_args_in_memory "${ACTIVE_ENV_FILE}"

set_env() {
  local key="$1"
  local val="$2"

  apply_env_value "${key}" "${val}"

  if [[ "${ACTIVE_ENV_FILE}" == "${RUNTIME_ENV_FILE}" && -f "${RUNTIME_ENV_FILE}" ]]; then
    upsert_env_key "${RUNTIME_ENV_FILE}" "${key}" "${val}"
  fi
}

set_env_if_empty() {
  local key="$1"
  local default="$2"

  if [[ -z "${!key:-}" ]]; then
    set_env "${key}" "${default}"
    echo "Loaded (default): ${key}"
  fi
}

# ==================================================
# 4) Garantir conexao com o banco AutomacaoSmart
# ==================================================
set_env_if_empty "AS3_HOST" "localhost"
set_env_if_empty "AS3_DB" "SmartPOS_automacao"
set_env_if_empty "AS3_USER" "postgres"
set_env_if_empty "AS3_PASSWORD" "postgres"
set_env_if_empty "AS3_PORT" "5432"

echo ""
echo "Testando conexao com o banco ${AS3_DB} (${AS3_HOST}:${AS3_PORT})..."
if ! is_truthy "${SKIP_DB_CHECK}"; then
  if ! ensure_python_bin; then
    echo "Erro: Python nao encontrado para executar scripts/autosystem.py."
    exit 1
  fi
  if ! "${PY_BIN}" "${PROJECT_ROOT}/scripts/autosystem.py" exec --sql "select 1" > /dev/null; then
    echo "Erro: nao foi possivel conectar no banco ${AS3_DB} em ${AS3_HOST}:${AS3_PORT}."
    echo "Verifique AS3_HOST/AS3_DB/AS3_USER/AS3_PASSWORD/AS3_PORT em ${ACTIVE_ENV_FILE}."
    exit 1
  fi
  echo "Conexao OK."
else
  echo "Checagem do banco desativada."
fi

# ==================================================
# 5) SQL bridge (para runScript JS)
# ==================================================
set_env_if_empty "SQL_BRIDGE_HOST" "127.0.0.1"
set_env_if_empty "SQL_BRIDGE_PORT" "5055"
set_env_if_empty "KEEP_SQL_BRIDGE" "0"

BRIDGE_LOG_OUT="${PROJECT_ROOT_WIN}\\.sql-bridge.out.log"
BRIDGE_LOG_ERR="${PROJECT_ROOT_WIN}\\.sql-bridge.err.log"

start_sql_bridge() {
  local host="${SQL_BRIDGE_HOST}"
  local port="${SQL_BRIDGE_PORT}"
  local py_bin_win=""

  # Se ja estiver ativo, nao inicia outro
  if powershell.exe -NoProfile -Command "try { \$c = New-Object Net.Sockets.TcpClient; \$c.Connect('${host}', ${port}); \$c.Close(); exit 0 } catch { exit 1 }"; then
    echo "SQL bridge ja esta ativo em ${host}:${port}."
    return 0
  fi

  if ! ensure_python_bin; then
    echo "Erro: Python nao encontrado para iniciar o SQL bridge."
    exit 1
  fi

  if ! py_bin_win="$(resolve_python_bin_win)"; then
    echo "Erro: nao foi possivel resolver o caminho do Python para o SQL bridge."
    exit 1
  fi

  echo "Iniciando SQL bridge em ${host}:${port}..."
  local script_path_win="${PROJECT_ROOT_WIN}\\scripts\\maestro\\sql_bridge.py"
  powershell.exe -NoProfile -Command "& { \$script='${script_path_win}'; Start-Process -WindowStyle Hidden -FilePath '${py_bin_win}' -ArgumentList @(\$script, '--host', '${host}', '--port', '${port}') -RedirectStandardOutput '${BRIDGE_LOG_OUT}' -RedirectStandardError '${BRIDGE_LOG_ERR}' }"

  # aguarda subir
  for i in {1..25}; do
    if powershell.exe -NoProfile -Command "try { \$c = New-Object Net.Sockets.TcpClient; \$c.Connect('${host}', ${port}); \$c.Close(); exit 0 } catch { exit 1 }"; then
      echo "SQL bridge ativo."
      return 0
    fi
    sleep 0.2
  done

  echo "Erro: SQL bridge nao iniciou. Veja ${BRIDGE_LOG_OUT} e ${BRIDGE_LOG_ERR}"
  exit 1
}

stop_sql_bridge() {
  local host="${SQL_BRIDGE_HOST}"
  local port="${SQL_BRIDGE_PORT}"

  powershell.exe -NoProfile -Command "
    Get-CimInstance Win32_Process -Filter \"Name='python.exe' OR Name='py.exe'\" |
      Where-Object {
        (\$_.CommandLine -match 'sql_bridge.py') -and (\$_.CommandLine -match \"--host ${host}\") -and (\$_.CommandLine -match \"--port ${port}\")
      } |
      ForEach-Object { Stop-Process -Id \$_.ProcessId -Force }
  " >/dev/null 2>&1 || true
}

prepare_device_for_maestro() {
  local device=""

  device="$(get_single_adb_device 2>/dev/null || true)"
  if [[ -z "${device}" ]]; then
    return 0
  fi

  echo "Preparando dispositivo ${device} para o Maestro..."
  "${ADB_BIN}" -s "${device}" wait-for-device >/dev/null 2>&1 || true
  "${ADB_BIN}" -s "${device}" shell input keyevent KEYCODE_WAKEUP >/dev/null 2>&1 || true
  "${ADB_BIN}" -s "${device}" shell wm dismiss-keyguard >/dev/null 2>&1 || true
  "${ADB_BIN}" -s "${device}" shell input keyevent 82 >/dev/null 2>&1 || true
  sleep 1
}

if ! is_truthy "${SKIP_SQL_BRIDGE}"; then
  start_sql_bridge
  if is_truthy "${KEEP_SQL_BRIDGE}"; then
    echo "KEEP_SQL_BRIDGE=1: SQL bridge sera mantido ativo apos a execucao."
  fi
else
  echo "SQL bridge desativado."
fi

trap on_exit EXIT

prepare_device_for_maestro

echo ""
echo "Executando Maestro..."
echo ""

MAESTRO_ARGS=()
CONVERT_XML=""
CONVERT_HTML=""
CONVERT_ALLURE_RESULTS=""
CONVERT_ALLURE_REPORT=""

if [[ -n "${REPORT_FORMAT}" ]]; then
  case "${REPORT_FORMAT}" in
    html|junit|allure) ;;
    *)
      echo "Formato de relatorio invalido: ${REPORT_FORMAT}. Use html, junit ou allure." >&2
      exit 1
      ;;
  esac

  if [[ -z "${REPORT_DIR}" ]]; then
    REPORT_DIR="${PROJECT_ROOT}/relatorios"
  fi
  mkdir -p "${REPORT_DIR}"

  if [[ -z "${REPORT_OUTPUT}" && "${REPORT_FORMAT}" != "allure" ]]; then
    timestamp="$(date +%Y%m%d_%H%M%S)"
    flow_slug="$(sanitize_report_name "${FLOW}")"
    if [[ "${REPORT_FORMAT}" == "html" ]]; then
      ext="html"
    else
      ext="xml"
    fi
    REPORT_OUTPUT="${REPORT_DIR}/${flow_slug}-${timestamp}.${ext}"
  fi

  if [[ "${REPORT_FORMAT}" == "html" ]]; then
    HTML_OUTPUT="${REPORT_OUTPUT}"
    if [[ "${HTML_OUTPUT}" != *.html ]]; then
      HTML_OUTPUT="${HTML_OUTPUT}.html"
    fi
    mkdir -p "$(dirname "${HTML_OUTPUT}")"
    if [[ "${REPORT_HTML_MODE}" != "maestro" ]]; then
      echo "Aviso: REPORT_HTML_MODE=detailed foi removido; usando HTML nativo do Maestro."
    fi
    MAESTRO_ARGS+=(--format html --output "${HTML_OUTPUT}")
    echo "Relatorio: ${HTML_OUTPUT} (html/maestro)"
  elif [[ "${REPORT_FORMAT}" == "allure" ]]; then
    timestamp="$(date +%Y%m%d_%H%M%S)"
    flow_slug="$(sanitize_report_name "${FLOW}")"
    ALLURE_RESULTS_DIR="${REPORT_DIR}/allure-results/${flow_slug}-${timestamp}"
    if [[ -n "${REPORT_OUTPUT}" ]]; then
      ALLURE_REPORT_DIR="${REPORT_OUTPUT}"
    else
      ALLURE_REPORT_DIR="${REPORT_DIR}/allure-report/${flow_slug}-${timestamp}"
    fi
    mkdir -p "${ALLURE_RESULTS_DIR}"
    MAESTRO_ARGS+=(--format junit --output "${ALLURE_RESULTS_DIR}/report.xml")
    CONVERT_ALLURE_RESULTS="${ALLURE_RESULTS_DIR}"
    CONVERT_ALLURE_REPORT="${ALLURE_REPORT_DIR}"
    echo "Relatorio: ${ALLURE_REPORT_DIR} (allure)"
  else
    XML_OUTPUT="${REPORT_OUTPUT}"
    if [[ "${XML_OUTPUT}" != *.xml ]]; then
      XML_OUTPUT="${XML_OUTPUT}.xml"
    fi
    mkdir -p "$(dirname "${XML_OUTPUT}")"
    MAESTRO_ARGS+=(--format junit --output "${XML_OUTPUT}")
    echo "Relatorio: ${XML_OUTPUT} (junit)"
  fi
fi

MAESTRO_EXIT_CODE=0

if is_truthy "${SHOW_TESTS}" && ! is_truthy "${SHOW_ACTIONS}"; then
  start_maestro_log_tail
fi

if is_truthy "${SHOW_ACTIONS}"; then
  echo ""
  echo "Acoes em execucao:"
  if [[ -n "${REPORT_FORMAT}" ]]; then
    start_maestro_action_log_tail
  fi
  if [[ "${FLOW_IS_DIRECTORY}" -eq 1 && -z "${REPORT_FORMAT}" ]]; then
    if ! run_directory_flows_with_actions "${FLOW_PATH}"; then
      MAESTRO_EXIT_CODE=1
    fi
  elif [[ "${FLOW_IS_SMOKE_SUITE}" -eq 1 && -z "${REPORT_FORMAT}" ]]; then
    if ! run_smoke_suite_with_actions "${FLOW_PATH}"; then
      MAESTRO_EXIT_CODE=1
    fi
  else
    if ! maestro test "${FLOW_PATH}" "${ENV_ARGS[@]}" "${MAESTRO_ARGS[@]}" 2>&1 | filter_known_maestro_noise | format_maestro_actions; then
      MAESTRO_EXIT_CODE=1
    fi
  fi
else
  if ! maestro test "${FLOW_PATH}" "${ENV_ARGS[@]}" "${MAESTRO_ARGS[@]}" 2>&1 | filter_known_maestro_noise; then
    MAESTRO_EXIT_CODE=1
  fi
fi

if [[ -n "${CONVERT_ALLURE_RESULTS}" && -n "${CONVERT_ALLURE_REPORT}" ]]; then
  if ! ensure_allure_bin; then
    echo "Erro: comando 'allure' nao encontrado no PATH." >&2
    echo "Instale o Allure Commandline e tente novamente." >&2
    exit 1
  fi
  mkdir -p "$(dirname "${CONVERT_ALLURE_REPORT}")"
  if ! "${ALLURE_BIN}" generate "${CONVERT_ALLURE_RESULTS}" --clean -o "${CONVERT_ALLURE_REPORT}"; then
    echo "Erro: falha ao gerar relatorio Allure."
    exit 1
  fi
  echo "Relatorio Allure gerado em: ${CONVERT_ALLURE_REPORT}"
fi

if [[ "${MAESTRO_EXIT_CODE}" -ne 0 ]]; then
  echo ""
  echo "Execucao finalizada com falhas."
  exit "${MAESTRO_EXIT_CODE}"
fi

echo ""
echo "Execucao finalizada com sucesso."
```

## scripts/flows.txt

`$lang
ACTIONS
- runFlow: ../_shared/actions/abertura-caixa.yaml
- runFlow: ../_shared/actions/ativa-produtos-sem-ean.yaml
- runFlow: ../_shared/actions/ativa-regrade-preco.yaml
- runFlow: ../_shared/actions/baixa-combustivel-data-desabilitado.yaml
- runFlow: ../_shared/actions/baixa-combustivel-data-habilitado.yaml
- runFlow: ../_shared/actions/bloqueio-regrade-preco.yaml
- runFlow: ../_shared/actions/desabilita-agrupamento-cx-senha.yaml
- runFlow: ../_shared/actions/desabilita-agrupamento-cx.yaml
- runFlow: ../_shared/actions/desabilita-combustivel.yaml
- runFlow: ../_shared/actions/desabilita-forma-outras.yaml
- runFlow: ../_shared/actions/desabilita-forma-pagto-dinheiro.yaml
- runFlow: ../_shared/actions/desabilita-forma-pagto-prazo.yaml
- runFlow: ../_shared/actions/desabilita-produtos.yaml
- runFlow: ../_shared/actions/desativa-produtos-sem-ean.yaml
- runFlow: ../_shared/actions/estoque-negativo-produto-nao.yaml
- runFlow: ../_shared/actions/estoque-negativo-produto-sim.yaml
- runFlow: ../_shared/actions/fechamento-caixa.yaml
- runFlow: ../_shared/actions/habilita-agrupamento-cx-senha.yaml
- runFlow: ../_shared/actions/habilita-agrupamento-cx.yaml
- runFlow: ../_shared/actions/habilita-combustivel.yaml
- runFlow: ../_shared/actions/habilita-forma-outras-pix.yaml
- runFlow: ../_shared/actions/habilita-forma-pagto-dinheiro.yaml
- runFlow: ../_shared/actions/habilita-forma-pagto-qr-linx.yaml
- runFlow: ../_shared/actions/habilita-formas-pagtos.yaml
- runFlow: ../_shared/actions/habilita-produtos.yaml
- runFlow: ../_shared/actions/inserir-combustivel.yaml
- runFlow: ../_shared/actions/nao-permite-estoque-negativo.yaml
- runFlow: ../_shared/actions/nao-solicita-login-smart.yaml
- runFlow: ../_shared/actions/permite-estoque-negativo.yaml
- runFlow: ../_shared/actions/restart-smartpos.yaml
- runFlow: ../_shared/actions/solicita-login-smart.yaml

CASOS_DE_TESTE
[001 - Ativacao]
- runFlow: ../001 - Ativacao/01 - Ativacao-invalida.yaml
- runFlow: ../001 - Ativacao/02 - Ativacao-homologacao.yaml
- runFlow: ../001 - Ativacao/03 - Ativacao-Nuvem.yaml
- runFlow: ../001 - Ativacao/04 - Ativacao-local.yaml
- runFlow: ../001 - Ativacao/05 - Ativacao-login-desabilitado.yaml
- runFlow: ../001 - Ativacao/06 - Ativacao-login-habilitado.yaml

[002 - Login]
- runFlow: ../002 - Login/01 - Login-local.yaml
- runFlow: ../002 - Login/02 - Opcao-nao-estou-conseguindo-acessar.yaml
- runFlow: ../002 - Login/03 - Login-nuvem.yaml
- runFlow: ../002 - Login/04 - Login-com-usuario-invalido.yaml
- runFlow: ../002 - Login/05 - Login-com-id-de-usuario.yaml
- runFlow: ../002 - Login/06 - Realizar-logoff.yaml

[003 - Consulta]
- runFlow: ../003 - Consulta/01 - Consulta-vendas-lista-vazia.yaml
- runFlow: ../003 - Consulta/02 - Consulta-produtos-listagem.yaml
- runFlow: ../003 - Consulta/03 - Consulta-produtos-busca.yaml
- runFlow: ../003 - Consulta/04 - Consulta-vendas-atualizar-lista.yaml
- runFlow: ../003 - Consulta/05 - Teste-agente.yaml

[004 - Credito]
- runFlow: ../004 - Credito/01 - Credito-acesso-tela.yaml
- runFlow: ../004 - Credito/02 - Credito-busca-clientes-encontrados.yaml
- runFlow: ../004 - Credito/03 - Credito-consulta-detalhes-cliente.yaml
- runFlow: ../004 - Credito/04 - Credito-motoristas-listagem.yaml
- runFlow: ../004 - Credito/05 - Credito-limites-motorista.yaml

[005 - Sangria]
- runFlow: ../005 - Sangria/01 - Sangria-completa.yaml
- runFlow: ../005 - Sangria/02 - Sangria-sem-valor.yaml

[006 - Suprimento]
- runFlow: ../006 - Suprimento/01 - Suprimento-completo.yaml
- runFlow: ../006 - Suprimento/02 - Suprimento-sem-valor.yaml

[007 - Configuracoes]
- runFlow: ../007 - Configuracoes/01 - Reconfigurar.yaml

[008 - Menu-atendimento]
- runFlow: ../008 - Menu-atendimento/01 - Loading-bicos-abastecimentos.yaml
- runFlow: ../008 - Menu-atendimento/02 - Login-caixa-agrupado.yaml
- runFlow: ../008 - Menu-atendimento/03 - Login-caixa-agrupado-senha.yaml

[009 - Carrinho]
- runFlow: ../009 - Carrinho/01 - Adiciona-produto.yaml
- runFlow: ../009 - Carrinho/02 - Adiciona-abastecimento.yaml
- runFlow: ../009 - Carrinho/03 - Adiciona-comanda.yaml
- runFlow: ../009 - Carrinho/04 - Limpar-carrinho.yaml

[010 - Vendas]
- runFlow: ../010 - Vendas/01 - Venda-produto-dinheiro.yaml
- runFlow: ../010 - Vendas/02 - Venda-produto-cliente.yaml
- runFlow: ../010 - Vendas/03 - Venda-produto-notaPrazo.yaml
- runFlow: ../010 - Vendas/04 - Venda-abastecimento-dinheiro.yaml
- runFlow: ../010 - Vendas/05 - Venda-abastecimento-notaPrazo.yaml

SUITES
- runFlow: ../Smoke/ativacao.yaml
- runFlow: ../Smoke/login.yaml
- runFlow: ../Smoke/consulta.yaml
- runFlow: ../Smoke/credito.yaml
- runFlow: ../Smoke/sangria.yaml
- runFlow: ../Smoke/suprimento.yaml
- runFlow: ../Smoke/configuracoes.yaml
- runFlow: ../Smoke/menu-atendimento.yaml
- runFlow: ../Smoke/carrinho.yaml
- runFlow: ../Smoke/vendas.yaml
- runFlow: ../Smoke/regressivo.yaml

UTEIS
- runFlow: ../Uteis/Abertura-de-caixa.yaml
- runFlow: ../Uteis/Adicao-cliente.yaml
- runFlow: ../Uteis/clearState.yaml
- runFlow: ../Uteis/Fechamento-de-caixa.yaml
- runFlow: ../Uteis/Menu-ajuda.yaml
- runFlow: ../Uteis/Reset.yaml
- runFlow: ../Uteis/Setup-inteligente.yaml
- runFlow: ../Uteis/Timeout-conexao.yaml

SHARED
- runFlow: ../_shared/sql-runner.yaml

CONFIG
- runFlow: ../config.yaml
```

## scripts/comandos-testes.txt

`$lang
Ativacao
./scripts/run.sh teste "flows/001 - Ativacao/01 - Ativacao-invalida.yaml"
./scripts/run.sh teste "flows/001 - Ativacao/02 - Ativacao-homologacao.yaml"
./scripts/run.sh teste "flows/001 - Ativacao/03 - Ativacao-Nuvem.yaml"
./scripts/run.sh teste "flows/001 - Ativacao/04 - Ativacao-local.yaml"
./scripts/run.sh teste "flows/001 - Ativacao/05 - Ativacao-login-desabilitado.yaml"
./scripts/run.sh teste "flows/001 - Ativacao/06 - Ativacao-login-habilitado.yaml"

Login
./scripts/run.sh teste "flows/002 - Login/01 - Login-local.yaml"
./scripts/run.sh teste "flows/002 - Login/02 - Opcao-nao-estou-conseguindo-acessar.yaml"
./scripts/run.sh teste "flows/002 - Login/03 - Login-nuvem.yaml"
./scripts/run.sh teste "flows/002 - Login/04 - Login-com-usuario-invalido.yaml"
./scripts/run.sh teste "flows/002 - Login/05 - Login-com-id-de-usuario.yaml"
./scripts/run.sh teste "flows/002 - Login/06 - Realizar-logoff.yaml"

Consulta
./scripts/run.sh teste "flows/003 - Consulta/01 - Consulta-vendas-lista-vazia.yaml"
./scripts/run.sh teste "flows/003 - Consulta/02 - Consulta-produtos-listagem.yaml"
./scripts/run.sh teste "flows/003 - Consulta/03 - Consulta-produtos-busca.yaml"
./scripts/run.sh teste "flows/003 - Consulta/04 - Consulta-vendas-atualizar-lista.yaml"
./scripts/run.sh teste "flows/003 - Consulta/05 - Teste-agente.yaml"

Credito
./scripts/run.sh teste "flows/004 - Credito/01 - Credito-acesso-tela.yaml"
./scripts/run.sh teste "flows/004 - Credito/02 - Credito-busca-clientes-encontrados.yaml"
./scripts/run.sh teste "flows/004 - Credito/03 - Credito-consulta-detalhes-cliente.yaml"
./scripts/run.sh teste "flows/004 - Credito/04 - Credito-motoristas-listagem.yaml"
./scripts/run.sh teste "flows/004 - Credito/05 - Credito-limites-motorista.yaml"

Sangria
./scripts/run.sh teste "flows/005 - Sangria/01 - Sangria-completa.yaml"
./scripts/run.sh teste "flows/005 - Sangria/02 - Sangria-sem-valor.yaml"

Suprimento
./scripts/run.sh teste "flows/006 - Suprimento/01 - Suprimento-completo.yaml"
./scripts/run.sh teste "flows/006 - Suprimento/02 - Suprimento-sem-valor.yaml"

Configuracoes
./scripts/run.sh teste "flows/007 - Configuracoes/01 - Reconfigurar.yaml"

Menu-atendimento
./scripts/run.sh teste "flows/008 - Menu-atendimento/01 - Loading-bicos-abastecimentos.yaml"
./scripts/run.sh teste "flows/008 - Menu-atendimento/02 - Login-caixa-agrupado.yaml"
./scripts/run.sh teste "flows/008 - Menu-atendimento/03 - Login-caixa-agrupado-senha.yaml"

Carrinho
./scripts/run.sh teste "flows/009 - Carrinho/01 - Adiciona-produto.yaml"
./scripts/run.sh teste "flows/009 - Carrinho/02 - Adiciona-abastecimento.yaml"
./scripts/run.sh teste "flows/009 - Carrinho/03 - Adiciona-comanda.yaml"
./scripts/run.sh teste "flows/009 - Carrinho/04 - Limpar-carrinho.yaml"

Vendas
./scripts/run.sh teste "flows/010 - Vendas/01 - Venda-produto-dinheiro.yaml"
./scripts/run.sh teste "flows/010 - Vendas/02 - Venda-produto-cliente.yaml"
./scripts/run.sh teste "flows/010 - Vendas/03 - Venda-produto-notaPrazo.yaml"
./scripts/run.sh teste "flows/010 - Vendas/04 - Venda-abastecimento-dinheiro.yaml"
./scripts/run.sh teste "flows/010 - Vendas/05 - Venda-abastecimento-notaPrazo.yaml"

Uteis
./scripts/run.sh teste "flows/Uteis/Abertura-de-caixa.yaml"
./scripts/run.sh teste "flows/Uteis/Adicao-cliente.yaml"
./scripts/run.sh teste "flows/Uteis/clearState.yaml"
./scripts/run.sh teste "flows/Uteis/Fechamento-de-caixa.yaml"
./scripts/run.sh teste "flows/Uteis/Menu-ajuda.yaml"
./scripts/run.sh teste "flows/Uteis/Reset.yaml"
./scripts/run.sh teste "flows/Uteis/Setup-inteligente.yaml"
./scripts/run.sh teste "flows/Uteis/Timeout-conexao.yaml"

Smoke (suites)
./scripts/run.sh suite ativacao
./scripts/run.sh suite login
./scripts/run.sh suite consulta
./scripts/run.sh suite credito
./scripts/run.sh suite sangria
./scripts/run.sh suite suprimento
./scripts/run.sh suite configuracoes
./scripts/run.sh suite menu-atendimento
./scripts/run.sh suite carrinho
./scripts/run.sh suite vendas

Regressivo (suite completa)
./scripts/run.sh regressivo

Modo rapido
./scripts/run.sh --fast teste "flows/001 - Ativacao/01 - Ativacao-invalida.yaml"
./scripts/run.sh --fast suite vendas
./scripts/run.sh --fast regressivo

Modo ultra-rapido
./scripts/run.sh --ultra-fast teste "flows/001 - Ativacao/01 - Ativacao-invalida.yaml"
./scripts/run.sh --ultra-fast suite vendas
./scripts/run.sh --ultra-fast regressivo
./scripts/ultra-fast-html.sh suite vendas
./scripts/ultra-fast-html.sh regressivo
./scripts/ultra-fast-pdf.sh suite vendas
./scripts/ultra-fast-pdf.sh regressivo

Relatorios
./scripts/report-pdf.sh regressivo

SQL direto
py scripts/autosystem.py exec --sql "select 1"
py scripts/autosystem.py exec --sql "update tabela set coluna = 'valor' where id = 1"
py scripts/autosystem.py --host localhost --db SmartPOS_automacao --user postgres --password postgres --port 5432 exec --sql "select 1"

SQL direto (arquivos)
py scripts/autosystem.py exec --sql "$(cat scripts/sql/AberturaCaixa__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/AtivaProdutosSemEAN__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/AtivaRegradePreco__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/BaixaCombustivelDataDesabilitado__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/BaixaCombustivelDataHabilitado__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/BloqueioRegradePreco__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/BloqueioRegradePreco__02.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/DesabilitaAgrupamentoCx__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/DesabilitaAgrupamentoCxSenha__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/DesabilitaCombustivel__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/DesabilitaFormaOutras__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/DesabilitaFormaPagtoDinheiro__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/DesabilitaFormaPagtoPrazo__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/DesabilitaProdutos__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/DesativaProdutosSemEAN__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/EstoqueNegativoProdutoNao__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/EstoqueNegativoProdutoSim__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/FechamentoCaixa__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/HabilitaAgrupamentoCx__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/HabilitaAgrupamentoCxSenha__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/HabilitaCombustivel__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/HabilitaFormaOutrasPix__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/HabilitaFormaPagtoDinheiro__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/HabilitaFormaPagtoQRLinx__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/HabilitaFormasPagtos__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/HabilitaProdutos__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/InserirCombustivel__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/NaoPermiteEstoqueNegativo__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/NaoPermiteEstoqueNegativo__02.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/NaoSolicitaLoginSmart__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/NaoSolicitaLoginSmart__02.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/PermiteEstoqueNegativo__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/SolicitaLoginSmart__01.sql)"
py scripts/autosystem.py exec --sql "$(cat scripts/sql/SolicitaLoginSmart__02.sql)"
```


