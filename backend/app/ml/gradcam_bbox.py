"""
Derive normalized YOLO bounding boxes from Grad-CAM saliency heatmaps.

Used for pseudo-labeling detection datasets when only image-level class
labels exist. Boxes highlight where the classifier attends for a given class.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional

import cv2
import numpy as np


class BboxExtractionStatus(str, Enum):
    OK = "ok"
    CLAMPED = "clamped"
    EMPTY_HEATMAP = "empty_heatmap"
    BELOW_MIN_AREA = "below_min_area"
    FALLBACK_CENTER = "fallback_center"


@dataclass(frozen=True)
class YoloBoundingBox:
    """Normalized YOLO box: class_index and (x_center, y_center, width, height) in [0, 1]."""

    class_index: int
    x_center: float
    y_center: float
    width: float
    height: float
    status: BboxExtractionStatus

    def to_yolo_line(self) -> str:
        return (
            f"{self.class_index} "
            f"{self.x_center:.6f} {self.y_center:.6f} "
            f"{self.width:.6f} {self.height:.6f}"
        )

    def to_pixel_rect(self, image_w: int, image_h: int) -> tuple[int, int, int, int]:
        return pixel_rect_from_yolo(
            self.x_center,
            self.y_center,
            self.width,
            self.height,
            image_w,
            image_h,
        )


class GradCamBoundingBoxExtractor:
    """
    Converts a 2D Grad-CAM heatmap into a single detection box per image.

    Pipeline: threshold → morphology → largest contour → padded axis-aligned rect
    → optional size clamp for tighter pseudo-labels.
    """

    def __init__(
        self,
        *,
        threshold_fraction: float = 0.25,
        min_area_fraction: float = 0.01,
        padding_fraction: float = 0.06,
        fallback_box_fraction: float = 0.72,
        max_box_side_fraction: float = 1.0,
        max_box_area_fraction: float = 1.0,
        shrink_mask_iterations: int = 0,
    ) -> None:
        self._threshold_fraction = threshold_fraction
        self._min_area_fraction = min_area_fraction
        self._padding_fraction = padding_fraction
        self._fallback_box_fraction = fallback_box_fraction
        self._max_box_side_fraction = max_box_side_fraction
        self._max_box_area_fraction = max_box_area_fraction
        self._shrink_mask_iterations = max(0, shrink_mask_iterations)

    def extract(
        self,
        heatmap: np.ndarray,
        class_index: int,
        *,
        allow_fallback: bool = True,
    ) -> Optional[YoloBoundingBox]:
        height, width = self._resolve_shape(heatmap)
        if height <= 0 or width <= 0:
            return None

        normalized = self._normalize_heatmap(heatmap, height, width)
        if float(np.max(normalized)) <= 0.0:
            if not allow_fallback:
                return None
            return self._center_fallback_box(class_index, BboxExtractionStatus.EMPTY_HEATMAP)

        mask = self._build_mask(normalized)
        contour = self._largest_contour(mask)
        if contour is None:
            if not allow_fallback:
                return None
            return self._center_fallback_box(class_index, BboxExtractionStatus.EMPTY_HEATMAP)

        x, y, box_w, box_h = cv2.boundingRect(contour)
        area_fraction = (box_w * box_h) / float(width * height)
        if area_fraction < self._min_area_fraction:
            if not allow_fallback:
                return YoloBoundingBox(
                    class_index=class_index,
                    x_center=0.5,
                    y_center=0.5,
                    width=0.0,
                    height=0.0,
                    status=BboxExtractionStatus.BELOW_MIN_AREA,
                )
            return self._center_fallback_box(class_index, BboxExtractionStatus.BELOW_MIN_AREA)

        padded = self._apply_padding(x, y, box_w, box_h, width, height)
        x_center, y_center, norm_w, norm_h = self._pixel_rect_to_yolo(padded, width, height)
        clamped_center, clamped_size, was_clamped = self._clamp_normalized_box(
            x_center,
            y_center,
            norm_w,
            norm_h,
        )
        status = BboxExtractionStatus.CLAMPED if was_clamped else BboxExtractionStatus.OK
        return YoloBoundingBox(
            class_index=class_index,
            x_center=clamped_center[0],
            y_center=clamped_center[1],
            width=clamped_size[0],
            height=clamped_size[1],
            status=status,
        )

    @staticmethod
    def draw_preview(
        image_rgb: np.ndarray,
        box: YoloBoundingBox,
        *,
        color_bgr: tuple[int, int, int] = (46, 204, 113),
        thickness: int = 2,
    ) -> np.ndarray:
        """Render a box on a copy of ``image_rgb`` for QC review."""
        preview = np.asarray(image_rgb, dtype=np.uint8).copy()
        height, width = preview.shape[:2]
        x1, y1, x2, y2 = box.to_pixel_rect(width, height)
        cv2.rectangle(preview, (x1, y1), (x2, y2), color_bgr, thickness)
        return preview

    @staticmethod
    def _resolve_shape(heatmap: np.ndarray) -> tuple[int, int]:
        array = np.asarray(heatmap, dtype=np.float32)
        if array.ndim != 2:
            return 0, 0
        return int(array.shape[0]), int(array.shape[1])

    @staticmethod
    def _normalize_heatmap(heatmap: np.ndarray, height: int, width: int) -> np.ndarray:
        array = np.asarray(heatmap, dtype=np.float32)
        if array.shape != (height, width):
            array = cv2.resize(array, (width, height), interpolation=cv2.INTER_CUBIC)
        max_value = float(array.max())
        if max_value > 0.0:
            array = array / max_value
        return np.clip(array, 0.0, 1.0)

    def _build_mask(self, normalized: np.ndarray) -> np.ndarray:
        threshold = max(self._threshold_fraction, 1e-3)
        mask = (normalized >= threshold).astype(np.uint8) * 255
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=1)
        if self._shrink_mask_iterations > 0:
            mask = cv2.erode(mask, kernel, iterations=self._shrink_mask_iterations)
        return mask

    @staticmethod
    def _largest_contour(mask: np.ndarray):
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return None
        return max(contours, key=cv2.contourArea)

    def _apply_padding(
        self,
        x: int,
        y: int,
        box_w: int,
        box_h: int,
        image_w: int,
        image_h: int,
    ) -> tuple[int, int, int, int]:
        pad_x = int(box_w * self._padding_fraction)
        pad_y = int(box_h * self._padding_fraction)
        x1 = max(0, x - pad_x)
        y1 = max(0, y - pad_y)
        x2 = min(image_w, x + box_w + pad_x)
        y2 = min(image_h, y + box_h + pad_y)
        return x1, y1, x2 - x1, y2 - y1

    @staticmethod
    def _pixel_rect_to_yolo(
        rect: tuple[int, int, int, int],
        image_w: int,
        image_h: int,
    ) -> tuple[float, float, float, float]:
        x, y, box_w, box_h = rect
        x_center = (x + box_w * 0.5) / float(image_w)
        y_center = (y + box_h * 0.5) / float(image_h)
        width = box_w / float(image_w)
        height = box_h / float(image_h)
        return x_center, y_center, width, height

    def _center_fallback_box(
        self,
        class_index: int,
        status: BboxExtractionStatus,
    ) -> YoloBoundingBox:
        side = self._fallback_box_fraction
        clamped_center, clamped_size, was_clamped = self._clamp_normalized_box(0.5, 0.5, side, side)
        return YoloBoundingBox(
            class_index=class_index,
            x_center=clamped_center[0],
            y_center=clamped_center[1],
            width=clamped_size[0],
            height=clamped_size[1],
            status=BboxExtractionStatus.CLAMPED if was_clamped else status,
        )

    def _clamp_normalized_box(
        self,
        x_center: float,
        y_center: float,
        width: float,
        height: float,
    ) -> tuple[tuple[float, float], tuple[float, float], bool]:
        original_width = width
        original_height = height
        width = min(width, self._max_box_side_fraction)
        height = min(height, self._max_box_side_fraction)

        area = width * height
        if area > self._max_box_area_fraction and self._max_box_area_fraction > 0.0:
            scale = float(np.sqrt(self._max_box_area_fraction / area))
            width *= scale
            height *= scale

        half_width = width * 0.5
        half_height = height * 0.5
        x_center = float(np.clip(x_center, half_width, 1.0 - half_width))
        y_center = float(np.clip(y_center, half_height, 1.0 - half_height))

        was_clamped = (
            abs(width - original_width) > 1e-6 or abs(height - original_height) > 1e-6
        )

        return (x_center, y_center), (width, height), was_clamped


def pixel_rect_from_yolo(
    x_center: float,
    y_center: float,
    width: float,
    height: float,
    image_w: int,
    image_h: int,
) -> tuple[int, int, int, int]:
    """Convert normalized YOLO box to integer pixel rect (x1, y1, x2, y2)."""
    box_w = width * image_w
    box_h = height * image_h
    cx = x_center * image_w
    cy = y_center * image_h
    x1 = int(round(cx - box_w * 0.5))
    y1 = int(round(cy - box_h * 0.5))
    x2 = int(round(cx + box_w * 0.5))
    y2 = int(round(cy + box_h * 0.5))
    return (
        max(0, x1),
        max(0, y1),
        min(image_w - 1, x2),
        min(image_h - 1, y2),
    )
