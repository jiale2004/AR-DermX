"""Persist verified scan uploads for authenticated users."""

from __future__ import annotations

import base64
import binascii
import uuid
from pathlib import Path

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import ScanRecord, VisualizationRecord
from app.ml.classifier_constants import disease_code_for_label


class ScanPersistenceService:
    """Stores scan images on disk and links inference results to `scan_records`."""

    # Marker for live AR sessions where no frame image is persisted by design.
    LIVE_SESSION_IMAGE_MARKER = "(live-ar-session)"

    @staticmethod
    def to_api_percent(confidence_score: float) -> float:
        """Convert DB fraction (0–1) to API percentage (0–100)."""
        return round(max(0.0, min(100.0, float(confidence_score) * 100.0)), 3)

    def persist_live_session_result(
        self,
        db: Session,
        *,
        user_id: str,
        predicted_label: str,
        confidence_percent: float,
        scan_mode: str = "live_ar",
    ) -> ScanRecord:
        """
        Persist the best result of a Live AR Scan session.

        Live mode does not save frame images (the feature streams frames instead of
        capturing photos), so ``original_image_path`` uses a marker value.
        """
        disease_code = disease_code_for_label(predicted_label)
        if disease_code is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Predicted label is not a recognised classifier class.",
            )

        confidence_score = max(0.0, min(1.0, confidence_percent / 100.0))
        record = ScanRecord(
            user_id=user_id,
            disease_code=disease_code,
            original_image_path=self.LIVE_SESSION_IMAGE_MARKER,
            confidence_score=confidence_score,
            body_part=None,
            scan_mode=scan_mode,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    def persist_verified_scan(
        self,
        db: Session,
        *,
        user_id: str,
        image_bytes: bytes,
        filename: str,
        predicted_label: str,
        confidence_percent: float,
        body_part: str | None = None,
        scan_mode: str = "static_capture",
        gradcam_image_base64: str | None = None,
    ) -> ScanRecord:
        disease_code = disease_code_for_label(predicted_label)
        if disease_code is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Predicted label is not mapped to a disease record.",
            )

        image_path = self._store_image(user_id=user_id, filename=filename, image_bytes=image_bytes)
        confidence_score = max(0.0, min(1.0, confidence_percent / 100.0))

        record = ScanRecord(
            user_id=user_id,
            disease_code=disease_code,
            original_image_path=image_path,
            confidence_score=confidence_score,
            body_part=body_part,
            scan_mode=scan_mode,
        )
        db.add(record)
        db.flush()

        gradcam_bytes = self._decode_gradcam_bytes(gradcam_image_base64)
        if gradcam_bytes:
            heatmap_path = self._store_gradcam(
                user_id=user_id,
                scan_id=record.id,
                image_bytes=gradcam_bytes,
            )
            db.add(
                VisualizationRecord(
                    scan_id=record.id,
                    heatmap_path=heatmap_path,
                )
            )

        db.commit()
        db.refresh(record)
        return record

    def _store_image(self, *, user_id: str, filename: str, image_bytes: bytes) -> str:
        settings = get_settings()
        extension = Path(filename).suffix.lower()
        if extension not in {".jpg", ".jpeg", ".png", ".webp"}:
            extension = ".jpg"

        user_dir = Path(settings.scans_upload_dir) / user_id
        user_dir.mkdir(parents=True, exist_ok=True)

        stored_name = f"{uuid.uuid4().hex}{extension}"
        stored_path = user_dir / stored_name
        stored_path.write_bytes(image_bytes)
        return str(stored_path)

    def _store_gradcam(self, *, user_id: str, scan_id: int, image_bytes: bytes) -> str:
        settings = get_settings()
        user_dir = Path(settings.scans_upload_dir) / user_id
        user_dir.mkdir(parents=True, exist_ok=True)

        stored_name = f"{scan_id}_gradcam.jpg"
        stored_path = user_dir / stored_name
        stored_path.write_bytes(image_bytes)
        return str(stored_path)

    @staticmethod
    def _decode_gradcam_bytes(gradcam_image_base64: str | None) -> bytes | None:
        if not gradcam_image_base64:
            return None
        try:
            return base64.b64decode(gradcam_image_base64, validate=True)
        except (binascii.Error, ValueError):
            return None
