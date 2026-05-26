"""Application service for upload-based image verification."""

from __future__ import annotations

import asyncio
import threading
from dataclasses import dataclass
from typing import Any, NamedTuple

import cv2
import numpy as np
from fastapi import HTTPException, UploadFile, status

from app.ml.gradcam import GradCamGenerator
from app.ml.inference_service import SkinInferenceService
from app.schemas.scan import HeatmapSummary, ScanVerifyResponse

_TARGET_IMAGE_SIZE = (224, 224)


@dataclass(frozen=True)
class _PreprocessResult:
    original_image: np.ndarray
    model_input_batch: np.ndarray


class _TopPrediction(NamedTuple):
    label: str
    confidence: float
    class_index: int


class ScanVerificationService:
    """
    Coordinates image decoding, model preprocessing, inference, and Grad-CAM summary.
    """

    def __init__(self) -> None:
        self._inference_service = SkinInferenceService()
        self._gradcam_generator = GradCamGenerator(self._inference_service)
        self._model_lock = threading.Lock()

    def ensure_model_loaded(self) -> None:
        """
        Load classifier weights when missing.

        Inference is attempted on each verify call so a server started before
        weights were deployed (or after a failed first load) can recover without
        a manual restart once ``best_weights_b0.weights.h5`` is valid.
        """
        with self._model_lock:
            if not self._inference_service.is_ready():
                self._inference_service.load()

    def verify_upload(
        self,
        image_bytes: bytes,
        filename: str,
        content_type: str | None,
    ) -> ScanVerifyResponse:
        """Run decode, inference, and Grad-CAM on uploaded bytes (blocking)."""
        self.ensure_model_loaded()

        if not image_bytes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded image is empty.",
            )

        if (
            content_type is not None
            and not content_type.startswith("image/")
            and not self._is_decodable_image(image_bytes)
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Upload must be an image file.",
            )

        preprocessing_result = self._preprocess_image_bytes(image_bytes)
        predictions = self._inference_service.predict(
            preprocessing_result.model_input_batch
        )
        top_prediction = self._resolve_top_prediction(predictions)

        heatmap = self._gradcam_generator.heatmap(
            preprocessing_result.original_image,
            class_index=top_prediction.class_index,
        )
        heatmap_summary = HeatmapSummary(
            shape=[int(d) for d in heatmap.shape],
            min_value=float(np.min(heatmap)),
            max_value=float(np.max(heatmap)),
            mean_value=float(np.mean(heatmap)),
        )

        return ScanVerifyResponse(
            status="ok",
            filename=filename,
            predicted_label=top_prediction.label,
            confidence=round(top_prediction.confidence * 100.0, 3),
            model_ready=self._inference_service.is_ready(),
            preprocessing=(
                "BGR decode -> RGB -> resize 224x224 -> float32 [0,255] -> "
                "keras EfficientNet preprocess_input"
            ),
            heatmap_summary=heatmap_summary,
        )

    async def verify_scan(self, image_file: UploadFile) -> ScanVerifyResponse:
        image_bytes = await image_file.read()
        return await asyncio.to_thread(
            self.verify_upload,
            image_bytes,
            image_file.filename or "uploaded-image",
            image_file.content_type,
        )

    def _preprocess_image_bytes(self, image_bytes: bytes) -> _PreprocessResult:
        np_buffer = np.frombuffer(image_bytes, dtype=np.uint8)
        image_bgr = cv2.imdecode(np_buffer, cv2.IMREAD_COLOR)
        if image_bgr is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unable to decode uploaded image.",
            )

        image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
        resized_rgb = cv2.resize(image_rgb, _TARGET_IMAGE_SIZE, interpolation=cv2.INTER_AREA)
        model_batch = np.expand_dims(resized_rgb.astype(np.float32), axis=0)
        from tensorflow.keras.applications.efficientnet import (  # noqa: PLC0415
            preprocess_input,
        )

        model_batch = preprocess_input(model_batch)
        return _PreprocessResult(original_image=resized_rgb, model_input_batch=model_batch)

    @staticmethod
    def _is_decodable_image(image_bytes: bytes) -> bool:
        np_buffer = np.frombuffer(image_bytes, dtype=np.uint8)
        image_bgr = cv2.imdecode(np_buffer, cv2.IMREAD_COLOR)
        return image_bgr is not None

    @staticmethod
    def _resolve_top_prediction(predictions: list[tuple[str, float]]) -> _TopPrediction:
        if not predictions:
            return _TopPrediction(label="unknown", confidence=0.0, class_index=0)

        best_index = 0
        best_prediction: Any = predictions[0]
        if all(isinstance(item, tuple) and len(item) == 2 for item in predictions):
            best_index, best_prediction = max(
                enumerate(predictions),
                key=lambda item: float(item[1][1]),
            )

        if isinstance(best_prediction, tuple) and isinstance(best_prediction[0], str):
            return _TopPrediction(
                label=best_prediction[0],
                confidence=float(best_prediction[1]),
                class_index=best_index,
            )
        return _TopPrediction(label="unknown", confidence=0.0, class_index=0)

