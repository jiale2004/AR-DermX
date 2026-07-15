"""Focused tests for model startup ownership and path-safe readiness."""

from __future__ import annotations

import asyncio
import importlib.util
import unittest
from unittest.mock import patch

from app.core.config import Settings
from app.services.model_lifecycle_service import ModelLifecycleService


class FakeScanVerificationService:
    """Small controllable stand-in for the shared scan service."""

    def __init__(
        self,
        *,
        classifier_loads: bool = True,
        yolo_loads: bool = True,
        classifier_raises: bool = False,
    ) -> None:
        self.classifier_ready = False
        self.yolo_ready = False
        self.classifier_weights_path = "/Users/private/models/run004.weights.h5"
        self.yolo_weights_path = r"C:\Users\private\models\live-best.pt"
        self.classifier_loads = classifier_loads
        self.yolo_loads = yolo_loads
        self.classifier_raises = classifier_raises
        self.classifier_load_calls = 0
        self.yolo_load_calls = 0

    def preload_classifier(self) -> bool:
        self.classifier_load_calls += 1
        if self.classifier_raises:
            raise RuntimeError("simulated classifier load failure")
        self.classifier_ready = self.classifier_loads
        return self.classifier_ready

    def preload_yolo(self) -> bool:
        self.yolo_load_calls += 1
        self.yolo_ready = self.yolo_loads
        return self.yolo_ready


def make_settings(**overrides: bool) -> Settings:
    values = {
        "preload_scan_model_at_startup": True,
        "yolo_detection_enabled": True,
        "preload_yolo_at_startup": True,
    }
    values.update(overrides)
    return Settings(_env_file=None, **values)


class ModelLifecycleServiceTests(unittest.TestCase):
    def test_preload_success_is_shared_and_runs_only_once(self) -> None:
        scan_service = FakeScanVerificationService()
        lifecycle = ModelLifecycleService(
            scan_service=scan_service,  # type: ignore[arg-type]
            settings=make_settings(),
        )

        lifecycle.startup()
        lifecycle.startup()

        self.assertIs(lifecycle.scan_service, scan_service)
        self.assertEqual(scan_service.classifier_load_calls, 1)
        self.assertEqual(scan_service.yolo_load_calls, 1)
        self.assertEqual(lifecycle.readiness().status, "ready")

    def test_preload_disabled_does_not_load_models(self) -> None:
        scan_service = FakeScanVerificationService()
        lifecycle = ModelLifecycleService(
            scan_service=scan_service,  # type: ignore[arg-type]
            settings=make_settings(
                preload_scan_model_at_startup=False,
                preload_yolo_at_startup=False,
            ),
        )

        lifecycle.startup()

        self.assertEqual(scan_service.classifier_load_calls, 0)
        self.assertEqual(scan_service.yolo_load_calls, 0)
        self.assertFalse(lifecycle.readiness().classifier_ready)

    def test_yolo_disabled_does_not_reduce_basic_readiness(self) -> None:
        scan_service = FakeScanVerificationService()
        lifecycle = ModelLifecycleService(
            scan_service=scan_service,  # type: ignore[arg-type]
            settings=make_settings(yolo_detection_enabled=False),
        )

        lifecycle.startup()
        snapshot = lifecycle.readiness()

        self.assertEqual(snapshot.status, "ready")
        self.assertFalse(snapshot.yolo_enabled)
        self.assertFalse(snapshot.yolo_ready)
        self.assertEqual(scan_service.yolo_load_calls, 0)

    def test_enabled_yolo_failure_is_degraded_but_classifier_ready(self) -> None:
        scan_service = FakeScanVerificationService(yolo_loads=False)
        lifecycle = ModelLifecycleService(
            scan_service=scan_service,  # type: ignore[arg-type]
            settings=make_settings(),
        )

        lifecycle.startup()
        snapshot = lifecycle.readiness()

        self.assertEqual(snapshot.status, "degraded")
        self.assertTrue(snapshot.classifier_ready)
        self.assertFalse(snapshot.yolo_ready)

    def test_readiness_uses_only_artifact_basenames(self) -> None:
        scan_service = FakeScanVerificationService(classifier_loads=False)
        lifecycle = ModelLifecycleService(
            scan_service=scan_service,  # type: ignore[arg-type]
            settings=make_settings(),
        )

        lifecycle.startup()
        payload = lifecycle.readiness().model_dump()

        self.assertEqual(payload["classifier_model"], "run004.weights.h5")
        self.assertEqual(payload["yolo_model"], "live-best.pt")
        self.assertNotIn("/Users/private", str(payload))
        self.assertNotIn(r"C:\Users\private", str(payload))

    def test_failed_model_startup_keeps_liveness_available(self) -> None:
        if importlib.util.find_spec("jwt") is None:
            self.skipTest("full backend test dependencies unavailable: jwt")
        try:
            from starlette.responses import Response

            from app.api.v1.health import health, health_ready
            from main import create_app
        except ModuleNotFoundError as exc:
            self.skipTest(f"full backend test dependencies unavailable: {exc.name}")

        scan_service = FakeScanVerificationService(
            classifier_raises=True,
            yolo_loads=False,
        )
        lifecycle = ModelLifecycleService(
            scan_service=scan_service,  # type: ignore[arg-type]
            settings=make_settings(),
        )

        async def exercise_lifespan() -> tuple[dict[str, str], Response]:
            application = create_app(model_lifecycle=lifecycle)
            with patch("main.run_startup_db_init"):
                async with application.router.lifespan_context(application):
                    readiness_response = Response()
                    health_ready(readiness_response, lifecycle)
                    return health(), readiness_response

        live_payload, ready_response = asyncio.run(exercise_lifespan())

        self.assertEqual(live_payload["status"], "ok")
        self.assertEqual(ready_response.status_code, 503)
        self.assertFalse(lifecycle.readiness().classifier_ready)


if __name__ == "__main__":
    unittest.main()
