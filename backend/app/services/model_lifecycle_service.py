"""Application-owned lifecycle and readiness for shared ML services."""

from __future__ import annotations

import logging
import threading
from pathlib import Path
from typing import TYPE_CHECKING

from app.core.config import Settings, get_settings
from app.schemas.health import ModelReadinessResponse

if TYPE_CHECKING:
    from app.services.scan_verification_service import ScanVerificationService

logger = logging.getLogger(__name__)


class ModelLifecycleService:
    """Own one shared scan service and orchestrate its startup preload."""

    def __init__(
        self,
        scan_service: ScanVerificationService | None = None,
        settings: Settings | None = None,
    ) -> None:
        self._settings = settings or get_settings()
        if scan_service is None:
            from app.services.scan_verification_service import (  # noqa: PLC0415
                ScanVerificationService,
            )

            scan_service = ScanVerificationService()
        self._scan_service = scan_service
        self._startup_lock = threading.Lock()
        self._startup_complete = False

    @property
    def scan_service(self) -> ScanVerificationService:
        """Return the application-wide scan service used by API routes."""
        return self._scan_service

    def startup(self) -> None:
        """Preload configured models once without making API startup fatal."""
        with self._startup_lock:
            if self._startup_complete:
                return

            try:
                if self._settings.preload_scan_model_at_startup:
                    self._preload_classifier()
                if (
                    self._settings.yolo_detection_enabled
                    and self._settings.preload_yolo_at_startup
                ):
                    self._preload_yolo()
            finally:
                self._startup_complete = True

    def readiness(self) -> ModelReadinessResponse:
        """Build an immutable snapshot containing no filesystem directories."""
        classifier_ready = self._scan_service.classifier_ready
        yolo_enabled = self._settings.yolo_detection_enabled
        yolo_ready = self._scan_service.yolo_ready
        optional_yolo_ready = not yolo_enabled or yolo_ready
        return ModelReadinessResponse(
            status=(
                "ready"
                if classifier_ready and optional_yolo_ready
                else "degraded"
            ),
            classifier_ready=classifier_ready,
            classifier_model=self._safe_artifact_name(
                self._scan_service.classifier_weights_path
            ),
            yolo_enabled=yolo_enabled,
            yolo_ready=yolo_ready,
            yolo_model=self._safe_artifact_name(
                self._scan_service.yolo_weights_path
            ),
        )

    def _preload_classifier(self) -> None:
        try:
            ready = self._scan_service.preload_classifier()
        except Exception:
            logger.exception(
                "Classifier startup preload failed; inference may retry on request."
            )
            return
        if not ready:
            logger.warning(
                "Classifier startup preload did not become ready; "
                "verify the configured artifact and ML runtime."
            )

    def _preload_yolo(self) -> None:
        try:
            ready = self._scan_service.preload_yolo()
        except Exception:
            logger.exception(
                "YOLO startup preload failed; live detection may retry on request."
            )
            return
        if not ready:
            logger.warning(
                "YOLO startup preload did not become ready; "
                "verify the configured artifact and Ultralytics runtime."
            )

    @staticmethod
    def _safe_artifact_name(path: str) -> str:
        """Return only a client-safe basename, never a directory."""
        return Path(path.replace("\\", "/")).name or "unconfigured"
