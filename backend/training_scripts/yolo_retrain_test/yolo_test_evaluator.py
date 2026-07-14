"""Evaluate experimental YOLO weights on held-out images."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import cv2
import numpy as np

from yolo_retrain_paths import IMAGE_SUFFIXES
from yolo_data_yaml import normalize_data_yaml


@dataclass(frozen=True)
class YoloTestEvalConfig:
    weights_path: Path
    data_yaml: Path | None = None
    image_dir: Path | None = None
    output_dir: Path | None = None
    conf: float = 0.15
    imgsz: int = 320
    device: str = "0"
    max_images: int | None = None
    write_previews: bool = True


@dataclass
class EvalStats:
    images_scored: int = 0
    images_with_detection: int = 0
    total_detections: int = 0
    per_image: list[dict[str, Any]] = field(default_factory=list)


class YoloTestEvaluator:
    """Score detection recall on a folder and optionally render preview overlays."""

    def __init__(self, config: YoloTestEvalConfig) -> None:
        self._config = config
        self._stats = EvalStats()

    @property
    def stats(self) -> EvalStats:
        return self._stats

    def evaluate(self) -> dict[str, Any]:
        if not self._config.weights_path.is_file():
            raise FileNotFoundError(f"Weights not found: {self._config.weights_path}")

        from ultralytics import YOLO  # noqa: PLC0415

        model = YOLO(str(self._config.weights_path))
        summary: dict[str, Any] = {
            "evaluated_at": datetime.now(timezone.utc).isoformat(),
            "weights_path": str(self._config.weights_path.resolve()),
            "conf": self._config.conf,
            "imgsz": self._config.imgsz,
        }

        if self._config.data_yaml is not None and self._config.data_yaml.is_file():
            data_yaml = normalize_data_yaml(self._config.data_yaml)
            val_metrics = model.val(
                data=str(data_yaml),
                split="test",
                imgsz=self._config.imgsz,
                conf=self._config.conf,
                device=self._config.device,
                verbose=False,
            )
            summary["ultralytics_val"] = self._extract_val_metrics(val_metrics)

        image_paths = self._resolve_image_paths()
        if image_paths:
            self._score_image_folder(model, image_paths)
            summary["folder_eval"] = {
                "image_dir": str(self._config.image_dir.resolve())
                if self._config.image_dir
                else None,
                "images_scored": self._stats.images_scored,
                "images_with_detection": self._stats.images_with_detection,
                "detection_rate": round(
                    self._stats.images_with_detection / max(1, self._stats.images_scored),
                    4,
                ),
                "total_detections": self._stats.total_detections,
                "per_image": self._stats.per_image,
            }

        if self._config.output_dir is not None:
            self._config.output_dir.mkdir(parents=True, exist_ok=True)
            report_path = self._config.output_dir / "eval_report.json"
            report_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
            summary["report_path"] = str(report_path.resolve())

        return summary

    def _resolve_image_paths(self) -> list[Path]:
        if self._config.image_dir is None:
            return []

        if not self._config.image_dir.is_dir():
            raise FileNotFoundError(f"Image directory not found: {self._config.image_dir}")

        paths = sorted(
            path
            for path in self._config.image_dir.rglob("*")
            if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
        )
        if self._config.max_images is not None:
            paths = paths[: self._config.max_images]
        return paths

    def _score_image_folder(self, model: Any, image_paths: list[Path]) -> None:
        preview_dir = None
        if self._config.write_previews and self._config.output_dir is not None:
            preview_dir = self._config.output_dir / "previews"
            preview_dir.mkdir(parents=True, exist_ok=True)

        for image_path in image_paths:
            results = model.predict(
                source=str(image_path),
                imgsz=self._config.imgsz,
                conf=self._config.conf,
                verbose=False,
                device=self._config.device,
            )
            detection_count = 0
            top_detection: dict[str, Any] | None = None

            if results:
                boxes = getattr(results[0], "boxes", None)
                if boxes is not None and len(boxes) > 0:
                    detection_count = len(boxes)
                    xywhn = boxes.xywhn.cpu().numpy()
                    confidences = boxes.conf.cpu().numpy()
                    best_index = int(np.argmax(confidences))
                    x_center, y_center, width, height = (
                        float(value) for value in xywhn[best_index]
                    )
                    top_detection = {
                        "confidence": round(float(confidences[best_index]), 4),
                        "x_center": round(x_center, 4),
                        "y_center": round(y_center, 4),
                        "width": round(width, 4),
                        "height": round(height, 4),
                    }

            self._stats.images_scored += 1
            if detection_count > 0:
                self._stats.images_with_detection += 1
            self._stats.total_detections += detection_count
            self._stats.per_image.append(
                {
                    "image": str(image_path),
                    "detection_count": detection_count,
                    "top_detection": top_detection,
                }
            )

            if preview_dir is not None and detection_count > 0:
                annotated = results[0].plot()
                preview_path = preview_dir / f"{image_path.stem}_pred.jpg"
                cv2.imwrite(str(preview_path), annotated)

    @staticmethod
    def _extract_val_metrics(val_results: Any) -> dict[str, Any]:
        metrics = getattr(val_results, "results_dict", None) or {}
        if not metrics and hasattr(val_results, "box"):
            box = val_results.box
            metrics = {
                "metrics/precision(B)": float(getattr(box, "mp", 0.0)),
                "metrics/recall(B)": float(getattr(box, "mr", 0.0)),
                "metrics/mAP50(B)": float(getattr(box, "map50", 0.0)),
                "metrics/mAP50-95(B)": float(getattr(box, "map", 0.0)),
            }
        return {str(key): float(value) for key, value in metrics.items()}
