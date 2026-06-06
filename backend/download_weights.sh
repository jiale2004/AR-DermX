#!/usr/bin/env bash
# AR-DermX: fetch trained Keras/TensorFlow weights into backend/models/ (not tracked in Git).
# Default: run004.weights.h5 (Run 004 production checkpoint). Override with WEIGHTS_FILENAME.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_DIR="${SCRIPT_DIR}/models"
FILENAME="${WEIGHTS_FILENAME:-run004.weights.h5}"
DEST="${TARGET_DIR}/${FILENAME}"

mkdir -p "${TARGET_DIR}"

if [[ -f "${DEST}" ]]; then
  echo "Weight file already present: ${DEST}"
  exit 0
fi

# TODO: set WEIGHTS_URL to a signed URL or your artifact host.
# Example: export WEIGHTS_URL="https://example.com/releases/best_weights_b0.weights.h5"
WEIGHTS_URL="${WEIGHTS_URL:-}"

if [[ -z "${WEIGHTS_URL}" ]]; then
  echo "WEIGHTS_URL is not set. Set it to the download location for ${FILENAME}."
  echo "Example: export WEIGHTS_URL='https://your-host/artifacts/best_weights_b0.weights.h5'"
  echo "Then re-run: bash download_weights.sh"
  exit 1
fi

echo "Downloading ${FILENAME} to ${TARGET_DIR}..."
curl -fL --retry 3 --retry-delay 2 -o "${DEST}" "${WEIGHTS_URL}"
echo "Saved: ${DEST}"
