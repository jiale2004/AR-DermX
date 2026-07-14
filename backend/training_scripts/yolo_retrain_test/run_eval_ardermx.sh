#!/usr/bin/env bash
# Optional: score trained test weights against AR-DermX final_split images.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"

RUN_NAME="${1:-pilot}"
WEIGHTS_PATH="${BACKEND_DIR}/runs/detect/yolo_retrain_test/${RUN_NAME}/weights/best.pt"
TEST_IMAGE_DIR="${BACKEND_DIR}/dataset/final_split/test"

PYTHON_BIN="${PYTHON_BIN:-python3}"
if [[ -x "${BACKEND_DIR}/.venv/bin/python" ]]; then
  PYTHON_BIN="${BACKEND_DIR}/.venv/bin/python"
elif [[ -x "${BACKEND_DIR}/.venv-hpc/bin/python" ]]; then
  PYTHON_BIN="${BACKEND_DIR}/.venv-hpc/bin/python"
fi

cd "${SCRIPT_DIR}"

if [[ ! -f "${WEIGHTS_PATH}" ]]; then
  echo "Weights not found: ${WEIGHTS_PATH}" >&2
  exit 1
fi

if [[ ! -d "${TEST_IMAGE_DIR}" ]]; then
  echo "AR-DermX test split not found: ${TEST_IMAGE_DIR}" >&2
  echo "Skipping domain-shift check." >&2
  exit 0
fi

"${PYTHON_BIN}" evaluate_yolo_test.py \
  --weights "${WEIGHTS_PATH}" \
  --image-dir "${TEST_IMAGE_DIR}" \
  --output-dir "${BACKEND_DIR}/runs/detect/yolo_retrain_test/${RUN_NAME}/eval_ardermx_test" \
  --max-images 80 \
  --conf 0.10 \
  --imgsz 320

echo ""
echo "Domain-shift eval written to:"
echo "  ${BACKEND_DIR}/runs/detect/yolo_retrain_test/${RUN_NAME}/eval_ardermx_test/"
