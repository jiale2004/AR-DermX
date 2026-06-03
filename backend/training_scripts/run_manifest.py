"""Persist reproducibility metadata for a training run."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True)
class TrainingRunManifest:
    run_id: str
    training_seed: int
    sampling_seed: int
    deterministic_ops: bool
    num_classes: int
    hparams_path: str
    weights_file: str
    history_file: str
    run_label: str = "run_004_triage10_no_optuna"

    def save_json(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            **asdict(self),
            "saved_at_utc": datetime.now(timezone.utc).isoformat(),
        }
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
