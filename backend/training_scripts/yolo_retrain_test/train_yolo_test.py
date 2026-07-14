#!/usr/bin/env python3
"""
Train experimental YOLOv8n detector (isolated from production train_tight).

Examples:

    cd backend/training_scripts/yolo_retrain_test

    # Pilot train (after prepare with --max-per-split):
    python train_yolo_test.py --run-name pilot --epochs 20 --imgsz 320

    # Full train:
    python train_yolo_test.py --run-name full --epochs 40 --imgsz 320

Outputs:
    backend/runs/detect/yolo_retrain_test/{pilot,full}/weights/best.pt

Prepared dataset default:
    backend/dataset/yolo_retrain_test/lesions_single_class/data.yaml
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from yolo_retrain_paths import (
    DEFAULT_PREPARED_DATASET_DIR,
    DEFAULT_TRAIN_PROJECT_DIR,
    FULL_RUN_NAME,
    PILOT_RUN_NAME,
)
from yolo_test_trainer import YoloTestTrainConfig, YoloTestTrainer


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Train experimental YOLOv8n detector.")
    parser.add_argument(
        "--data-yaml",
        type=Path,
        default=DEFAULT_PREPARED_DATASET_DIR / "data.yaml",
        help="Prepared dataset data.yaml path.",
    )
    parser.add_argument(
        "--project-dir",
        type=Path,
        default=DEFAULT_TRAIN_PROJECT_DIR,
        help="Ultralytics project directory for test runs.",
    )
    parser.add_argument(
        "--run-name",
        choices=(PILOT_RUN_NAME, FULL_RUN_NAME),
        default=PILOT_RUN_NAME,
        help="Run folder name under project-dir.",
    )
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--imgsz", type=int, default=320)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--device", default="0")
    parser.add_argument("--patience", type=int, default=20)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--seed", type=int, default=1337)
    parser.add_argument(
        "--no-single-cls",
        action="store_true",
        help="Disable Ultralytics single_cls mode.",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Resume from last checkpoint in the run folder.",
    )
    return parser


def main() -> int:
    args = _build_parser().parse_args()

    config = YoloTestTrainConfig(
        data_yaml=args.data_yaml.resolve(),
        project_dir=args.project_dir.resolve(),
        run_name=args.run_name,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        patience=args.patience,
        workers=args.workers,
        seed=args.seed,
        single_cls=not args.no_single_cls,
        resume=args.resume,
    )

    trainer = YoloTestTrainer(config)
    try:
        summary = trainer.train()
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"ERROR: Training failed: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(summary, indent=2))
    if summary.get("best_weights"):
        print("\nNext:")
        print(
            "  python evaluate_yolo_test.py "
            f"--weights {summary['best_weights']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
