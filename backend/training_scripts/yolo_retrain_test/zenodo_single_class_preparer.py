"""Convert a multi-class Zenodo YOLO dataset into single-class skin_lesion format."""

from __future__ import annotations

import json
import random
import re
import shutil
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Iterator

from yolo_retrain_paths import (
    BACKGROUND_CLASS_NAME_HINTS,
    DEFAULT_PREPARED_DATASET_DIR,
    DEFAULT_SINGLE_CLASS_NAME,
    IMAGE_SUFFIXES,
)


@dataclass(frozen=True)
class SplitLayout:
    """One YOLO split with parallel image and label directories."""

    split_name: str
    images_dir: Path
    labels_dir: Path


@dataclass
class PrepareStats:
    """Counters written to prepare_report.json."""

    images_copied: int = 0
    lesion_images: int = 0
    negative_images: int = 0
    labels_written: int = 0
    boxes_rewritten: int = 0
    skipped_missing_label: int = 0
    decode_or_copy_failures: int = 0
    per_split: dict[str, dict[str, int]] = field(default_factory=dict)


@dataclass(frozen=True)
class PrepareJobConfig:
    source_dir: Path
    output_dir: Path = DEFAULT_PREPARED_DATASET_DIR
    single_class_name: str = DEFAULT_SINGLE_CLASS_NAME
    background_class_ids: frozenset[int] | None = None
    max_per_split: int | None = None
    holdout_val_fraction: float = 0.0
    seed: int = 1337
    symlink_images: bool = False
    dry_run: bool = False


class ZenodoLayoutResolver:
    """Detect common YOLO directory layouts inside an extracted Zenodo archive."""

    _SPLIT_ALIASES: dict[str, str] = {
        "train": "train",
        "training": "train",
        "val": "val",
        "valid": "val",
        "validation": "val",
        "test": "test",
        "testing": "test",
    }

    def resolve(self, source_dir: Path) -> list[SplitLayout]:
        if not source_dir.is_dir():
            raise FileNotFoundError(f"Source directory not found: {source_dir}")

        layouts = self._resolve_images_labels_layout(source_dir)
        if layouts:
            return layouts

        layouts = self._resolve_split_first_layout(source_dir)
        if layouts:
            return layouts

        raise ValueError(
            "Could not detect YOLO layout. Expected either "
            "images/{train,val,test} + labels/{train,val,test}, or "
            "{train,val,test}/{images,labels} under the source root."
        )

    def _resolve_images_labels_layout(self, source_dir: Path) -> list[SplitLayout]:
        images_root = source_dir / "images"
        labels_root = source_dir / "labels"
        if not images_root.is_dir() or not labels_root.is_dir():
            return []

        layouts: list[SplitLayout] = []
        discovered_splits: set[str] = set()

        if images_root.is_dir():
            for child in images_root.iterdir():
                if not child.is_dir():
                    continue
                split_name = self._SPLIT_ALIASES.get(child.name.lower())
                if split_name is not None:
                    discovered_splits.add(split_name)

        if labels_root.is_dir():
            for child in labels_root.iterdir():
                if not child.is_dir():
                    continue
                split_name = self._SPLIT_ALIASES.get(child.name.lower())
                if split_name is not None:
                    discovered_splits.add(split_name)

        for split_name in sorted(discovered_splits):
            images_dir = images_root / split_name
            if not images_dir.is_dir():
                continue
            labels_dir = labels_root / split_name
            if not labels_dir.is_dir():
                labels_dir = labels_root / split_name
            if labels_dir.is_dir():
                layouts.append(SplitLayout(split_name, images_dir, labels_dir))
        return layouts

    def _resolve_split_first_layout(self, source_dir: Path) -> list[SplitLayout]:
        layouts: list[SplitLayout] = []
        for child in sorted(source_dir.iterdir()):
            if not child.is_dir():
                continue
            split_name = self._SPLIT_ALIASES.get(child.name.lower())
            if split_name is None:
                continue
            images_dir = child / "images"
            labels_dir = child / "labels"
            if images_dir.is_dir() and labels_dir.is_dir():
                layouts.append(SplitLayout(split_name, images_dir, labels_dir))
        return layouts


class ZenodoSingleClassPreparer:
    """Rewrite lesion boxes to class 0 and keep healthy skin as negatives."""

    def __init__(self, config: PrepareJobConfig) -> None:
        self._config = config
        self._resolver = ZenodoLayoutResolver()
        self._stats = PrepareStats()
        self._background_class_ids = config.background_class_ids

    @property
    def stats(self) -> PrepareStats:
        return self._stats

    def run(self) -> Path:
        layouts = self._resolver.resolve(self._config.source_dir)
        if self._background_class_ids is None:
            self._background_class_ids = self._infer_background_class_ids(
                self._config.source_dir
            )

        if not self._config.dry_run:
            self._prepare_output_dirs(layouts)

        for layout in layouts:
            self._process_split(layout)

        if self._config.holdout_val_fraction > 0.0:
            self._holdout_validation_from_train()

        data_yaml_path = self._config.output_dir / "data.yaml"
        if not self._config.dry_run:
            self._write_data_yaml(data_yaml_path)
            self._write_report(layouts, data_yaml_path)

        return data_yaml_path

    def _prepare_output_dirs(self, layouts: Iterable[SplitLayout]) -> None:
        for layout in layouts:
            (self._config.output_dir / "images" / layout.split_name).mkdir(
                parents=True, exist_ok=True
            )
            (self._config.output_dir / "labels" / layout.split_name).mkdir(
                parents=True, exist_ok=True
            )

    def _process_split(self, layout: SplitLayout) -> None:
        split_stats = {
            "images": 0,
            "lesion_images": 0,
            "negative_images": 0,
            "labels_written": 0,
        }
        self._stats.per_split[layout.split_name] = split_stats

        image_paths = sorted(
            path
            for path in layout.images_dir.rglob("*")
            if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
        )
        if self._config.max_per_split is not None:
            split_seed = self._config.seed + sum(ord(char) for char in layout.split_name)
            random.Random(split_seed).shuffle(image_paths)
            image_paths = image_paths[: self._config.max_per_split]

        for image_path in image_paths:
            split_stats["images"] += 1
            self._stats.images_copied += 1

            label_path = self._matching_label_path(layout.labels_dir, image_path)
            rewritten_boxes = self._rewrite_label_boxes(label_path)

            output_stem = image_path.stem
            output_image = (
                self._config.output_dir
                / "images"
                / layout.split_name
                / f"{output_stem}{image_path.suffix.lower()}"
            )
            output_label = (
                self._config.output_dir
                / "labels"
                / layout.split_name
                / f"{output_stem}.txt"
            )

            if rewritten_boxes is None:
                self._stats.skipped_missing_label += 1
                self._stats.negative_images += 1
                split_stats["negative_images"] += 1
                if not self._config.dry_run:
                    self._copy_or_link_image(image_path, output_image)
                    if output_label.exists():
                        output_label.unlink()
                continue

            if not rewritten_boxes:
                self._stats.negative_images += 1
                split_stats["negative_images"] += 1
                if not self._config.dry_run:
                    self._copy_or_link_image(image_path, output_image)
                    if output_label.exists():
                        output_label.unlink()
                continue

            self._stats.lesion_images += 1
            split_stats["lesion_images"] += 1
            if not self._config.dry_run:
                self._copy_or_link_image(image_path, output_image)
                output_label.write_text(
                    "\n".join(rewritten_boxes) + "\n",
                    encoding="utf-8",
                )
                self._stats.labels_written += 1
                split_stats["labels_written"] += 1

    def _rewrite_label_boxes(self, label_path: Path | None) -> list[str] | None:
        if label_path is None or not label_path.is_file():
            return None

        rewritten: list[str] = []
        for raw_line in label_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) < 5:
                continue
            try:
                class_id = int(float(parts[0]))
            except ValueError:
                continue

            if class_id in self._background_class_ids:
                continue

            rewritten.append("0 " + " ".join(parts[1:5]))
            self._stats.boxes_rewritten += 1

        return rewritten

    def _matching_label_path(
        self,
        labels_dir: Path,
        image_path: Path,
    ) -> Path | None:
        direct = labels_dir / f"{image_path.stem}.txt"
        if direct.is_file():
            return direct

        for candidate in labels_dir.rglob(f"{image_path.stem}.txt"):
            if candidate.is_file():
                return candidate
        return None

    def _copy_or_link_image(self, source: Path, destination: Path) -> None:
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            destination.unlink()

        try:
            if self._config.symlink_images:
                destination.symlink_to(source.resolve())
            else:
                shutil.copy2(source, destination)
        except OSError:
            self._stats.decode_or_copy_failures += 1

    def _holdout_validation_from_train(self) -> None:
        """Move a random train fraction into val when source val images are missing."""
        train_images_dir = self._config.output_dir / "images" / "train"
        val_images_dir = self._config.output_dir / "images" / "val"
        train_labels_dir = self._config.output_dir / "labels" / "train"
        val_labels_dir = self._config.output_dir / "labels" / "val"

        if not train_images_dir.is_dir():
            return

        existing_val_images = [
            path
            for path in val_images_dir.rglob("*")
            if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
        ] if val_images_dir.is_dir() else []
        if existing_val_images:
            return

        image_paths = sorted(
            path
            for path in train_images_dir.rglob("*")
            if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
        )
        if len(image_paths) < 2:
            return

        holdout_count = max(
            1,
            int(round(len(image_paths) * self._config.holdout_val_fraction)),
        )
        random.Random(self._config.seed).shuffle(image_paths)
        holdout_images = image_paths[:holdout_count]

        val_images_dir.mkdir(parents=True, exist_ok=True)
        val_labels_dir.mkdir(parents=True, exist_ok=True)

        for image_path in holdout_images:
            relative_name = image_path.name
            label_path = train_labels_dir / f"{image_path.stem}.txt"
            destination_image = val_images_dir / relative_name
            destination_label = val_labels_dir / f"{image_path.stem}.txt"

            if not self._config.dry_run:
                shutil.move(str(image_path), str(destination_image))
                if label_path.is_file():
                    shutil.move(str(label_path), str(destination_label))
                elif destination_label.exists():
                    destination_label.unlink()

    def _write_data_yaml(self, data_yaml_path: Path) -> None:
        # Use "." so data.yaml is portable across Mac/HPC when uploaded as a folder.
        lines = [
            "path: .",
            "train: images/train",
            "val: images/val",
            "test: images/test",
            "nc: 1",
            "names:",
            f"  - {self._config.single_class_name}",
        ]
        data_yaml_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def _write_report(
        self,
        layouts: Iterable[SplitLayout],
        data_yaml_path: Path,
    ) -> None:
        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "source_dir": str(self._config.source_dir.resolve()),
            "output_dir": str(self._config.output_dir.resolve()),
            "data_yaml": str(data_yaml_path.resolve()),
            "single_class_name": self._config.single_class_name,
            "background_class_ids": sorted(self._background_class_ids or []),
            "holdout_val_fraction": self._config.holdout_val_fraction,
            "splits_detected": [layout.split_name for layout in layouts],
            "stats": {
                "images_copied": self._stats.images_copied,
                "lesion_images": self._stats.lesion_images,
                "negative_images": self._stats.negative_images,
                "labels_written": self._stats.labels_written,
                "boxes_rewritten": self._stats.boxes_rewritten,
                "skipped_missing_label": self._stats.skipped_missing_label,
                "decode_or_copy_failures": self._stats.decode_or_copy_failures,
                "per_split": self._stats.per_split,
            },
        }
        report_path = self._config.output_dir / "prepare_report.json"
        report_path.write_text(
            json.dumps(report, indent=2) + "\n",
            encoding="utf-8",
        )

    def _infer_background_class_ids(self, source_dir: Path) -> frozenset[int]:
        data_yaml = source_dir / "data.yaml"
        if not data_yaml.is_file():
            return frozenset()

        names = self._parse_class_names(data_yaml.read_text(encoding="utf-8"))
        background_ids: set[int] = set()
        for index, name in enumerate(names):
            normalized = re.sub(r"[^a-z0-9]+", "_", name.strip().lower())
            if normalized in BACKGROUND_CLASS_NAME_HINTS:
                background_ids.add(index)
        return frozenset(background_ids)

    @staticmethod
    def _parse_class_names(yaml_text: str) -> list[str]:
        names: list[str] = []
        in_names = False
        for line in yaml_text.splitlines():
            stripped = line.strip()
            if stripped.startswith("names:"):
                in_names = True
                continue
            if not in_names:
                continue
            if stripped.startswith("- "):
                names.append(stripped[2:].strip().strip("'\""))
                continue
            if stripped and not stripped.startswith("#"):
                in_names = False
        return names


def iter_preview_images(
    prepared_dir: Path,
    split_name: str = "test",
    limit: int = 12,
) -> Iterator[Path]:
    images_dir = prepared_dir / "images" / split_name
    if not images_dir.is_dir():
        return iter(())

    paths = sorted(
        path
        for path in images_dir.rglob("*")
        if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
    )
    return iter(paths[:limit])
