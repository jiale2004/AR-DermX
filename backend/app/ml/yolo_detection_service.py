"""Ultralytics YOLO detector for live AR bounding-box overlays.

Default weights: ``runs/detect/train_tight/weights/best.pt`` (Grad-CAM pseudo-label
tight model). Override via ``YOLO_WEIGHTS_PATH`` to trial external Ultralytics
exports (e.g. Roboflow YOLOv8 download).
"""

from __future__ import annotations

import logging
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from app.core.config import get_settings

logger = logging.getLogger(__name__)

_MAX_DETECTIONS = 1
_DEFAULT_CONFIDENCE = 0.25
# Pseudo-label boxes often span most of the frame; clamp for live AR display.
_MAX_DISPLAY_SIDE_FRACTION = 0.65
_MAX_DISPLAY_AREA_FRACTION = 0.42


@dataclass(frozen=True)
class YoloDetection:
    """One normalized detection box from YOLO inference."""

    label: str
    confidence: float
    x_center: float
    y_center: float
    width: float
    height: float


class YoloDetectionService:
    """Loads YOLO weights once and runs detection on 224×224 RGB frames."""

    def __init__(self) -> None:
        self._settings = get_settings()
        self._model: Any = None
        self._weights_path: str | None = None
        self._lock = threading.RLock()

    @property
    def weights_path(self) -> str:
        configured = self._settings.yolo_weights_path.strip()
        if configured:
            candidate = Path(configured)
            if not candidate.is_absolute():
                backend_dir = Path(__file__).resolve().parents[2]
                candidate = (backend_dir / candidate).resolve()
            return str(candidate)

        repo_root = Path(__file__).resolve().parents[3]
        return str(repo_root / "runs" / "detect" / "train_tight" / "weights" / "best.pt")

    def load(self) -> None:
        """Load Ultralytics weights when enabled and the file exists."""
        if not self._settings.yolo_detection_enabled:
            logger.info("YOLO live detection disabled via settings.")
            return

        path = self.weights_path
        if not Path(path).is_file():
            logger.warning("YOLO weights not found at %s; live detections disabled.", path)
            self._model = None
            self._weights_path = None
            return

        try:
            from ultralytics import YOLO  # noqa: PLC0415
        except ImportError:
            logger.warning(
                "ultralytics is not installed; live YOLO detections disabled. "
                "Install with: pip install ultralytics"
            )
            self._model = None
            self._weights_path = None
            return

        with self._lock:
            if self._model is not None and self._weights_path == path:
                return
            try:
                self._model = YOLO(path)
                self._weights_path = path
                logger.info("YOLO detector loaded from %s", path)
            except Exception:
                logger.exception("Failed to load YOLO weights from %s", path)
                self._model = None
                self._weights_path = None

    def is_ready(self) -> bool:
        return self._model is not None

    def detect(self, image_rgb: np.ndarray) -> list[YoloDetection]:
        """Run YOLO on an H×W×3 uint8/float RGB image resized to model input."""
        if not self._settings.yolo_detection_enabled:
            return []

        with self._lock:
            if self._model is None:
                self.load()
            model = self._model

        if model is None:
            return []

        confidence = max(0.01, min(1.0, self._settings.yolo_confidence_threshold))
        try:
            results = model.predict(
                source=image_rgb,
                imgsz=224,
                conf=confidence,
                verbose=False,
            )
        except Exception:
            logger.exception("YOLO inference failed.")
            return []

        if not results:
            return []

        result = results[0]
        boxes = getattr(result, "boxes", None)
        if boxes is None or len(boxes) == 0:
            return []

        names = getattr(result, "names", None) or getattr(model, "names", {}) or {}
        detections: list[YoloDetection] = []

        xywhn = boxes.xywhn.cpu().numpy()
        confidences = boxes.conf.cpu().numpy()
        class_ids = boxes.cls.cpu().numpy().astype(int)

        for index in range(len(xywhn)):
            class_id = int(class_ids[index])
            label = str(names.get(class_id, names.get(str(class_id), f"class_{class_id}")))
            x_center, y_center, width, height = (float(value) for value in xywhn[index])
            detections.append(
                YoloDetection(
                    label=label,
                    confidence=float(confidences[index]),
                    x_center=_clamp01(x_center),
                    y_center=_clamp01(y_center),
                    width=_clamp01(width),
                    height=_clamp01(height),
                )
            )

        detections.sort(key=lambda item: item.confidence, reverse=True)
        clamped = [_clamp_box_for_display(item) for item in detections[:_MAX_DETECTIONS]]
        return [item for item in clamped if item.width > 0.0 and item.height > 0.0]


def _clamp_box_for_display(detection: YoloDetection) -> YoloDetection:
    width = min(detection.width, _MAX_DISPLAY_SIDE_FRACTION)
    height = min(detection.height, _MAX_DISPLAY_SIDE_FRACTION)
    area = width * height
    if area > _MAX_DISPLAY_AREA_FRACTION > 0.0:
        scale = (_MAX_DISPLAY_AREA_FRACTION / area) ** 0.5
        width *= scale
        height *= scale

    half_width = width * 0.5
    half_height = height * 0.5
    x_center = max(half_width, min(1.0 - half_width, detection.x_center))
    y_center = max(half_height, min(1.0 - half_height, detection.y_center))
    return YoloDetection(
        label=detection.label,
        confidence=detection.confidence,
        x_center=_clamp01(x_center),
        y_center=_clamp01(y_center),
        width=_clamp01(width),
        height=_clamp01(height),
    )


def _clamp01(value: float) -> float:
    return max(0.0, min(1.0, value))
