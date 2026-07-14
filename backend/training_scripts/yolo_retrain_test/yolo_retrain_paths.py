"""Default paths for experimental YOLO retrain (not wired into production)."""

from __future__ import annotations

from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
_TRAINING_SCRIPTS_DIR = _SCRIPT_DIR.parent
_BACKEND_DIR = _TRAINING_SCRIPTS_DIR.parent
_REPO_ROOT = _BACKEND_DIR.parent

# Local lesions YOLO dataset (Zenodo export lives here).
DEFAULT_LESIONS_SOURCE_DIR = _BACKEND_DIR / "dataset" / "lesions"

# Prepared Ultralytics dataset (single-class skin_lesion).
DEFAULT_PREPARED_DATASET_DIR = _BACKEND_DIR / "dataset" / "yolo_retrain_test" / "lesions_single_class"

# Ultralytics training outputs (separate from production train_tight).
DEFAULT_TRAIN_PROJECT_DIR = _BACKEND_DIR / "runs" / "detect" / "yolo_retrain_test"

PILOT_RUN_NAME = "pilot"
FULL_RUN_NAME = "full"

DEFAULT_SINGLE_CLASS_NAME = "skin_lesion"

BACKGROUND_CLASS_NAME_HINTS: tuple[str, ...] = (
    "bgd",
    "background",
    "healthy",
    "healthy_skin",
    "healthy skin",
    "normal",
    "normal_skin",
)

IMAGE_SUFFIXES: frozenset[str] = frozenset(
    {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"}
)
