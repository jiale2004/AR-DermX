"""
Grad-CAM saliency maps for the EfficientNet-B0 classifier.

Uses the EfficientNet-B0 spatial output (``top_activation``, 7×7×1280) and
class logits (pre-softmax) so gradients remain non-zero through the frozen
backbone.
"""

from __future__ import annotations

import base64
import logging
from typing import Any, Optional

import cv2
import numpy as np
from keras import ops
from keras.layers import Lambda

from app.ml.classifier_constants import FEATURE_LAYER_NAME, IMG_SHAPE
from app.ml.inference_service import SkinInferenceService

logger = logging.getLogger(__name__)

_HEAD_LAYER_NAMES: tuple[str, ...] = (
    "global_average_pooling2d",
    "batch_normalization",
    "dropout",
    FEATURE_LAYER_NAME,
    "dropout_1",
)


class GradCamGenerator:
    """Builds class activation maps for inspection and audit trails."""

    def __init__(self, service: SkinInferenceService) -> None:
        self._service = service
        self._grad_model: Any = None

    def heatmap(self, preprocessed_batch: Any, class_index: int) -> np.ndarray:
        """
        Return a normalised 2D saliency map (H, W) aligned to model input size.

        When the model is unavailable or Grad-CAM fails, returns zeros so the
        API contract stays stable.
        """
        height, width = IMG_SHAPE[0], IMG_SHAPE[1]
        if not self._ensure_grad_model():
            return np.zeros((height, width), dtype=np.float32)

        try:
            import tensorflow as tf  # noqa: PLC0415
        except Exception:
            return np.zeros((height, width), dtype=np.float32)

        try:
            with tf.GradientTape() as tape:
                conv_outputs, logits = self._grad_model(
                    preprocessed_batch,
                    training=False,
                )
                if class_index < 0 or class_index >= logits.shape[-1]:
                    class_index = int(tf.argmax(logits[0]))
                loss = logits[:, class_index]

            grads = tape.gradient(loss, conv_outputs)
            if grads is None:
                logger.warning("Grad-CAM gradients are Empty; returning empty heatmap.")
                return np.zeros((height, width), dtype=np.float32)

            pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
            conv_slice = conv_outputs[0]
            heatmap = tf.reduce_sum(tf.multiply(conv_slice, pooled_grads), axis=-1)
            heatmap = tf.maximum(heatmap, 0)
            heatmap_np = heatmap.numpy().astype(np.float32)

            max_value = float(heatmap_np.max())
            if max_value > 0:
                heatmap_np /= max_value

            if heatmap_np.shape != (height, width):
                heatmap_np = cv2.resize(
                    heatmap_np,
                    (width, height),
                    interpolation=cv2.INTER_CUBIC,
                )
            return np.clip(heatmap_np, 0.0, 1.0).astype(np.float32)
        except Exception:
            logger.exception("Grad-CAM generation failed; returning empty heatmap.")
            return np.zeros((height, width), dtype=np.float32)

    @staticmethod
    def overlay_jpeg_base64(
        original_rgb: np.ndarray,
        heatmap: np.ndarray,
    ) -> Optional[str]:
        """Blend heatmap (JET) over the scan and return a JPEG base64 payload."""
        if heatmap.size == 0 or float(np.max(heatmap)) <= 0:
            return None

        original = np.asarray(original_rgb, dtype=np.uint8)
        if original.ndim != 3 or original.shape[2] != 3:
            return None

        height, width = original.shape[:2]
        if heatmap.shape != (height, width):
            heatmap = cv2.resize(
                heatmap,
                (width, height),
                interpolation=cv2.INTER_CUBIC,
            )

        heatmap_uint8 = np.uint8(255 * np.clip(heatmap, 0.0, 1.0))
        colored_bgr = cv2.applyColorMap(heatmap_uint8, cv2.COLORMAP_JET)
        colored_rgb = cv2.cvtColor(colored_bgr, cv2.COLOR_BGR2RGB)
        blended = cv2.addWeighted(original, 0.55, colored_rgb, 0.45, 0)
        encoded_ok, buffer = cv2.imencode(
            ".jpg",
            cv2.cvtColor(blended, cv2.COLOR_RGB2BGR),
            [int(cv2.IMWRITE_JPEG_QUALITY), 85],
        )
        if not encoded_ok:
            return None
        return base64.b64encode(buffer.tobytes()).decode("ascii")

    def _ensure_grad_model(self) -> bool:
        if self._grad_model is not None:
            return True

        model = self._service.keras_model
        if model is None:
            return False

        try:
            import tensorflow as tf  # noqa: PLC0415

            self._grad_model = self._build_grad_model(model)
            return True
        except Exception:
            logger.exception("Failed to build Grad-CAM model.")
            self._grad_model = None
            return False
#TESTING GRAD CAM
    @staticmethod
    def _build_grad_model(model: Any) -> Any:
        """
        Wire one shared EfficientNet forward pass to spatial features and logits.

        Nested ``top_activation.output`` tensors are not connected to the outer
        model input in Keras 3; using ``efficientnetb0(inputs)`` avoids that.
        Gradients are taken from pre-softmax logits, not softmax probabilities.
        """
        import tensorflow as tf  # noqa: PLC0415

        backbone = model.get_layer("efficientnetb0")
        classifier = model.get_layer("dense")
        kernel = classifier.kernel
        bias = classifier.bias

        inputs = model.input
        spatial_features = backbone(inputs)
        head = spatial_features
        for layer_name in _HEAD_LAYER_NAMES:
            head = model.get_layer(layer_name)(head)

        logits = Lambda(
            lambda features: ops.matmul(features, kernel) + bias,
            name="gradcam_logits",
        )(head)

        return tf.keras.Model(
            inputs=inputs,
            outputs=[spatial_features, logits],
            name="gradcam_model",
        )
