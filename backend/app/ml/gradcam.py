"""
Grad-CAM and related attention visualizations. Implement with tf.keras
gradients when the deployed model and layer names are fixed.
"""

from __future__ import annotations

import numpy as np
from app.ml.inference_service import SkinInferenceService


class GradCamGenerator:
    """Builds class activation maps for inspection and audit trails."""

    def __init__(self, service: SkinInferenceService) -> None:
        self._service = service

    def heatmap(
        self, image: np.ndarray, class_index: int
    ) -> np.ndarray:
        """
        Return a 2D saliency map (H, W) aligned to the model input.

        Until the EfficientNet-B0 Grad-CAM layer is wired, keep the endpoint
        stable by returning an all-zero placeholder instead of raising at
        runtime when model loading is enabled.
        """
        _ = class_index
        return np.zeros((image.shape[0], image.shape[1]), dtype=np.float32)
