"""HTTP contract tests for multipart, raw, and live-session scan routes."""

from __future__ import annotations

import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.api.v1.auth import get_optional_current_user
from tests.contract_test_support import (
    ContractTestDatabase,
    FakeScanVerificationService,
    create_scan_test_app,
)


class ScanContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.database = ContractTestDatabase()
        self.scan_service = FakeScanVerificationService()
        self.app = create_scan_test_app(self.database, self.scan_service)
        self.client = TestClient(self.app)

    def tearDown(self) -> None:
        self.client.close()
        self.database.close()

    def test_multipart_verify_forwards_body_part_and_serializes_aliases(self) -> None:
        response = self.client.post(
            "/api/v1/scans/verify",
            files={"image": ("skin.jpg", b"jpeg-bytes", "image/jpeg")},
            data={"body_part": "face"},
        )

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["filename"], "skin.jpg")
        self.assertEqual(body["confidence (%)"], 91.235)
        self.assertEqual(body["raw confidence (%)"], 91.235)
        self.assertEqual(body["top_predictions"][0]["confidence (%)"], 91.235)
        self.assertEqual(body["body_part"], "face")
        self.assertEqual(self.scan_service.calls[0].image_bytes, b"jpeg-bytes")
        self.assertFalse(self.scan_service.calls[0].live_poll)

    def test_live_poll_header_skips_persistence_and_reaches_service(self) -> None:
        current_user = SimpleNamespace(id="contract-user")
        self.app.dependency_overrides[get_optional_current_user] = lambda: current_user

        with patch(
            "app.api.v1.scan._persistence_service.persist_verified_scan"
        ) as persist:
            response = self.client.post(
                "/api/v1/scans/verify",
                headers={"X-Live-Scan-Poll": "true"},
                files={"image": ("frame.jpg", b"frame", "image/jpeg")},
            )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(self.scan_service.calls[0].live_poll)
        persist.assert_not_called()

    def test_authenticated_non_live_verify_persists_result(self) -> None:
        current_user = SimpleNamespace(id="contract-user")
        self.app.dependency_overrides[get_optional_current_user] = lambda: current_user

        with patch(
            "app.api.v1.scan._persistence_service.persist_verified_scan"
        ) as persist:
            response = self.client.post(
                "/api/v1/scans/verify",
                files={"image": ("skin.jpg", b"jpeg", "image/jpeg")},
            )

        self.assertEqual(response.status_code, 200)
        persist.assert_called_once()
        self.assertEqual(persist.call_args.kwargs["user_id"], "contract-user")
        self.assertEqual(persist.call_args.kwargs["confidence_percent"], 91.23456)

    def test_raw_verify_rejects_empty_payload(self) -> None:
        response = self.client.post(
            "/api/v1/scans/verify-raw",
            content=b"",
            headers={"Content-Type": "image/jpeg"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["detail"], "Empty image payload.")
        self.assertEqual(self.scan_service.calls, [])

    def test_raw_verify_uses_filename_header_and_live_flag(self) -> None:
        response = self.client.post(
            "/api/v1/scans/verify-raw",
            content=b"raw-jpeg",
            headers={
                "Content-Type": "image/jpeg",
                "X-Upload-Filename": "camera-frame.jpg",
                "X-Live-Scan-Poll": "1",
            },
        )

        self.assertEqual(response.status_code, 200)
        call = self.scan_service.calls[0]
        self.assertEqual(call.filename, "camera-frame.jpg")
        self.assertEqual(call.content_type, "image/jpeg")
        self.assertTrue(call.live_poll)

    def test_multipart_verify_rejects_file_above_configured_limit(self) -> None:
        response = self.client.post(
            "/api/v1/scans/verify",
            files={"image": ("large.jpg", b"x" * 1025, "image/jpeg")},
        )

        self.assertEqual(response.status_code, 413)
        self.assertIn("maximum upload size", response.json()["detail"])
        self.assertEqual(self.scan_service.calls, [])

    def test_raw_verify_rejects_body_above_transport_limit(self) -> None:
        response = self.client.post(
            "/api/v1/scans/verify-raw",
            content=b"x" * 1025,
            headers={"Content-Type": "image/jpeg"},
        )

        self.assertEqual(response.status_code, 413)
        self.assertIn("transport limit", response.json()["detail"])
        self.assertEqual(self.scan_service.calls, [])

    def test_static_scan_rate_limit_returns_retry_after(self) -> None:
        responses = [
            self.client.post(
                "/api/v1/scans/verify",
                files={"image": (f"skin-{index}.jpg", b"jpeg", "image/jpeg")},
            )
            for index in range(3)
        ]

        self.assertEqual([response.status_code for response in responses], [200, 200, 429])
        self.assertGreaterEqual(int(responses[-1].headers["Retry-After"]), 1)

    def test_live_poll_has_separate_higher_rate_limit(self) -> None:
        responses = [
            self.client.post(
                "/api/v1/scans/verify-raw",
                content=b"frame",
                headers={
                    "Content-Type": "image/jpeg",
                    "X-Live-Scan-Poll": "1",
                },
            )
            for _ in range(4)
        ]

        self.assertEqual(
            [response.status_code for response in responses],
            [200, 200, 200, 429],
        )

    def test_live_session_without_auth_returns_unsaved_contract(self) -> None:
        response = self.client.post(
            "/api/v1/scans/live-session",
            json={
                "predicted_label": "Healthy",
                "confidence_percent": 88.5,
                "mode": "live_ar",
                "session_frame_count": 12,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["saved"])
        self.assertEqual(response.json()["scan_mode"], "live_ar")

    def test_live_session_rejects_confidence_outside_percentage_range(self) -> None:
        response = self.client.post(
            "/api/v1/scans/live-session",
            json={
                "predicted_label": "Healthy",
                "confidence_percent": 101,
            },
        )

        self.assertEqual(response.status_code, 422)

    def test_live_session_has_independent_rate_limit(self) -> None:
        payload = {
            "predicted_label": "Healthy",
            "confidence_percent": 88.5,
            "mode": "live_ar",
        }

        responses = [
            self.client.post("/api/v1/scans/live-session", json=payload)
            for _ in range(3)
        ]

        self.assertEqual(
            [response.status_code for response in responses],
            [200, 200, 429],
        )


if __name__ == "__main__":
    unittest.main()
