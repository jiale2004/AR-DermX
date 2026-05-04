"""Serializable hyperparameters for training and Optuna."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass
class TrainingHyperparams:
    best_lr: float
    fine_tune_lr: float
    phase2_epochs: int
    phase3_epochs: int
    unfreeze_top_n: int
    dropout_after_gap: float
    dropout_before_softmax: float
    dense_units: int
    l2_reg: float
    label_smoothing: float
    early_stopping_patience: int
    reduce_lr_patience_phase2: int
    reduce_lr_patience_phase3: int

    @classmethod
    def defaults(cls) -> TrainingHyperparams:
        from config import BEST_LR, FINE_TUNE_LR

        return cls(
            best_lr=float(BEST_LR),
            fine_tune_lr=float(FINE_TUNE_LR),
            phase2_epochs=15,
            phase3_epochs=20,
            unfreeze_top_n=30,
            dropout_after_gap=0.4,
            dropout_before_softmax=0.3,
            dense_units=256,
            l2_reg=0.001,
            label_smoothing=0.1,
            early_stopping_patience=6,
            reduce_lr_patience_phase2=3,
            reduce_lr_patience_phase3=2,
        )

    @classmethod
    def tuning_budget(cls, base: TrainingHyperparams | None = None) -> TrainingHyperparams:
        """Shorter schedule for Optuna trials."""
        b = base or cls.defaults()
        return cls(
            **{
                **asdict(b),
                "phase2_epochs": 8,
                "phase3_epochs": 12,
                "early_stopping_patience": 4,
            }
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def save_json(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")

    @classmethod
    def load_json(cls, path: Path) -> TrainingHyperparams:
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls(**data)

    @classmethod
    def load_for_training(cls, explicit_path: Path | None = None) -> TrainingHyperparams:
        from config import OPTUNA_BEST_HPARAMS_PATH

        if explicit_path is not None:
            if not explicit_path.exists():
                raise FileNotFoundError(f"Hyperparameter file not found: {explicit_path}")
            return cls.load_json(explicit_path)
        if OPTUNA_BEST_HPARAMS_PATH.exists():
            return cls.load_json(OPTUNA_BEST_HPARAMS_PATH)
        return cls.defaults()
