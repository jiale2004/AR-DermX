"""Client-side and server-side image quality validation for FR-04."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np
from fastapi import HTTPException, status


@dataclass(frozen=True)
class ImageQualityAssessment:
    """Brightness and focus metrics for a decoded RGB image."""

    mean_brightness: float
    focus_score: float
    lighting_acceptable: bool
    focus_acceptable: bool

    @property
    def is_acceptable(self) -> bool:
        return self.lighting_acceptable and self.focus_acceptable


class ImageQualityService:
    """
    Validates lighting and focus before inference submission.

    Used for gallery/web uploads where Unity AR guidance is unavailable.
    """

    def __init__(
        self,
        *,
        minimum_brightness: float = 25.0,
        maximum_brightness: float = 245.0,
        minimum_focus_score: float = 25.0,
    ) -> None:
        self._minimum_brightness = minimum_brightness
        self._maximum_brightness = maximum_brightness
        self._minimum_focus_score = minimum_focus_score

    def assess_rgb(self, image_rgb: np.ndarray) -> ImageQualityAssessment:
        if image_rgb is None or image_rgb.size == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded image could not be decoded for quality checks.",
            )

        gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY)
        mean_brightness = float(np.mean(gray))
        focus_score = float(cv2.Laplacian(gray, cv2.CV_64F).var())

        lighting_acceptable = (
            self._minimum_brightness <= mean_brightness <= self._maximum_brightness
        )
        focus_acceptable = focus_score >= self._minimum_focus_score

        return ImageQualityAssessment(
            mean_brightness=mean_brightness,
            focus_score=focus_score,
            lighting_acceptable=lighting_acceptable,
            focus_acceptable=focus_acceptable,
        )

    def ensure_acceptable(self, image_rgb: np.ndarray) -> ImageQualityAssessment:
        assessment = self.assess_rgb(image_rgb)
        if assessment.is_acceptable:
            return assessment

        reasons: list[str] = []
        if not assessment.lighting_acceptable:
            reasons.append(
                f"lighting is poor (brightness {assessment.mean_brightness:.0f}/255)"
            )
        if not assessment.focus_acceptable:
            reasons.append(
                f"image appears blurry (focus score {assessment.focus_score:.0f})"
            )
        detail = (
            "Image quality check failed: "
            + "; ".join(reasons)
            + ". Retake with better lighting and a steady camera."
        )
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail,
        )
