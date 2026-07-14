#!/usr/bin/env python3
"""Print a health report for backend/dataset/lesions."""

from __future__ import annotations

import argparse
import json
import sys

from lesions_dataset_checker import LesionsDatasetChecker
from yolo_retrain_paths import DEFAULT_LESIONS_SOURCE_DIR


def main() -> int:
    parser = argparse.ArgumentParser(description="Check backend/dataset/lesions readiness.")
    parser.add_argument(
        "--source-dir",
        default=DEFAULT_LESIONS_SOURCE_DIR,
        help="Lesions dataset root.",
    )
    parser.add_argument(
        "--write-report",
        default="",
        help="Optional path to write JSON report.",
    )
    args = parser.parse_args()

    checker = LesionsDatasetChecker(args.source_dir)
    if args.write_report:
        report = checker.write_report(args.write_report)
    else:
        report = checker.inspect()

    print(json.dumps(report.to_dict(), indent=2))

    if report.warnings:
        for warning in report.warnings:
            print(f"WARN: {warning}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
