"""Application service for upload-based image verification."""

from __future__ import annotations

import asyncio
import threading
from dataclasses import dataclass
from typing import Any, NamedTuple

import cv2
import numpy as np
from fastapi import HTTPException, UploadFile, status

from app.ml.anatomical_priors import (
    BodyPart,
    apply_anatomical_prior,
    labelled_predictions,
)
from app.ml.gradcam import GradCamGenerator
from app.ml.inference_service import SkinInferenceService
from app.ml.yolo_detection_service import YoloDetectionService
from app.schemas.scan import DetectionItem, HeatmapSummary, PredictionItem, ScanVerifyResponse

_TARGET_IMAGE_SIZE = (224, 224)

# Top adjusted confidence below this fraction triggers the low-confidence flag.
_LOW_CONFIDENCE_THRESHOLD = 0.45

# Number of classes surfaced in the response ``top_predictions`` list.
_TOP_K = 3
_LIVE_TOP_K = 1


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
        self._yolo_detection_service = YoloDetectionService()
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

    def ensure_yolo_loaded(self) -> None:
        """Load YOLO weights when live detection is enabled."""
        with self._model_lock:
            self._yolo_detection_service.load()

    def verify_upload(
        self,
        image_bytes: bytes,
        filename: str,
        content_type: str | None,
        body_part: str | None = None,
        *,
        live_poll: bool = False,
    ) -> ScanVerifyResponse:
        """Run decode, inference, and optional Grad-CAM on uploaded bytes (blocking)."""
        self.ensure_model_loaded()
        selected_body_part = BodyPart.from_value(body_part)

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
        raw_predictions = self._inference_service.predict(
            preprocessing_result.model_input_batch
        )
        raw_top = self._resolve_top_prediction(raw_predictions)

        raw_probs = np.array([prob for _, prob in raw_predictions], dtype=np.float64)
        adjusted_probs = apply_anatomical_prior(raw_probs, selected_body_part)
        adjusted_predictions = labelled_predictions(adjusted_probs)
        adjusted_top = self._resolve_top_prediction(adjusted_predictions)

        prior_applied = selected_body_part is not BodyPart.UNSPECIFIED
        top_k = _LIVE_TOP_K if live_poll else _TOP_K
        top_predictions = self._build_top_predictions(adjusted_predictions, top_k=top_k)
        low_confidence = adjusted_top.confidence < _LOW_CONFIDENCE_THRESHOLD

        if live_poll:
            heatmap_summary = HeatmapSummary(
                shape=[224, 224],
                min_value=0.0,
                max_value=0.0,
                mean_value=0.0,
            )
            gradcam_image_base64 = None
            detections = self._run_live_detections(preprocessing_result.original_image)
        else:
            detections = []
            heatmap = self._gradcam_generator.heatmap(
                preprocessing_result.model_input_batch,
                class_index=adjusted_top.class_index,
            )
            heatmap_summary = HeatmapSummary(
                shape=[int(d) for d in heatmap.shape],
                min_value=float(np.min(heatmap)),
                max_value=float(np.max(heatmap)),
                mean_value=float(np.mean(heatmap)),
            )
            gradcam_image_base64 = GradCamGenerator.overlay_jpeg_base64(
                preprocessing_result.original_image,
                heatmap,
            )

        return ScanVerifyResponse(
            status="ok",
            filename=filename,
            predicted_label=adjusted_top.label,
            confidence=round(adjusted_top.confidence * 100.0, 3),
            raw_confidence=round(raw_top.confidence * 100.0, 3),
            model_ready=self._inference_service.is_ready(),
            preprocessing=(
                "BGR decode -> RGB -> resize 224x224 -> float32 [0,255] -> "
                "keras EfficientNet preprocess_input"
            ),
            body_part=selected_body_part.value,
            anatomical_prior_applied=prior_applied,
            raw_predicted_label=raw_top.label,
            low_confidence=low_confidence,
            top_predictions=top_predictions,
            detections=detections,
            heatmap_summary=heatmap_summary,
            gradcam_image_base64=gradcam_image_base64,
        )

    async def verify_scan(
        self,
        image_file: UploadFile,
        body_part: str | None = None,
    ) -> ScanVerifyResponse:
        image_bytes = await image_file.read()
        return await asyncio.to_thread(
            self.verify_upload,
            image_bytes,
            image_file.filename or "uploaded-image",
            image_file.content_type,
            body_part,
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
    def _build_top_predictions(
        predictions: list[tuple[str, float]],
        top_k: int = _TOP_K,
    ) -> list[PredictionItem]:
        ranked = sorted(predictions, key=lambda item: float(item[1]), reverse=True)
        limit = max(1, top_k)
        return [
            PredictionItem(label=label, confidence=round(prob * 100.0, 3))
            for label, prob in ranked[:limit]
        ]

    def _run_live_detections(self, image_rgb: np.ndarray) -> list[DetectionItem]:
        self.ensure_yolo_loaded()
        raw_detections = self._yolo_detection_service.detect(image_rgb)
        return [
            DetectionItem(
                label=item.label,
                confidence=round(item.confidence * 100.0, 3),
                x_center=item.x_center,
                y_center=item.y_center,
                width=item.width,
                height=item.height,
            )
            for item in raw_detections
        ]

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

