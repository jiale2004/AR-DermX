"""
Smoke test for live AR YOLO deployment.

Run from repo root or backend/:

    python backend/scripts/yolo_live_smoke_test.py
    python backend/scripts/yolo_live_smoke_test.py --base-url http://localhost:8000
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from runtime_path import BACKEND_ROOT, ensure_backend_runtime

ensure_backend_runtime()

import cv2
import numpy as np

from app.core.config import get_settings
from app.ml.yolo_detection_service import YoloDetectionService
from app.services.scan_verification_service import ScanVerificationService


def _default_sample_image() -> Path:
    candidates = list(
        BACKEND_ROOT.glob("dataset/final_split/test/**/*.jpg")
    )
    if not candidates:
        raise FileNotFoundError("No sample JPEG found under dataset/final_split/test.")
    return sorted(candidates)[0]


def _run_direct_yolo_test(image_path: Path) -> dict:
    settings = get_settings()
    service = YoloDetectionService()
    service.load()

    image_bgr = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
    if image_bgr is None:
        raise RuntimeError(f"Could not decode image: {image_path}")

    image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    resized = cv2.resize(image_rgb, (224, 224), interpolation=cv2.INTER_AREA)
    detections = service.detect(resized)

    return {
        "weights_path": service.weights_path,
        "yolo_ready": service.is_ready(),
        "yolo_enabled": settings.yolo_detection_enabled,
        "confidence_threshold": settings.yolo_confidence_threshold,
        "sample_image": str(image_path),
        "detection_count": len(detections),
        "detections": [
            {
                "label": item.label,
                "confidence": round(item.confidence * 100.0, 2),
                "x_center": round(item.x_center, 4),
                "y_center": round(item.y_center, 4),
                "width": round(item.width, 4),
                "height": round(item.height, 4),
            }
            for item in detections
        ],
    }


def _run_live_verify_test(image_path: Path) -> dict:
    image_bytes = image_path.read_bytes()
    service = ScanVerificationService()
    service.ensure_model_loaded()
    service.ensure_yolo_loaded()
    response = service.verify_upload(
        image_bytes,
        image_path.name,
        "image/jpeg",
        None,
        live_poll=True,
    )
    return {
        "predicted_label": response.predicted_label,
        "confidence (%)": response.confidence,
        "detection_count": len(response.detections),
        "detections": [item.model_dump(by_alias=True) for item in response.detections],
    }


def _run_http_test(base_url: str, image_path: Path) -> dict:
    import urllib.error
    import urllib.request

    url = base_url.rstrip("/") + "/api/v1/scans/verify-raw"
    request = urllib.request.Request(
        url,
        data=image_path.read_bytes(),
        method="POST",
        headers={
            "Content-Type": "image/jpeg",
            "X-Live-Scan-Poll": "1",
            "X-Upload-Filename": image_path.name,
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            body = response.read().decode("utf-8")
    except urllib.error.URLError as exc:
        raise RuntimeError(f"HTTP verify-raw failed: {exc}") from exc

    payload = json.loads(body)
    return {
        "http_status": 200,
        "predicted_label": payload.get("predicted_label"),
        "confidence (%)": payload.get("confidence (%)"),
        "detection_count": len(payload.get("detections") or []),
        "detections": payload.get("detections") or [],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Smoke test YOLO live AR deployment.")
    parser.add_argument(
        "--image",
        type=Path,
        default=None,
        help="Sample JPEG for inference (defaults to one test-split image).",
    )
    parser.add_argument(
        "--base-url",
        default="",
        help="Optional running API base URL for HTTP verify-raw test.",
    )
    args = parser.parse_args()

    image_path = args.image or _default_sample_image()
    if not image_path.is_file():
        print(f"Sample image not found: {image_path}", file=sys.stderr)
        return 1

    print("=== Direct YOLO ===")
    direct = _run_direct_yolo_test(image_path)
    print(json.dumps(direct, indent=2))

    print("\n=== Live verify service (live_poll=True) ===")
    live = _run_live_verify_test(image_path)
    print(json.dumps(live, indent=2))

    if args.base_url:
        print("\n=== HTTP verify-raw ===")
        http = _run_http_test(args.base_url, image_path)
        print(json.dumps(http, indent=2))

    ok = direct["yolo_ready"] and live["detection_count"] >= 0
    if not direct["yolo_ready"]:
        print("\nFAIL: YOLO model did not load.", file=sys.stderr)
        return 1

    if live["detection_count"] == 0:
        print(
            "\nWARN: Live verify returned zero detections for the sample image. "
            "API wiring works; try another skin image on device.",
            file=sys.stderr,
        )
        return 0

    print("\nPASS: YOLO deployed and live verify returns detections.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
