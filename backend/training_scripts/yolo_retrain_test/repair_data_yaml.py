#!/usr/bin/env python3
"""Pin data.yaml path to the absolute dataset root before YOLO train/val."""

from __future__ import annotations

import argparse
import sys

from yolo_data_yaml import normalize_data_yaml
from yolo_retrain_paths import DEFAULT_PREPARED_DATASET_DIR


def main() -> int:
    parser = argparse.ArgumentParser(description="Normalize lesions data.yaml dataset path.")
    parser.add_argument(
        "--data-yaml",
        default=DEFAULT_PREPARED_DATASET_DIR / "data.yaml",
        help="Path to lesions_single_class/data.yaml",
    )
    args = parser.parse_args()
    try:
        updated = normalize_data_yaml(args.data_yaml)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Updated dataset path in {updated}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
