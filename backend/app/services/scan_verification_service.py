"""Application service for upload-based image verification."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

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


class ScanVerificationService:
    """
    Coordinates image decoding, model preprocessing, inference, and Grad-CAM summary.
    """

    def __init__(self) -> None:
        self._inference_service = SkinInferenceService()
        self._inference_service.load()
        self._gradcam_generator = GradCamGenerator(self._inference_service)

    async def verify_scan(self, image_file: UploadFile) -> ScanVerifyResponse:
        image_bytes = await image_file.read()
        if not image_bytes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded image is empty.",
            )

        # Some clients (including certain Postman setups) may send generic
        # content types such as application/octet-stream for file parts.
        # Trust decodable image bytes over MIME header strictness.
        if (
            image_file.content_type is not None
            and not image_file.content_type.startswith("image/")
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
        predicted_label, confidence = self._resolve_top_prediction(predictions)

        heatmap = self._gradcam_generator.heatmap(
            preprocessing_result.original_image,
            class_index=0,
        )
        heatmap_summary = HeatmapSummary(
            shape=[int(d) for d in heatmap.shape],
            min_value=float(np.min(heatmap)),
            max_value=float(np.max(heatmap)),
            mean_value=float(np.mean(heatmap)),
        )

        return ScanVerifyResponse(
            status="ok",
            filename=image_file.filename or "uploaded-image",
            predicted_label=predicted_label,
            confidence=confidence,
            model_ready=self._inference_service.is_ready(),
            preprocessing="BGR decode -> RGB -> resize 224x224 -> float32 normalize [0,1]",
            heatmap_summary=heatmap_summary,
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
        normalized_rgb = resized_rgb.astype(np.float32) / 255.0
        model_batch = np.expand_dims(normalized_rgb, axis=0)
        return _PreprocessResult(original_image=resized_rgb, model_input_batch=model_batch)

    @staticmethod
    def _is_decodable_image(image_bytes: bytes) -> bool:
        np_buffer = np.frombuffer(image_bytes, dtype=np.uint8)
        image_bgr = cv2.imdecode(np_buffer, cv2.IMREAD_COLOR)
        return image_bgr is not None

    @staticmethod
    def _resolve_top_prediction(predictions: list[tuple[str, float]]) -> tuple[str, float]:
        if not predictions:
            return "unknown", 0.0

        first_prediction: Any = predictions[0]
        if (
            isinstance(first_prediction, tuple)
            and len(first_prediction) == 2
            and isinstance(first_prediction[0], str)
        ):
            return first_prediction[0], float(first_prediction[1])
        return "unknown", 0.0

