"""Train experimental YOLOv8n weights (not production integration)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from yolo_data_yaml import normalize_data_yaml


@dataclass(frozen=True)
class YoloTestTrainConfig:
    data_yaml: Path
    project_dir: Path
    run_name: str
    epochs: int = 30
    imgsz: int = 320
    batch: int = 16
    confidence: float = 0.25
    device: str = "0"
    seed: int = 1337
    patience: int = 20
    workers: int = 8
    single_cls: bool = True
    resume: bool = False


class YoloTestTrainer:
    """Wrap Ultralytics training for isolated test runs."""

    def __init__(self, config: YoloTestTrainConfig) -> None:
        self._config = config

    def train(self) -> dict[str, Any]:
        if not self._config.data_yaml.is_file():
            raise FileNotFoundError(f"data.yaml not found: {self._config.data_yaml}")

        data_yaml = normalize_data_yaml(self._config.data_yaml)

        from ultralytics import YOLO  # noqa: PLC0415

        model = YOLO("yolov8n.pt")
        results = model.train(
            data=str(data_yaml),
            epochs=self._config.epochs,
            imgsz=self._config.imgsz,
            batch=self._config.batch,
            project=str(self._config.project_dir),
            name=self._config.run_name,
            exist_ok=True,
            pretrained=True,
            device=self._config.device,
            seed=self._config.seed,
            patience=self._config.patience,
            workers=self._config.workers,
            single_cls=self._config.single_cls,
            resume=self._config.resume,
            verbose=True,
        )

        run_dir = self._config.project_dir / self._config.run_name
        best_weights = run_dir / "weights" / "best.pt"
        last_weights = run_dir / "weights" / "last.pt"

        summary = {
            "trained_at": datetime.now(timezone.utc).isoformat(),
            "run_name": self._config.run_name,
            "run_dir": str(run_dir.resolve()),
            "best_weights": str(best_weights.resolve()) if best_weights.is_file() else None,
            "last_weights": str(last_weights.resolve()) if last_weights.is_file() else None,
            "epochs": self._config.epochs,
            "imgsz": self._config.imgsz,
            "batch": self._config.batch,
            "single_cls": self._config.single_cls,
            "results_type": type(results).__name__,
        }

        report_path = run_dir / "train_report.json"
        report_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        return summary
