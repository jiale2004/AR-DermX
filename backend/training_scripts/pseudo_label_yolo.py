#!/usr/bin/env python3
"""
Generate YOLO-format pseudo bounding boxes from Grad-CAM saliency maps.

Uses the deployed EfficientNet-B0 classifier (Run 004 weights) and ground-truth
class folders to produce one box per image for detection fine-tuning or QC.

Example (quick smoke test on the local test split):

    cd backend/training_scripts
    python pseudo_label_yolo.py --split test --max-per-class 5 --preview-count 10

Full export (long-running; use GPU machine):

    python pseudo_label_yolo.py --split all --source final_split

Tighter pseudo-labels for localized YOLO boxes (re-export before retrain):

    python pseudo_label_yolo.py --split all --source final_split --tight --no-resume \\
        --output-dir ../dataset/yolo_pseudo_tight

If GPU Conv2D fails with a CuDNN version mismatch on HPC, either upgrade CuDNN in the venv:

    pip install --upgrade "nvidia-cudnn-cu12>=9.3.0"

or run on CPU (slower but stable):

    python pseudo_label_yolo.py --split all --source final_split --tight --no-resume --cpu
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import random
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Iterator, Optional

import cv2
import numpy as np

_SCRIPT_DIR = Path(__file__).resolve().parent
_BACKEND_DIR = _SCRIPT_DIR.parent
if str(_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(_BACKEND_DIR))
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from app.ml.classifier_constants import (  # noqa: E402
    IMG_SHAPE,
    SKIN_CLASS_DIRECTORY_NAMES,
    SKIN_CLASS_LABELS,
)
from app.ml.gradcam import GradCamGenerator  # noqa: E402
from app.ml.gradcam_bbox import (  # noqa: E402
    BboxExtractionStatus,
    GradCamBoundingBoxExtractor,
)
from app.ml.inference_service import SkinInferenceService  # noqa: E402
from config import RAW_CLASS_FOLDERS  # noqa: E402

logger = logging.getLogger(__name__)

_IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"}
_TARGET_SIZE = (IMG_SHAPE[1], IMG_SHAPE[0])


@dataclass(frozen=True)
class LabeledImage:
    path: Path
    split: str
    class_index: int
    class_name: str


@dataclass
class PseudoLabelJobConfig:
    source: str = "final_split"
    split: str = "test"
    output_dir: Path = field(default_factory=lambda: _BACKEND_DIR / "dataset" / "yolo_pseudo")
    label_preset: str = "default"
    max_per_class: Optional[int] = None
    preview_count: int = 30
    threshold_fraction: float = 0.25
    min_area_fraction: float = 0.01
    padding_fraction: float = 0.06
    fallback_box_fraction: float = 0.72
    max_box_side_fraction: float = 1.0
    max_box_area_fraction: float = 1.0
    shrink_mask_iterations: int = 0
    allow_fallback: bool = True
    symlink_images: bool = True
    use_cpu: bool = False
    seed: int = 1337
    resume: bool = True


@dataclass
class PseudoLabelStats:
    processed: int = 0
    skipped_existing: int = 0
    decode_failures: int = 0
    status_counts: Counter = field(default_factory=Counter)
    per_class: Counter = field(default_factory=Counter)


class PseudoLabelYoloExporter:
    """Runs Grad-CAM pseudo-labeling and writes an Ultralytics-compatible dataset."""

    def __init__(self, config: PseudoLabelJobConfig) -> None:
        self._config = config
        self._service = SkinInferenceService()
        self._gradcam = GradCamGenerator(self._service)
        self._bbox_extractor = GradCamBoundingBoxExtractor(
            threshold_fraction=config.threshold_fraction,
            min_area_fraction=config.min_area_fraction,
            padding_fraction=config.padding_fraction,
            fallback_box_fraction=config.fallback_box_fraction,
            max_box_side_fraction=config.max_box_side_fraction,
            max_box_area_fraction=config.max_box_area_fraction,
            shrink_mask_iterations=config.shrink_mask_iterations,
        )
        self._stats = PseudoLabelStats()
        self._preview_written = 0

    def run(self) -> PseudoLabelStats:
        self._service.load()
        if not self._service.is_ready():
            raise RuntimeError(
                "Classifier weights are not loaded. Place run004.weights.h5 under backend/models/."
            )

        self._prepare_output_dirs()
        self._write_data_yaml()

        for labeled_image in self._iter_labeled_images():
            self._process_image(labeled_image)

        self._write_manifest()
        logger.info(
            "Pseudo-labeling complete: processed=%s skipped=%s decode_failures=%s statuses=%s",
            self._stats.processed,
            self._stats.skipped_existing,
            self._stats.decode_failures,
            dict(self._stats.status_counts),
        )
        return self._stats

    def _prepare_output_dirs(self) -> None:
        root = self._config.output_dir
        for split_name in ("train", "val", "test"):
            (root / "images" / split_name).mkdir(parents=True, exist_ok=True)
            (root / "labels" / split_name).mkdir(parents=True, exist_ok=True)
        (root / "previews").mkdir(parents=True, exist_ok=True)

    def _write_data_yaml(self) -> None:
        names = list(SKIN_CLASS_LABELS)
        yaml_lines = [
            f"path: {self._config.output_dir.resolve()}",
            "train: images/train",
            "val: images/val",
            "test: images/test",
            f"nc: {len(names)}",
            "names:",
        ]
        yaml_lines.extend(f"  - {name}" for name in names)
        yaml_path = self._config.output_dir / "data.yaml"
        yaml_path.write_text("\n".join(yaml_lines) + "\n", encoding="utf-8")

    def _iter_labeled_images(self) -> Iterator[LabeledImage]:
        splits = self._resolve_splits()

        for split_name in splits:
            for class_index, class_dir_name in enumerate(SKIN_CLASS_DIRECTORY_NAMES):
                class_root = self._resolve_class_root(split_name, class_dir_name)
                if class_root is None or not class_root.is_dir():
                    continue

                image_paths = sorted(
                    path
                    for path in class_root.rglob("*")
                    if path.is_file() and path.suffix.lower() in _IMAGE_SUFFIXES
                )
                if self._config.max_per_class is not None:
                    random.Random(self._config.seed + class_index).shuffle(image_paths)
                    image_paths = image_paths[: self._config.max_per_class]

                for image_path in image_paths:
                    yield LabeledImage(
                        path=image_path,
                        split=split_name,
                        class_index=class_index,
                        class_name=SKIN_CLASS_LABELS[class_index],
                    )

    def _resolve_splits(self) -> list[str]:
        if self._config.source == "raw":
            return [self._config.split if self._config.split != "all" else "train"]
        if self._config.split == "all":
            return ["train", "val", "test"]
        return [self._config.split]

    def _resolve_class_root(self, split_name: str, class_dir_name: str) -> Optional[Path]:
        if self._config.source == "final_split":
            return _BACKEND_DIR / "dataset" / "final_split" / split_name / class_dir_name

        raw_name = _raw_folder_for_class_dir(class_dir_name)
        if raw_name is None:
            return None
        return _BACKEND_DIR / "dataset" / "raw" / raw_name

    def _process_image(self, labeled_image: LabeledImage) -> None:
        output_stem = self._build_output_stem(labeled_image)
        label_path = self._config.output_dir / "labels" / labeled_image.split / f"{output_stem}.txt"
        image_out_path = self._config.output_dir / "images" / labeled_image.split / f"{output_stem}.jpg"

        if self._config.resume and label_path.exists() and image_out_path.exists():
            self._stats.skipped_existing += 1
            return

        prepared = self._load_and_preprocess(labeled_image.path)
        if prepared is None:
            self._stats.decode_failures += 1
            return

        resized_rgb, model_batch = prepared
        heatmap = self._gradcam.heatmap(model_batch, labeled_image.class_index)
        box = self._bbox_extractor.extract(
            heatmap,
            labeled_image.class_index,
            allow_fallback=self._config.allow_fallback,
        )
        if box is None or box.width <= 0.0 or box.height <= 0.0:
            self._stats.status_counts[BboxExtractionStatus.BELOW_MIN_AREA.value] += 1
            return

        self._write_label(label_path, box)
        self._write_image(image_out_path, labeled_image.path, resized_rgb)
        self._maybe_write_preview(output_stem, resized_rgb, heatmap, box, labeled_image)

        self._stats.processed += 1
        self._stats.status_counts[box.status.value] += 1
        self._stats.per_class[labeled_image.class_name] += 1

    @staticmethod
    def _build_output_stem(labeled_image: LabeledImage) -> str:
        digest = abs(hash(str(labeled_image.path.resolve()))) % (10**10)
        safe_name = labeled_image.path.stem.replace(" ", "_")
        return f"{labeled_image.class_index:02d}_{safe_name}_{digest}"

    @staticmethod
    def _load_and_preprocess(path: Path) -> Optional[tuple[np.ndarray, np.ndarray]]:
        image_bgr = cv2.imread(str(path), cv2.IMREAD_COLOR)
        if image_bgr is None:
            return None

        image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
        resized_rgb = cv2.resize(image_rgb, _TARGET_SIZE, interpolation=cv2.INTER_AREA)
        model_batch = np.expand_dims(resized_rgb.astype(np.float32), axis=0)

        from tensorflow.keras.applications.efficientnet import preprocess_input  # noqa: PLC0415

        model_batch = preprocess_input(model_batch)
        return resized_rgb, model_batch

    @staticmethod
    def _write_label(label_path: Path, box) -> None:
        label_path.parent.mkdir(parents=True, exist_ok=True)
        label_path.write_text(box.to_yolo_line() + "\n", encoding="utf-8")

    def _write_image(self, image_out_path: Path, source_path: Path, resized_rgb: np.ndarray) -> None:
        image_out_path.parent.mkdir(parents=True, exist_ok=True)
        if image_out_path.exists() or image_out_path.is_symlink():
            image_out_path.unlink()

        if self._config.symlink_images:
            try:
                image_out_path.symlink_to(source_path.resolve())
                return
            except OSError:
                logger.debug("Symlink failed for %s; writing resized JPEG instead.", source_path)

        encoded_ok, buffer = cv2.imencode(
            ".jpg",
            cv2.cvtColor(resized_rgb, cv2.COLOR_RGB2BGR),
            [int(cv2.IMWRITE_JPEG_QUALITY), 92],
        )
        if encoded_ok:
            image_out_path.write_bytes(buffer.tobytes())

    def _maybe_write_preview(
        self,
        output_stem: str,
        resized_rgb: np.ndarray,
        heatmap: np.ndarray,
        box,
        labeled_image: LabeledImage,
    ) -> None:
        if self._preview_written >= self._config.preview_count:
            return

        preview = GradCamBoundingBoxExtractor.draw_preview(resized_rgb, box)
        heatmap_color = self._heatmap_overlay(resized_rgb, heatmap)
        combined = np.hstack([preview, heatmap_color])

        preview_path = self._config.output_dir / "previews" / f"{output_stem}.jpg"
        cv2.imwrite(
            str(preview_path),
            cv2.cvtColor(combined, cv2.COLOR_RGB2BGR),
        )
        meta_path = preview_path.with_suffix(".json")
        meta_path.write_text(
            json.dumps(
                {
                    "source": str(labeled_image.path),
                    "split": labeled_image.split,
                    "class_index": labeled_image.class_index,
                    "class_name": labeled_image.class_name,
                    "box_status": box.status.value,
                    "yolo": box.to_yolo_line(),
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        self._preview_written += 1

    @staticmethod
    def _heatmap_overlay(image_rgb: np.ndarray, heatmap: np.ndarray) -> np.ndarray:
        height, width = image_rgb.shape[:2]
        normalized = np.asarray(heatmap, dtype=np.float32)
        if normalized.shape != (height, width):
            normalized = cv2.resize(normalized, (width, height), interpolation=cv2.INTER_CUBIC)
        max_value = float(normalized.max())
        if max_value > 0.0:
            normalized = normalized / max_value
        heatmap_uint8 = np.uint8(255 * np.clip(normalized, 0.0, 1.0))
        colored_bgr = cv2.applyColorMap(heatmap_uint8, cv2.COLORMAP_JET)
        colored_rgb = cv2.cvtColor(colored_bgr, cv2.COLOR_BGR2RGB)
        return cv2.addWeighted(image_rgb, 0.55, colored_rgb, 0.45, 0)

    def _write_manifest(self) -> None:
        manifest = {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "source": self._config.source,
            "split": self._config.split,
            "label_preset": self._config.label_preset,
            "compute_device": "cpu" if self._config.use_cpu else "gpu",
            "bbox_params": {
                "threshold_fraction": self._config.threshold_fraction,
                "min_area_fraction": self._config.min_area_fraction,
                "padding_fraction": self._config.padding_fraction,
                "fallback_box_fraction": self._config.fallback_box_fraction,
                "max_box_side_fraction": self._config.max_box_side_fraction,
                "max_box_area_fraction": self._config.max_box_area_fraction,
                "shrink_mask_iterations": self._config.shrink_mask_iterations,
            },
            "weights": self._service.weights_path,
            "output_dir": str(self._config.output_dir.resolve()),
            "class_names": list(SKIN_CLASS_LABELS),
            "stats": {
                "processed": self._stats.processed,
                "skipped_existing": self._stats.skipped_existing,
                "decode_failures": self._stats.decode_failures,
                "status_counts": dict(self._stats.status_counts),
                "per_class": dict(self._stats.per_class),
                "previews_written": self._preview_written,
            },
            "notes": (
                "Pseudo boxes are derived from Grad-CAM for the ground-truth class folder. "
                "Review previews/ before YOLO training."
            ),
        }
        manifest_path = self._config.output_dir / "manifest.json"
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def _raw_folder_for_class_dir(class_dir_name: str) -> Optional[str]:
    folders = RAW_CLASS_FOLDERS.get(class_dir_name)
    if not folders:
        return None
    return folders[0]


def _configure_compute_device(use_cpu: bool) -> None:
    """Must run before TensorFlow is first imported."""
    if use_cpu:
        os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
        logging.getLogger(__name__).info(
            "Running on CPU (--cpu). Slower but avoids CuDNN/GPU runtime mismatches."
        )


def _apply_tight_preset(args: argparse.Namespace) -> None:
    """Override bbox settings for smaller, off-center pseudo-labels."""
    args.label_preset = "tight"
    args.threshold_fraction = 0.42
    args.min_area_fraction = 0.004
    args.padding_fraction = 0.02
    args.fallback_box_fraction = 0.32
    args.max_box_side_fraction = 0.50
    args.max_box_area_fraction = 0.28
    args.shrink_mask_iterations = 1
    if args.output_dir == _BACKEND_DIR / "dataset" / "yolo_pseudo":
        args.output_dir = _BACKEND_DIR / "dataset" / "yolo_pseudo_tight"


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Export Grad-CAM pseudo YOLO labels for AR-DermX triage classes.",
    )
    parser.add_argument(
        "--source",
        choices=("final_split", "raw"),
        default="final_split",
        help="Image root: existing train/val/test folders or raw DermNet folders.",
    )
    parser.add_argument(
        "--split",
        choices=("train", "val", "test", "all"),
        default="test",
        help="Which split folders to process.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=_BACKEND_DIR / "dataset" / "yolo_pseudo",
        help="YOLO dataset output directory.",
    )
    parser.add_argument(
        "--max-per-class",
        type=int,
        default=None,
        help="Limit images per class per split (useful for smoke tests).",
    )
    parser.add_argument(
        "--preview-count",
        type=int,
        default=30,
        help="Number of side-by-side preview images to write under previews/.",
    )
    parser.add_argument(
        "--tight",
        action="store_true",
        help=(
            "Use tighter Grad-CAM boxes (higher threshold, less padding, size caps). "
            "Defaults output to dataset/yolo_pseudo_tight."
        ),
    )
    parser.add_argument(
        "--padding",
        type=float,
        default=0.06,
        dest="padding_fraction",
        help="Padding added around the heatmap contour as a fraction of box size.",
    )
    parser.add_argument(
        "--fallback-box",
        type=float,
        default=0.72,
        dest="fallback_box_fraction",
        help="Center fallback box side length when heatmap is empty (normalized).",
    )
    parser.add_argument(
        "--max-box-side",
        type=float,
        default=1.0,
        dest="max_box_side_fraction",
        help="Maximum normalized width/height for any pseudo box (1.0 = no cap).",
    )
    parser.add_argument(
        "--max-box-area",
        type=float,
        default=1.0,
        dest="max_box_area_fraction",
        help="Maximum normalized box area (1.0 = no cap).",
    )
    parser.add_argument(
        "--shrink-mask",
        type=int,
        default=0,
        dest="shrink_mask_iterations",
        help="Erosion iterations applied to the heatmap mask before boxing.",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.25,
        dest="threshold_fraction",
        help="Grad-CAM activation threshold as a fraction of the peak.",
    )
    parser.add_argument(
        "--min-area",
        type=float,
        default=0.01,
        dest="min_area_fraction",
        help="Minimum box area as a fraction of the image (else fallback).",
    )
    parser.add_argument(
        "--no-fallback",
        action="store_true",
        help="Skip images when Grad-CAM does not produce a valid contour.",
    )
    parser.add_argument(
        "--copy-images",
        action="store_true",
        help="Write 224x224 JPEGs instead of symlinks to source files.",
    )
    parser.add_argument(
        "--no-resume",
        action="store_true",
        help="Reprocess images even when label files already exist.",
    )
    parser.add_argument(
        "--cpu",
        action="store_true",
        help="Force TensorFlow on CPU (use when CuDNN/GPU errors occur on HPC nodes).",
    )
    parser.add_argument("--seed", type=int, default=1337)
    parser.add_argument("-v", "--verbose", action="store_true")
    return parser


def main(argv: Optional[Iterable[str]] = None) -> int:
    parser = _build_arg_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )

    _configure_compute_device(args.cpu)

    if args.source == "raw" and args.split == "all":
        logger.warning("Raw source has no built-in splits; exporting into train/ only.")

    if not hasattr(args, "label_preset"):
        args.label_preset = "default"
    if args.tight:
        _apply_tight_preset(args)

    config = PseudoLabelJobConfig(
        source=args.source,
        split=args.split,
        output_dir=args.output_dir,
        label_preset=args.label_preset,
        max_per_class=args.max_per_class,
        preview_count=args.preview_count,
        threshold_fraction=args.threshold_fraction,
        min_area_fraction=args.min_area_fraction,
        padding_fraction=args.padding_fraction,
        fallback_box_fraction=args.fallback_box_fraction,
        max_box_side_fraction=args.max_box_side_fraction,
        max_box_area_fraction=args.max_box_area_fraction,
        shrink_mask_iterations=args.shrink_mask_iterations,
        allow_fallback=not args.no_fallback,
        symlink_images=not args.copy_images,
        use_cpu=args.cpu,
        seed=args.seed,
        resume=not args.no_resume,
    )

    exporter = PseudoLabelYoloExporter(config)
    stats = exporter.run()
    print(json.dumps({"processed": stats.processed, "output_dir": str(config.output_dir)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
