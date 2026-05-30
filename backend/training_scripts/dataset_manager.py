import logging
import random
import re
import shutil
from pathlib import Path
from typing import cast

import numpy as np
import tensorflow as tf
from PIL import ImageFile
from sklearn.utils.class_weight import compute_class_weight
from tensorflow.keras.applications import efficientnet  # type: ignore[reportMissingImports]
from tensorflow.keras.preprocessing.image import ImageDataGenerator  # type: ignore[reportMissingImports]

from config import (
    BATCH_SIZE,
    CLASS_RAW_FOLDERS,
    FINAL_DIR,
    IMG_SHAPE,
    NUM_CLASSES,
    RAW_DIR,
    SAMPLING_SEED,
    TRAINING_SEED,
    TEST_DIR,
    TRAIN_DIR,
    VAL_DIR,
)
from seed_manager import TrainingSeedManager

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
preprocess_input = efficientnet.preprocess_input
# Tolerate slightly truncated JPEGs during training; does not fix non-image files.
ImageFile.LOAD_TRUNCATED_IMAGES = True

_IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"}


def _is_valid_image(path: Path) -> bool:
    """Return True if PIL can decode the file as an image."""
    try:
        from PIL import Image

        with Image.open(path) as img:
            img.load()
        return True
    except Exception:
        return False


def _sanitize_prefix(name: str) -> str:
    """Short filesystem-safe token derived from a raw folder name."""
    collapsed = "_".join(name.split())
    safe = re.sub(r"[^0-9a-zA-Z]+", "_", collapsed)
    return (safe or "src")[:48]


def _resolve_raw_folder(raw_root: Path, expected_name: str) -> Path | None:
    """
    Match a subdirectory of raw_root by name, case-insensitive.
    Falls back to whitespace-normalized equality (handles double spaces vs single).
    """
    normalized = " ".join(expected_name.split())
    for child in raw_root.iterdir():
        if not child.is_dir():
            continue
        if child.name.lower() == expected_name.lower():
            return child
        if " ".join(child.name.split()).lower() == normalized.lower():
            return child
    return None


def _unique_destination_file(dest_dir: Path, prefix: str, source_file: Path) -> Path:
    base = f"{prefix}__{source_file.name}"
    candidate = dest_dir / base
    if not candidate.exists():
        return candidate
    stem = source_file.stem
    suffix = source_file.suffix
    n = 1
    while True:
        candidate = dest_dir / f"{prefix}__{stem}_{n}{suffix}"
        if not candidate.exists():
            return candidate
        n += 1


def _collect_image_paths(source: Path, *, validate: bool = True) -> list[Path]:
    paths = [
        path
        for path in source.rglob("*")
        if path.is_file() and path.suffix.lower() in _IMAGE_SUFFIXES
    ]
    if validate:
        valid_paths = [path for path in paths if _is_valid_image(path)]
        skipped = len(paths) - len(valid_paths)
        if skipped:
            logger.warning(
                "Skipped %s invalid or unreadable images under %s.",
                skipped,
                source,
            )
        paths = valid_paths
    return sorted(paths)


def _copy_selected_images(selected: list[Path], dest_dir: Path, prefix: str) -> int:
    copied = 0
    for path in selected:
        target = _unique_destination_file(dest_dir, prefix, path)
        shutil.copy2(path, target)
        copied += 1
    return copied


def _partition_paths(paths: list[Path], *, seed: int) -> tuple[list[Path], list[Path], list[Path]]:
    shuffled = list(paths)
    random.Random(seed).shuffle(shuffled)
    total = len(shuffled)
    train_end = int(total * 0.7)
    val_end = train_end + int(total * 0.2)
    return shuffled[:train_end], shuffled[train_end:val_end], shuffled[val_end:]


class DatasetManager:
    """Data preparation and Keras generator factory."""

    # Train-only augmentation tuned for lesion invariance (orientation, scale, lighting).
    _TRAIN_BRIGHTNESS_RANGE = (0.85, 1.15)
    _TRAIN_ZOOM_RANGE = 0.18
    _TRAIN_CONTRAST_RANGE = (0.88, 1.12)

    @staticmethod
    def _train_preprocessing_function(image: np.ndarray) -> np.ndarray:
        """Random contrast on augmented RGB in [0, 255], then EfficientNet preprocess."""
        x = tf.constant(np.asarray(image, dtype=np.float32), dtype=tf.float32)
        x = cast(tf.Tensor, tf.clip_by_value(x, 0.0, 255.0))
        x = tf.divide(x, 255.0)
        lo, hi = DatasetManager._TRAIN_CONTRAST_RANGE
        x = tf.image.random_contrast(x, lower=lo, upper=hi)
        x = tf.multiply(cast(tf.Tensor, tf.clip_by_value(x, 0.0, 1.0)), 255.0)
        return preprocess_input(x.numpy())

    @staticmethod
    def clean_directory(path: Path) -> None:
        if path.exists():
            logger.info(f"Cleaning old directory: {path}")
            shutil.rmtree(path)

    @staticmethod
    def prune_invalid_images(root: Path, *, progress_every: int = 5000) -> int:
        """Delete files under root that have image extensions but cannot be decoded."""
        removed = 0
        if not root.exists():
            return removed
        candidates = [
            path
            for path in root.rglob("*")
            if path.is_file() and path.suffix.lower() in _IMAGE_SUFFIXES
        ]
        total = len(candidates)
        logger.info("Scanning %s candidate image(s) under %s...", total, root)
        for index, path in enumerate(candidates, start=1):
            if index % progress_every == 0 or index == total:
                logger.info("Prune progress %s/%s (%s removed so far).", index, total, removed)
            if _is_valid_image(path):
                continue
            logger.warning("Removing invalid image: %s", path)
            path.unlink(missing_ok=True)
            removed += 1
        return removed

    @staticmethod
    def prune_invalid_images_in_splits() -> int:
        """Remove corrupt images from train/val/test splits before training."""
        removed = 0
        for split_dir in (TRAIN_DIR, VAL_DIR, TEST_DIR):
            removed += DatasetManager.prune_invalid_images(split_dir)
        if removed:
            logger.warning(
                "Removed %s invalid image(s) from %s splits.",
                removed,
                FINAL_DIR,
            )
        return removed

    @staticmethod
    def filter_raw_data() -> bool:
        logger.info(
            "--- Step 1: Validating Raw Data Layout (all image files per class; validation deferred) ---"
        )
        if not RAW_DIR.exists():
            logger.error(f"Raw data not found at: {RAW_DIR}")
            return False

        total_images = 0
        for target_name, raw_names in CLASS_RAW_FOLDERS.items():
            class_total = 0
            for raw_name in raw_names:
                src = _resolve_raw_folder(RAW_DIR, raw_name)
                if src is None:
                    logger.error(
                        "Raw folder %r not found under %s (class %s).",
                        raw_name,
                        RAW_DIR,
                        target_name,
                    )
                    return False
                available_paths = _collect_image_paths(src, validate=False)
                class_total += len(available_paths)
                logger.info(
                    "Class %s: found %s image files in %r.",
                    target_name,
                    len(available_paths),
                    raw_name,
                )

            if class_total == 0:
                logger.error(
                    "Class %s: no valid images found after filtering.",
                    target_name,
                )
                return False

            total_images += class_total
            logger.info("Class %s: %s images total.", target_name, class_total)

        logger.info(
            "Step 1 complete: %s images across %s classes.",
            total_images,
            len(CLASS_RAW_FOLDERS),
        )
        return True

    @staticmethod
    def split_dataset() -> None:
        logger.info("--- Step 2: Direct Raw Split (70/20/10) ---")
        if not RAW_DIR.exists():
            logger.error("Raw data missing. Filter step failed.")
            return
        DatasetManager.clean_directory(FINAL_DIR)
        totals = {"train": 0, "val": 0, "test": 0}

        for class_index, (target_name, raw_names) in enumerate(CLASS_RAW_FOLDERS.items(), start=1):
            selected_paths: list[Path] = []
            prefixes: dict[Path, str] = {}
            for raw_name in raw_names:
                src = _resolve_raw_folder(RAW_DIR, raw_name)
                if src is None:
                    logger.error(
                        "Raw folder %r not found under %s (class %s).",
                        raw_name,
                        RAW_DIR,
                        target_name,
                    )
                    return
                source_paths = _collect_image_paths(src, validate=True)
                selected_paths.extend(source_paths)
                prefix = _sanitize_prefix(src.name)
                prefixes.update({path: prefix for path in source_paths})

            train_paths, val_paths, test_paths = _partition_paths(
                selected_paths,
                seed=SAMPLING_SEED + class_index,
            )
            for split_name, paths in (
                ("train", train_paths),
                ("val", val_paths),
                ("test", test_paths),
            ):
                dest = FINAL_DIR / split_name / target_name
                dest.mkdir(parents=True, exist_ok=True)
                copied = 0
                by_prefix: dict[str, list[Path]] = {}
                for path in paths:
                    by_prefix.setdefault(prefixes[path], []).append(path)
                for prefix, prefixed_paths in by_prefix.items():
                    copied += _copy_selected_images(prefixed_paths, dest, prefix)
                totals[split_name] += len(paths)
                logger.info(
                    "Class %s %s: copied %s files.",
                    target_name,
                    split_name,
                    copied,
                )

        logger.info(
            "Split totals: train=%s val=%s test=%s.",
            totals["train"],
            totals["val"],
            totals["test"],
        )
        logger.info(f"Step 2 Complete. Data ready at: {FINAL_DIR}")

    @staticmethod
    def get_data_generators(
        *,
        batch_size: int | None = None,
        rotation_range: float = 180.0,
        vertical_flip: bool = True,
    ):
        if not TRAIN_DIR.exists():
            raise FileNotFoundError(f"Train directory missing: {TRAIN_DIR}")
        if not VAL_DIR.exists():
            raise FileNotFoundError(f"Val directory missing: {VAL_DIR}")

        effective_batch_size = int(batch_size) if batch_size is not None else BATCH_SIZE
        seed = TrainingSeedManager.current_seed(TRAINING_SEED)

        train_datagen = ImageDataGenerator(
            preprocessing_function=DatasetManager._train_preprocessing_function,
            rotation_range=float(rotation_range),
            width_shift_range=0.12,
            height_shift_range=0.12,
            shear_range=0.1,
            zoom_range=DatasetManager._TRAIN_ZOOM_RANGE,
            horizontal_flip=True,
            vertical_flip=vertical_flip,
            brightness_range=list(DatasetManager._TRAIN_BRIGHTNESS_RANGE),
            fill_mode="nearest",
        )
        val_datagen = ImageDataGenerator(preprocessing_function=preprocess_input)

        train_gen = train_datagen.flow_from_directory(
            TRAIN_DIR,
            target_size=IMG_SHAPE[:2],
            batch_size=effective_batch_size,
            class_mode="categorical",
            seed=seed,
        )
        val_gen = val_datagen.flow_from_directory(
            VAL_DIR,
            target_size=IMG_SHAPE[:2],
            batch_size=effective_batch_size,
            class_mode="categorical",
            shuffle=False,
            seed=seed,
        )
        expected_classes = tuple(CLASS_RAW_FOLDERS.keys())
        train_classes = tuple(train_gen.class_indices.keys())
        val_classes = tuple(val_gen.class_indices.keys())
        if len(train_classes) != NUM_CLASSES or train_classes != expected_classes:
            raise RuntimeError(
                "Train split class layout does not match current config. "
                f"Expected {NUM_CLASSES} classes {expected_classes!r}, got {len(train_classes)} "
                f"classes {train_classes!r}. Rebuild final_split after changing classes."
            )
        if val_classes != expected_classes:
            raise RuntimeError(
                "Validation split class layout does not match current config. "
                f"Expected {expected_classes!r}, got {val_classes!r}. "
                "Rebuild final_split after changing classes."
            )
        return train_gen, val_gen

    @staticmethod
    def get_class_weights(generator):
        labels = generator.classes
        class_weights = compute_class_weight(
            class_weight="balanced",
            classes=np.unique(labels),
            y=labels,
        )
        return dict(enumerate(class_weights))
