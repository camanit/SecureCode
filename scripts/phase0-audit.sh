#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${1:-.}"
OUT_DIR="${2:-.}"
QUICK_FLAG="${3:-}"

if command -v python3 >/dev/null 2>&1; then
  PY_BIN="python3"
elif command -v python >/dev/null 2>&1; then
  PY_BIN="python"
else
  echo "[ERROR] Python 3 is required to run phase0_audit.py." >&2
  exit 1
fi

if [[ "${QUICK_FLAG}" == "--quick" ]]; then
  "${PY_BIN}" "${SCRIPT_DIR}/phase0_audit.py" "${TARGET}" --out-dir "${OUT_DIR}" --quick
else
  "${PY_BIN}" "${SCRIPT_DIR}/phase0_audit.py" "${TARGET}" --out-dir "${OUT_DIR}"
fi
