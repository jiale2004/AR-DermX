"""Health checks for backend/dataset/lesions before YOLO retrain prep."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from yolo_retrain_paths import DEFAULT_LESIONS_SOURCE_DIR, IMAGE_SUFFIXES


@dataclass
class SplitHealth:
    split_name: str
    image_count: int = 0
    label_count: int = 0
    empty_label_files: int = 0
    images_without_label: int = 0
    labels_without_image: int = 0

    @property
    def is_usable(self) -> bool:
        return self.image_count > 0


@dataclass
class LesionsDatasetReport:
    source_dir: Path
    splits: list[SplitHealth] = field(default_factory=list)
    class_ids_seen: dict[str, list[int]] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "source_dir": str(self.source_dir.resolve()),
            "splits": [split.__dict__ for split in self.splits],
            "class_ids_seen": self.class_ids_seen,
            "warnings": self.warnings,
        }


class LesionsDatasetChecker:
    """Validate the local lesions YOLO dataset under backend/dataset/lesions."""

    def __init__(self, source_dir: Path = DEFAULT_LESIONS_SOURCE_DIR) -> None:
        self._source_dir = source_dir.resolve()

    def inspect(self) -> LesionsDatasetReport:
        report = LesionsDatasetReport(source_dir=self._source_dir)
        if not self._source_dir.is_dir():
            report.warnings.append(f"Source directory not found: {self._source_dir}")
            return report

        for split_name in ("train", "val", "test"):
            split_health = self._inspect_split(split_name)
            report.splits.append(split_health)
            report.class_ids_seen[split_name] = self._collect_class_ids(split_name)

        train = next((split for split in report.splits if split.split_name == "train"), None)
        val = next((split for split in report.splits if split.split_name == "val"), None)
        test = next((split for split in report.splits if split.split_name == "test"), None)

        if train and train.labels_without_image > 0:
            report.warnings.append(
                f"train has {train.labels_without_image} label files without matching images "
                f"({train.image_count} images present, {train.label_count} labels present)."
            )
        if val and val.image_count == 0 and val.label_count > 0:
            report.warnings.append(
                f"val has {val.label_count} labels but 0 images. "
                "Add images/val or run prepare with --holdout-val-from-train for pilot testing."
            )
        if test and test.image_count == 0:
            report.warnings.append("test split has no images.")

        return report

    def _inspect_split(self, split_name: str) -> SplitHealth:
        images_dir = self._source_dir / "images" / split_name
        labels_dir = self._source_dir / "labels" / split_name
        health = SplitHealth(split_name=split_name)

        image_paths = [
            path
            for path in images_dir.rglob("*")
            if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
        ] if images_dir.is_dir() else []
        label_paths = list(labels_dir.rglob("*.txt")) if labels_dir.is_dir() else []

        image_stems = {path.stem for path in image_paths}
        label_stems = {path.stem for path in label_paths}

        health.image_count = len(image_stems)
        health.label_count = len(label_stems)
        health.images_without_label = len(image_stems - label_stems)
        health.labels_without_image = len(label_stems - image_stems)
        health.empty_label_files = sum(
            1 for path in label_paths if not path.read_text(encoding="utf-8").strip()
        )
        return health

    def _collect_class_ids(self, split_name: str) -> list[int]:
        labels_dir = self._source_dir / "labels" / split_name
        if not labels_dir.is_dir():
            return []

        class_ids: set[int] = set()
        for label_path in labels_dir.rglob("*.txt"):
            for line in label_path.read_text(encoding="utf-8").splitlines():
                stripped = line.strip()
                if not stripped:
                    continue
                try:
                    class_ids.add(int(float(stripped.split()[0])))
                except ValueError:
                    continue
        return sorted(class_ids)

    def write_report(self, output_path: Path) -> LesionsDatasetReport:
        report = self.inspect()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(report.to_dict(), indent=2) + "\n", encoding="utf-8")
        return report
