#!/usr/bin/env python3
"""
Evaluate experimental YOLO weights (no production app changes).

Examples:

    cd backend/training_scripts/yolo_retrain_test

    # Prepared lesions test split metrics + previews:
    python evaluate_yolo_test.py \\
      --weights ../../runs/detect/yolo_retrain_test/pilot/weights/best.pt \\
      --data-yaml ../../dataset/yolo_retrain_test/lesions_single_class/data.yaml \\
      --image-dir ../../dataset/yolo_retrain_test/lesions_single_class/images/test

    # AR-DermX sample images from final_split:
    python evaluate_yolo_test.py \\
      --weights ../../runs/detect/yolo_retrain_test/pilot/weights/best.pt \\
      --image-dir ../../dataset/final_split/test \\
      --max-images 50 \\
      --conf 0.10
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from yolo_retrain_paths import DEFAULT_PREPARED_DATASET_DIR, DEFAULT_TRAIN_PROJECT_DIR, PILOT_RUN_NAME
from yolo_test_evaluator import YoloTestEvalConfig, YoloTestEvaluator


def _default_weights() -> Path:
    return DEFAULT_TRAIN_PROJECT_DIR / PILOT_RUN_NAME / "weights" / "best.pt"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Evaluate experimental YOLO weights.")
    parser.add_argument(
        "--weights",
        type=Path,
        default=_default_weights(),
        help="Path to trained .pt weights.",
    )
    parser.add_argument(
        "--data-yaml",
        type=Path,
        default=DEFAULT_PREPARED_DATASET_DIR / "data.yaml",
        help="Optional data.yaml for Ultralytics val() on test split.",
    )
    parser.add_argument(
        "--image-dir",
        type=Path,
        default=DEFAULT_PREPARED_DATASET_DIR / "images" / "test",
        help="Folder of images for detection-rate scoring.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Directory for eval_report.json and preview images.",
    )
    parser.add_argument("--conf", type=float, default=0.15)
    parser.add_argument("--imgsz", type=int, default=320)
    parser.add_argument("--device", default="0")
    parser.add_argument("--max-images", type=int, default=None)
    parser.add_argument(
        "--no-previews",
        action="store_true",
        help="Skip writing annotated preview images.",
    )
    return parser


def main() -> int:
    args = _build_parser().parse_args()

    weights_path = args.weights.resolve()
    output_dir = (
        args.output_dir.resolve()
        if args.output_dir is not None
        else weights_path.parent.parent / "eval"
    )

    config = YoloTestEvalConfig(
        weights_path=weights_path,
        data_yaml=args.data_yaml.resolve() if args.data_yaml else None,
        image_dir=args.image_dir.resolve() if args.image_dir else None,
        output_dir=output_dir,
        conf=args.conf,
        imgsz=args.imgsz,
        device=args.device,
        max_images=args.max_images,
        write_previews=not args.no_previews,
    )

    evaluator = YoloTestEvaluator(config)
    try:
        summary = evaluator.evaluate()
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"ERROR: Evaluation failed: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(summary, indent=2))

    folder_eval = summary.get("folder_eval") or {}
    detection_rate = folder_eval.get("detection_rate")
    if detection_rate is not None and detection_rate < 0.2:
        print(
            "\nWARN: Detection rate below 20% on scored folder. "
            "Try lower --conf (e.g. 0.10) or retrain with more epochs.",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
