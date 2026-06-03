"""Per-run file naming for weights, history, and evaluation outputs."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from config import DEFAULT_RUN_ID, LOGS_DIR, MODELS_DIR, TRAINING_MANIFEST_PATH


def normalize_run_id(run_id: str) -> str:
    """Filesystem-safe run code (e.g. run004, run_004)."""
    cleaned = re.sub(r"[^0-9a-zA-Z_]+", "", run_id.strip())
    if not cleaned:
        raise ValueError(f"Invalid run id: {run_id!r}")
    return cleaned


@dataclass(frozen=True)
class RunArtifacts:
    """Paths for a single training run identifier."""

    run_id: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "run_id", normalize_run_id(self.run_id))

    @property
    def weights_file(self) -> str:
        return f"{self.run_id}.weights.h5"

    @property
    def weights_path(self) -> Path:
        return MODELS_DIR / self.weights_file

    @property
    def history_path(self) -> Path:
        return LOGS_DIR / f"{self.run_id}_training_history.pkl"

    @property
    def history_file(self) -> str:
        return self.history_path.name


def build_run_artifacts(run_id: str | None = None) -> RunArtifacts:
    return RunArtifacts(run_id or DEFAULT_RUN_ID)


def resolve_run_artifacts(run_id: str | None = None) -> RunArtifacts:
    """Use explicit run_id, else last manifest, else DEFAULT_RUN_ID."""
    if run_id:
        return build_run_artifacts(run_id)
    if TRAINING_MANIFEST_PATH.exists():
        data = json.loads(TRAINING_MANIFEST_PATH.read_text(encoding="utf-8"))
        manifest_run = data.get("run_id")
        if manifest_run:
            return build_run_artifacts(str(manifest_run))
    return build_run_artifacts(DEFAULT_RUN_ID)
