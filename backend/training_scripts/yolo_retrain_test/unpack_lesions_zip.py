#!/usr/bin/env python3
"""
Unpack a lesions YOLO zip on HPC into backend/dataset/lesions.

Examples:

    cd backend/training_scripts/yolo_retrain_test

    # Zip already uploaded somewhere on the node:
    python unpack_lesions_zip.py --zip ~/uploads/lesions.zip

    # Or place lesions.zip under backend/dataset/ and run:
    python unpack_lesions_zip.py

Expected zip contents (any of these):
    images/{train,val,test} + labels/{train,val,test}
    lesions/images/... + lesions/labels/...
"""

from __future__ import annotations

import argparse
import shutil
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path

from yolo_retrain_paths import DEFAULT_LESIONS_SOURCE_DIR, DEFAULT_LESIONS_ZIP_CANDIDATES


@dataclass(frozen=True)
class UnpackJobConfig:
    zip_path: Path
    output_dir: Path = DEFAULT_LESIONS_SOURCE_DIR
    clean_output: bool = True


class LesionsZipUnpacker:
    """Extract a lesions YOLO archive and normalize to images/ + labels/ layout."""

    def __init__(self, config: UnpackJobConfig) -> None:
        self._config = config

    def run(self) -> Path:
        zip_path = self._config.zip_path.resolve()
        if not zip_path.is_file():
            raise FileNotFoundError(f"Zip not found: {zip_path}")
        if zip_path.stat().st_size == 0:
            raise ValueError(f"Zip is empty (0 bytes): {zip_path}")
        if not zipfile.is_zipfile(zip_path):
            raise ValueError(f"Not a valid zip archive: {zip_path}")

        output_dir = self._config.output_dir.resolve()
        staging_dir = output_dir.parent / f".{output_dir.name}_unpack_staging"
        if staging_dir.exists():
            shutil.rmtree(staging_dir)
        staging_dir.mkdir(parents=True, exist_ok=True)

        with zipfile.ZipFile(zip_path, "r") as archive:
            archive.extractall(staging_dir)

        dataset_root = self._find_dataset_root(staging_dir)
        if self._config.clean_output and output_dir.exists():
            shutil.rmtree(output_dir)
        output_dir.parent.mkdir(parents=True, exist_ok=True)
        if output_dir.exists():
            shutil.rmtree(output_dir)
        shutil.move(str(dataset_root), str(output_dir))

        # Remove staging leftovers (empty parents / unused extracted trees).
        if staging_dir.exists():
            shutil.rmtree(staging_dir, ignore_errors=True)

        self._assert_layout(output_dir)
        return output_dir

    def _find_dataset_root(self, staging_dir: Path) -> Path:
        direct = staging_dir
        if self._looks_like_dataset(direct):
            return direct

        children = [path for path in staging_dir.iterdir() if path.is_dir() and path.name != "__MACOSX"]
        for child in children:
            if self._looks_like_dataset(child):
                return child
            nested = child / "lesions"
            if nested.is_dir() and self._looks_like_dataset(nested):
                return nested

        # Search one more level for images/ + labels/.
        for path in staging_dir.rglob("images"):
            if not path.is_dir():
                continue
            candidate = path.parent
            if self._looks_like_dataset(candidate) and "__MACOSX" not in candidate.parts:
                return candidate

        raise ValueError(
            "Could not find YOLO lesions layout in zip. Expected images/ and labels/ "
            "with train/val/test splits."
        )

    @staticmethod
    def _looks_like_dataset(root: Path) -> bool:
        return (root / "images").is_dir() and (root / "labels").is_dir()

    @staticmethod
    def _assert_layout(output_dir: Path) -> None:
        images = output_dir / "images"
        labels = output_dir / "labels"
        if not images.is_dir() or not labels.is_dir():
            raise ValueError(f"Unpacked dataset missing images/ or labels/: {output_dir}")


def _resolve_default_zip() -> Path | None:
    for candidate in DEFAULT_LESIONS_ZIP_CANDIDATES:
        if candidate.is_file():
            return candidate
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Unpack lesions.zip into backend/dataset/lesions.")
    parser.add_argument(
        "--zip",
        type=Path,
        default=None,
        help="Path to lesions zip (default: search common upload locations).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_LESIONS_SOURCE_DIR,
        help=f"Destination dataset root (default: {DEFAULT_LESIONS_SOURCE_DIR}).",
    )
    parser.add_argument(
        "--keep-existing",
        action="store_true",
        help="Do not delete existing output_dir before unpack (still replaced by move).",
    )
    args = parser.parse_args()

    zip_path = args.zip.resolve() if args.zip is not None else _resolve_default_zip()
    if zip_path is None:
        print(
            "ERROR: No zip provided and none found. Tried:\n  "
            + "\n  ".join(str(path) for path in DEFAULT_LESIONS_ZIP_CANDIDATES),
            file=sys.stderr,
        )
        return 1

    config = UnpackJobConfig(
        zip_path=zip_path,
        output_dir=args.output_dir.resolve(),
        clean_output=not args.keep_existing,
    )
    unpacker = LesionsZipUnpacker(config)
    try:
        output_dir = unpacker.run()
    except (FileNotFoundError, ValueError, zipfile.BadZipFile) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Unpacked {zip_path} -> {output_dir}")
    print("Next: python check_lesions_dataset.py && python prepare_lesions_single_class.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
