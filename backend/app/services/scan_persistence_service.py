"""Persist verified scan uploads for authenticated users."""

from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import ScanRecord
from app.ml.classifier_constants import disease_code_for_label


class ScanPersistenceService:
    """Stores scan images on disk and links inference results to `scan_records`."""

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
        )
        db.add(record)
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
