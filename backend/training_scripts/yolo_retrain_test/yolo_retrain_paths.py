"""Default paths for experimental YOLO retrain (not wired into production)."""

from __future__ import annotations

from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
_TRAINING_SCRIPTS_DIR = _SCRIPT_DIR.parent
_BACKEND_DIR = _TRAINING_SCRIPTS_DIR.parent
_REPO_ROOT = _BACKEND_DIR.parent

# Local lesions YOLO dataset (Zenodo export lives here).
DEFAULT_LESIONS_SOURCE_DIR = _BACKEND_DIR / "dataset" / "lesions"

# Common upload locations for a lesions.zip on Mac/HPC before unpack.
DEFAULT_LESIONS_ZIP_CANDIDATES: tuple[Path, ...] = (
    _BACKEND_DIR / "dataset" / "lesions.zip",
    _BACKEND_DIR / "dataset" / "uploads" / "lesions.zip",
    _REPO_ROOT / "lesions.zip",
    Path.home() / "uploads" / "lesions.zip",
    Path.home() / "lesions.zip",
)

# Prepared Ultralytics dataset (single-class skin_lesion).
DEFAULT_PREPARED_DATASET_DIR = _BACKEND_DIR / "dataset" / "yolo_retrain_test" / "lesions_single_class"

# Ultralytics training outputs (repo-root runs/detect/{pilot,full}).
DEFAULT_TRAIN_PROJECT_DIR = _REPO_ROOT / "runs" / "detect"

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
