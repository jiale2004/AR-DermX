#!/usr/bin/env bash
# Trial experimental weights with existing backend smoke test (no code changes).
# Temporarily overrides YOLO_WEIGHTS_PATH for one command only.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"

RUN_NAME="${1:-full}"
WEIGHTS_PATH="${BACKEND_DIR}/../runs/detect/${RUN_NAME}/weights/best.pt"
IMAGE_PATH="${2:-}"
CONF="${YOLO_CONFIDENCE_THRESHOLD:-0.15}"

PYTHON_BIN="${PYTHON_BIN:-python3}"
if [[ -x "${BACKEND_DIR}/.venv/bin/python" ]]; then
  PYTHON_BIN="${BACKEND_DIR}/.venv/bin/python"
elif [[ -x "${BACKEND_DIR}/.venv-hpc/bin/python" ]]; then
  PYTHON_BIN="${BACKEND_DIR}/.venv-hpc/bin/python"
fi

if [[ ! -f "${WEIGHTS_PATH}" ]]; then
  echo "Weights not found: ${WEIGHTS_PATH}" >&2
  exit 1
fi

cd "${BACKEND_DIR}"

CMD=("${PYTHON_BIN}" scripts/yolo_live_smoke_test.py)
if [[ -n "${IMAGE_PATH}" ]]; then
  CMD+=("--image" "${IMAGE_PATH}")
fi

YOLO_WEIGHTS_PATH="${WEIGHTS_PATH}" YOLO_CONFIDENCE_THRESHOLD="${CONF}" "${CMD[@]}"
