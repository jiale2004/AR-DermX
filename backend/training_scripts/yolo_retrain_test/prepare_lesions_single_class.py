#!/usr/bin/env python3
"""
Prepare backend/dataset/lesions for experimental single-class YOLO training.

Local workflow (no GPU required):

    cd backend/training_scripts/yolo_retrain_test

    # 0) Inspect local dataset health:
    python check_lesions_dataset.py

    # 1) Pilot subset (uses available train/test images only):
    python prepare_lesions_single_class.py --max-per-split 300 --holdout-val-from-train 0.1

    # 2) Full prepare (after you finish copying all train + val images):
    python prepare_lesions_single_class.py

Source layout (current repo):
    backend/dataset/lesions/
      images/{train,val,test}
      labels/{train,val,test}

Outputs:
    backend/dataset/yolo_retrain_test/lesions_single_class/
      images/{train,val,test}
      labels/{train,val,test}
      data.yaml
      prepare_report.json

This does NOT modify production YOLO weights or app settings.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from lesions_dataset_checker import LesionsDatasetChecker
from yolo_retrain_paths import DEFAULT_LESIONS_SOURCE_DIR, DEFAULT_PREPARED_DATASET_DIR
from zenodo_single_class_preparer import PrepareJobConfig, ZenodoSingleClassPreparer


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Convert backend/dataset/lesions to single-class skin_lesion YOLO format.",
    )
    parser.add_argument(
        "--source-dir",
        type=Path,
        default=DEFAULT_LESIONS_SOURCE_DIR,
        help=f"Lesions dataset root (default: {DEFAULT_LESIONS_SOURCE_DIR}).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_PREPARED_DATASET_DIR,
        help=f"Prepared dataset output (default: {DEFAULT_PREPARED_DATASET_DIR}).",
    )
    parser.add_argument(
        "--max-per-split",
        type=int,
        default=None,
        help="Optional cap per split for pilot prep (e.g. 300).",
    )
    parser.add_argument(
        "--holdout-val-from-train",
        type=float,
        default=0.0,
        help=(
            "When images/val is missing, move this train fraction into prepared val "
            "(e.g. 0.1 for pilot)."
        ),
    )
    parser.add_argument(
        "--background-class-ids",
        default="",
        help="Comma-separated source class IDs to treat as healthy negatives.",
    )
    parser.add_argument(
        "--symlink-images",
        action="store_true",
        help="Symlink images instead of copying (saves disk space).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Count files only; do not write dataset files.",
    )
    parser.add_argument(
        "--skip-health-check",
        action="store_true",
        help="Skip lesions dataset health warnings.",
    )
    return parser


def _parse_background_ids(raw: str) -> frozenset[int] | None:
    cleaned = raw.strip()
    if not cleaned:
        return None
    return frozenset(int(part.strip()) for part in cleaned.split(",") if part.strip())


def _default_holdout_if_needed(source_dir: Path, requested: float) -> float:
    if requested > 0.0:
        return requested

    checker = LesionsDatasetChecker(source_dir)
    report = checker.inspect()
    val = next((split for split in report.splits if split.split_name == "val"), None)
    if val is not None and val.image_count == 0:
        return 0.1
    return 0.0


def main() -> int:
    args = _build_parser().parse_args()
    source_dir = args.source_dir.resolve()

    if not args.skip_health_check:
        checker = LesionsDatasetChecker(source_dir)
        report = checker.inspect()
        print(json.dumps(report.to_dict(), indent=2))
        for warning in report.warnings:
            print(f"WARN: {warning}", file=sys.stderr)

    holdout_fraction = _default_holdout_if_needed(source_dir, args.holdout_val_from_train)
    if holdout_fraction > 0.0 and args.holdout_val_from_train <= 0.0:
        print(
            f"INFO: images/val missing; using holdout_val_fraction={holdout_fraction}",
            file=sys.stderr,
        )

    config = PrepareJobConfig(
        source_dir=source_dir,
        output_dir=args.output_dir.resolve(),
        background_class_ids=_parse_background_ids(args.background_class_ids),
        max_per_split=args.max_per_split,
        holdout_val_fraction=holdout_fraction,
        symlink_images=args.symlink_images,
        dry_run=args.dry_run,
    )

    preparer = ZenodoSingleClassPreparer(config)
    try:
        data_yaml = preparer.run()
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    summary = {
        "data_yaml": str(data_yaml),
        "source_dir": str(config.source_dir),
        "output_dir": str(config.output_dir),
        "dry_run": config.dry_run,
        "holdout_val_fraction": config.holdout_val_fraction,
        "stats": preparer.stats.__dict__,
    }
    print(json.dumps(summary, indent=2))

    if preparer.stats.lesion_images == 0:
        print(
            "WARN: No lesion images were prepared. Check backend/dataset/lesions layout.",
            file=sys.stderr,
        )
        return 2

    print("\nNext:")
    print("  ./run_pilot.sh")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
