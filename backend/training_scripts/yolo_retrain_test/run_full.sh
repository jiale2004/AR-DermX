#!/usr/bin/env bash
# Full YOLO retrain on HPC: unpack zip -> prepare -> train 40 epochs -> eval.
# Does NOT touch production YOLO_WEIGHTS_PATH or train_tight weights.
#
# Upload lesions.zip to the node, then:
#
#   cd ~/AR-DermX/backend/training_scripts/yolo_retrain_test
#   source ~/AR-DermX/.venv-hpc/bin/activate   # or your venv
#   export LESIONS_ZIP=~/uploads/lesions.zip  # optional if zip is in a default path
#   ./run_full.sh
#
# Env overrides:
#   LESIONS_ZIP   path to zip (default: search common locations)
#   EPOCHS        default 40
#   IMGSZ         default 320
#   BATCH         default 16
#   EVAL_CONF     default 0.15
#   SKIP_UNPACK=1 if backend/dataset/lesions already exists and is complete
#   SKIP_PREPARE=1 if lesions_single_class already prepared
#
# Complete dataset (re-run after full lesions.zip upload):
#   train ~8800 images, val ~1100, test ~1100 (check_lesions_dataset.py warnings = none)
#   export LESIONS_ZIP=~/uploads/lesions.zip && ./run_full.sh
#   or: python unpack_lesions_zip.py --zip "$LESIONS_ZIP" && ./run_full.sh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
REPO_ROOT="$(cd "${BACKEND_DIR}/.." && pwd)"

EPOCHS="${EPOCHS:-40}"
IMGSZ="${IMGSZ:-320}"
BATCH="${BATCH:-16}"
EVAL_CONF="${EVAL_CONF:-0.15}"
SKIP_UNPACK="${SKIP_UNPACK:-0}"
SKIP_PREPARE="${SKIP_PREPARE:-0}"

cd "${SCRIPT_DIR}"

PYTHON_BIN="${PYTHON_BIN:-python3}"
if [[ -x "${REPO_ROOT}/.venv-hpc/bin/python" ]]; then
  PYTHON_BIN="${REPO_ROOT}/.venv-hpc/bin/python"
elif [[ -x "${BACKEND_DIR}/.venv-hpc/bin/python" ]]; then
  PYTHON_BIN="${BACKEND_DIR}/.venv-hpc/bin/python"
elif [[ -x "${REPO_ROOT}/.venv/bin/python" ]]; then
  PYTHON_BIN="${REPO_ROOT}/.venv/bin/python"
elif [[ -x "${BACKEND_DIR}/.venv/bin/python" ]]; then
  PYTHON_BIN="${BACKEND_DIR}/.venv/bin/python"
fi

echo "Using Python: ${PYTHON_BIN}"
echo "Repo root: ${REPO_ROOT}"

if [[ "${SKIP_UNPACK}" != "1" ]]; then
  echo ""
  echo "== Step 0/4: Unpack lesions zip =="
  if [[ -n "${LESIONS_ZIP:-}" ]]; then
    "${PYTHON_BIN}" unpack_lesions_zip.py --zip "${LESIONS_ZIP}"
  else
    "${PYTHON_BIN}" unpack_lesions_zip.py
  fi
else
  echo ""
  echo "== Step 0/4: SKIP_UNPACK=1 (using existing backend/dataset/lesions) =="
fi

echo ""
echo "== Step 1/4: Health check =="
"${PYTHON_BIN}" check_lesions_dataset.py || true

if [[ "${SKIP_PREPARE}" != "1" ]]; then
  echo ""
  echo "== Step 2/4: Prepare full single-class dataset =="
  # Auto holdout 10% from train if images/val is missing.
  "${PYTHON_BIN}" prepare_lesions_single_class.py
  "${PYTHON_BIN}" repair_data_yaml.py
else
  echo ""
  echo "== Step 2/4: SKIP_PREPARE=1 =="
  "${PYTHON_BIN}" repair_data_yaml.py
fi

echo ""
echo "== Step 3/4: Train full YOLOv8n (${EPOCHS} epochs, imgsz ${IMGSZ}, batch ${BATCH}) =="
"${PYTHON_BIN}" train_yolo_test.py \
  --run-name full \
  --epochs "${EPOCHS}" \
  --imgsz "${IMGSZ}" \
  --batch "${BATCH}"

WEIGHTS="${REPO_ROOT}/runs/detect/full/weights/best.pt"
DATA_YAML="${BACKEND_DIR}/dataset/yolo_retrain_test/lesions_single_class/data.yaml"
TEST_IMAGES="${BACKEND_DIR}/dataset/yolo_retrain_test/lesions_single_class/images/test"

echo ""
echo "== Step 4/4: Evaluate full weights =="
"${PYTHON_BIN}" evaluate_yolo_test.py \
  --weights "${WEIGHTS}" \
  --data-yaml "${DATA_YAML}" \
  --image-dir "${TEST_IMAGES}" \
  --conf "${EVAL_CONF}" \
  --imgsz "${IMGSZ}"

if [[ -d "${BACKEND_DIR}/dataset/final_split/test" ]]; then
  echo ""
  echo "== Bonus: domain-shift eval on AR-DermX final_split/test =="
  ./run_eval_ardermx.sh full || true
fi

echo ""
echo "Full retrain complete (experimental — not wired into the app)."
echo "  Weights: ${WEIGHTS}"
echo "  Eval:    ${REPO_ROOT}/runs/detect/full/eval/eval_report.json"
echo "  Optional threshold compare:"
echo "    python compare_yolo_thresholds.py --weights ${WEIGHTS} --thresholds 0.25,0.35,0.55"
