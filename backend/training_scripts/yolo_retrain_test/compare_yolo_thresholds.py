#!/usr/bin/env python3
"""Compare pilot YOLO detections at multiple confidence thresholds."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import cv2

from yolo_retrain_paths import IMAGE_SUFFIXES

_REPO_ROOT = Path(__file__).resolve().parents[3]
_DEFAULT_WEIGHTS = _REPO_ROOT / "runs" / "detect" / "pilot" / "weights" / "best.pt"
_TEST_ROOT = _REPO_ROOT / "backend" / "dataset" / "final_split" / "test"


@dataclass(frozen=True)
class ImageCase:
    path: Path
    group: str
    class_name: str


@dataclass(frozen=True)
class DetectionSummary:
    count: int
    top_confidence: float | None
    width: float | None
    height: float | None


class YoloThresholdComparer:
    """Score the same images at several YOLO confidence thresholds."""

    def __init__(self, weights_path: Path, imgsz: int = 224) -> None:
        from ultralytics import YOLO  # noqa: PLC0415

        self._weights_path = weights_path.resolve()
        self._imgsz = imgsz
        self._model = YOLO(str(self._weights_path))

    def detect(self, image_path: Path, conf: float) -> DetectionSummary:
        image_bgr = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
        if image_bgr is None:
            raise RuntimeError(f"Could not decode image: {image_path}")

        image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
        resized = cv2.resize(image_rgb, (self._imgsz, self._imgsz), interpolation=cv2.INTER_AREA)
        results = self._model.predict(
            source=resized,
            imgsz=self._imgsz,
            conf=conf,
            verbose=False,
        )
        if not results or results[0].boxes is None or len(results[0].boxes) == 0:
            return DetectionSummary(0, None, None, None)

        boxes = results[0].boxes
        confidences = boxes.conf.cpu().numpy()
        xywhn = boxes.xywhn.cpu().numpy()
        best = int(confidences.argmax())
        return DetectionSummary(
            count=len(boxes),
            top_confidence=round(float(confidences[best]), 4),
            width=round(float(xywhn[best][2]), 4),
            height=round(float(xywhn[best][3]), 4),
        )


def _first_images(directory: Path, limit: int) -> list[Path]:
    paths = sorted(
        path
        for path in directory.rglob("*")
        if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
    )
    return paths[:limit]


def _default_cases() -> list[ImageCase]:
    healthy_dir = _TEST_ROOT / "01_Healthy"
    disease_dirs = [
        (_TEST_ROOT / "03_Acne_And_Rosacea_Photos", "Acne"),
        (_TEST_ROOT / "07_Psoriasis_Pictures_Lichen_Planus_And_Related_Diseases", "Psoriasis"),
        (_TEST_ROOT / "04_Fu_Ringworm", "Fungal"),
    ]

    cases: list[ImageCase] = []
    for path in _first_images(healthy_dir, 3):
        cases.append(ImageCase(path, "Healthy", "Healthy"))

    for directory, class_name in disease_dirs:
        images = _first_images(directory, 1)
        if images:
            cases.append(ImageCase(images[0], "Disease", class_name))

    return cases


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare YOLO detections across confidence thresholds.")
    parser.add_argument("--weights", type=Path, default=_DEFAULT_WEIGHTS)
    parser.add_argument("--thresholds", default="0.25,0.35")
    parser.add_argument("--imgsz", type=int, default=224)
    args = parser.parse_args()

    if not args.weights.is_file():
        print(f"ERROR: weights not found: {args.weights}", file=sys.stderr)
        return 1

    thresholds = [float(part.strip()) for part in args.thresholds.split(",") if part.strip()]
    cases = _default_cases()
    if not cases:
        print("ERROR: no sample images found under final_split/test.", file=sys.stderr)
        return 1

    comparer = YoloThresholdComparer(args.weights, imgsz=args.imgsz)
    rows: list[dict] = []
    for case in cases:
        row = {
            "image": str(case.path.relative_to(_REPO_ROOT)),
            "group": case.group,
            "class": case.class_name,
            "by_threshold": {},
        }
        for conf in thresholds:
            summary = comparer.detect(case.path, conf)
            row["by_threshold"][str(conf)] = {
                "detection_count": summary.count,
                "top_confidence": summary.top_confidence,
                "width": summary.width,
                "height": summary.height,
            }
        rows.append(row)

    healthy_rows = [row for row in rows if row["group"] == "Healthy"]
    disease_rows = [row for row in rows if row["group"] == "Disease"]
    summary = {
        "weights": str(args.weights.resolve()),
        "imgsz": args.imgsz,
        "thresholds": thresholds,
        "rows": rows,
        "counts": {
            str(conf): {
                "healthy_with_detection": sum(
                    1 for row in healthy_rows if row["by_threshold"][str(conf)]["detection_count"] > 0
                ),
                "healthy_total": len(healthy_rows),
                "disease_with_detection": sum(
                    1 for row in disease_rows if row["by_threshold"][str(conf)]["detection_count"] > 0
                ),
                "disease_total": len(disease_rows),
            }
            for conf in thresholds
        },
    }

    print(json.dumps(summary, indent=2))

    print("\n=== Comparison table ===")
    print(f"{'Class':<10} {'Group':<8} {'0.25':>6} {'0.35':>6}  Notes")
    for row in rows:
        c25 = row["by_threshold"].get("0.25", {})
        c35 = row["by_threshold"].get("0.35", {})
        notes = []
        top = c25.get("top_confidence")
        width = c25.get("width")
        if top is not None:
            notes.append(f"top@0.25={top:.2f}")
        if width is not None and width >= 0.60:
            notes.append("large-box")
        print(
            f"{row['class']:<10} {row['group']:<8} "
            f"{c25.get('detection_count', 0):>6} {c35.get('detection_count', 0):>6}  "
            f"{'; '.join(notes)}"
        )

    print("\n=== Counts ===")
    for conf, counts in summary["counts"].items():
        print(
            f"conf={conf}: healthy {counts['healthy_with_detection']}/{counts['healthy_total']} | "
            f"disease {counts['disease_with_detection']}/{counts['disease_total']}"
        )

    c25 = summary["counts"]["0.25"]
    c35 = summary["counts"]["0.35"]
    print("\n=== Recommendation ===")
    if c35["disease_with_detection"] == c35["disease_total"] and c35["healthy_with_detection"] < c25["healthy_with_detection"]:
        print("Use 0.35 for phone trial — disease still detects; healthy FP reduced.")
    elif c25["disease_with_detection"] == c25["disease_total"] and c35["disease_with_detection"] < c25["disease_with_detection"]:
        print("Use 0.25 for phone trial — 0.35 loses disease detections.")
    elif c35["healthy_with_detection"] == 0 and c35["disease_with_detection"] > 0:
        print("Use 0.35 for phone trial — healthy FP cleared while disease still fires.")
    else:
        print(
            "Neither threshold fully separates healthy vs disease. "
            "Prefer 0.35 for phone trial to reduce healthy FP; full retrain still recommended."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
