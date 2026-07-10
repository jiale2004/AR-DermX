"""Serve persisted scan images and Grad-CAM overlays for authenticated users."""

from __future__ import annotations

from enum import Enum
from pathlib import Path

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.config import get_settings
from app.db.models import ScanRecord
from app.services.scan_persistence_service import ScanPersistenceService


class ScanMediaKind(str, Enum):
    ORIGINAL = "original"
    GRADCAM = "gradcam"


class ScanMediaService:
    """Resolves scan media on disk after verifying record ownership."""

    def get_owned_scan(
        self,
        db: Session,
        *,
        user_id: str,
        scan_id: int,
    ) -> ScanRecord:
        scan = db.scalar(
            select(ScanRecord)
            .options(joinedload(ScanRecord.visualization), joinedload(ScanRecord.disease))
            .where(
                ScanRecord.id == scan_id,
                ScanRecord.user_id == user_id,
            )
        )
        if scan is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Scan record not found.",
            )
        return scan

    def has_original_image(self, scan: ScanRecord) -> bool:
        if scan.original_image_path == ScanPersistenceService.LIVE_SESSION_IMAGE_MARKER:
            return False
        return self._resolve_existing_path(Path(scan.original_image_path)) is not None

    def has_gradcam_image(self, scan: ScanRecord) -> bool:
        visualization = scan.visualization
        if visualization is None or not visualization.heatmap_path:
            return False
        return self._resolve_existing_path(Path(visualization.heatmap_path)) is not None

    def resolve_media_path(self, scan: ScanRecord, kind: ScanMediaKind) -> Path:
        if kind is ScanMediaKind.ORIGINAL:
            if scan.original_image_path == ScanPersistenceService.LIVE_SESSION_IMAGE_MARKER:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="No original image was stored for this scan.",
                )
            path = self._resolve_existing_path(Path(scan.original_image_path))
            if path is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Original scan image is unavailable.",
                )
            return path

        visualization = scan.visualization
        if visualization is None or not visualization.heatmap_path:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Grad-CAM overlay is unavailable for this scan.",
            )
        path = self._resolve_existing_path(Path(visualization.heatmap_path))
        if path is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Grad-CAM overlay file is missing.",
            )
        return path

    def media_content_type(self, path: Path) -> str:
        extension = path.suffix.lower()
        if extension in {".jpg", ".jpeg"}:
            return "image/jpeg"
        if extension == ".png":
            return "image/png"
        if extension == ".webp":
            return "image/webp"
        return "application/octet-stream"

    def _resolve_existing_path(self, candidate: Path) -> Path | None:
        settings = get_settings()
        root = Path(settings.scans_upload_dir).resolve()
        try:
            resolved = candidate.resolve(strict=False)
        except OSError:
            return None
        if not resolved.is_file():
            return None
        try:
            resolved.relative_to(root)
        except ValueError:
            return None
        return resolved
