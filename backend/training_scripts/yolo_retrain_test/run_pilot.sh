#!/usr/bin/env bash
# Pilot pipeline: local prep subset -> GPU train -> eval.
# Does NOT touch production YOLO_WEIGHTS_PATH or train_tight weights.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"

cd "${SCRIPT_DIR}"

PYTHON_BIN="${PYTHON_BIN:-python3}"
if [[ -x "${BACKEND_DIR}/.venv/bin/python" ]]; then
  PYTHON_BIN="${BACKEND_DIR}/.venv/bin/python"
elif [[ -x "${BACKEND_DIR}/.venv-hpc/bin/python" ]]; then
  PYTHON_BIN="${BACKEND_DIR}/.venv-hpc/bin/python"
fi

echo "== Step 0/3: Check backend/dataset/lesions =="
"${PYTHON_BIN}" check_lesions_dataset.py || true

echo ""
echo "== Step 1/3: Prepare pilot subset (300 images per split) =="
"${PYTHON_BIN}" prepare_lesions_single_class.py --max-per-split 300 --holdout-val-from-train 0.1

echo ""
echo "== Step 2/3: Train pilot YOLOv8n (20 epochs, imgsz 320) =="
"${PYTHON_BIN}" train_yolo_test.py --run-name pilot --epochs 20 --imgsz 320 --batch 16

echo ""
echo "== Step 3/3: Evaluate pilot weights on prepared test split =="
"${PYTHON_BIN}" evaluate_yolo_test.py \
  --weights "${BACKEND_DIR}/runs/detect/yolo_retrain_test/pilot/weights/best.pt" \
  --data-yaml "${BACKEND_DIR}/dataset/yolo_retrain_test/lesions_single_class/data.yaml" \
  --image-dir "${BACKEND_DIR}/dataset/yolo_retrain_test/lesions_single_class/images/test" \
  --conf 0.15 \
  --imgsz 320

echo ""
echo "Pilot complete. Review:"
echo "  ${BACKEND_DIR}/runs/detect/yolo_retrain_test/pilot/weights/best.pt"
echo "  ${BACKEND_DIR}/runs/detect/yolo_retrain_test/pilot/eval/eval_report.json"
echo "  ${BACKEND_DIR}/runs/detect/yolo_retrain_test/pilot/eval/previews/"
