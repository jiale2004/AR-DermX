import logging
import re
import shutil
from pathlib import Path

import numpy as np
import tensorflow as tf
import splitfolders  # type: ignore[reportMissingImports]
from sklearn.utils.class_weight import compute_class_weight
from tensorflow.keras.applications import efficientnet  # type: ignore[reportMissingImports]
from tensorflow.keras.preprocessing.image import ImageDataGenerator  # type: ignore[reportMissingImports]

from config import (
    BATCH_SIZE,
    CLASS_RAW_FOLDERS,
    FINAL_DIR,
    IMG_SHAPE,
    INTERMEDIATE_DIR,
    RAW_DIR,
    TRAIN_DIR,
    VAL_DIR,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
preprocess_input = efficientnet.preprocess_input

_IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"}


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


def _copy_tree_images(source: Path, dest_dir: Path, prefix: str) -> int:
    copied = 0
    for path in source.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() not in _IMAGE_SUFFIXES:
            continue
        target = _unique_destination_file(dest_dir, prefix, path)
        shutil.copy2(path, target)
        copied += 1
    return copied


class DatasetManager:
    """Data preparation and Keras generator factory."""

    # Train-only augmentation tuned for lesion invariance (orientation, scale, lighting).
    _TRAIN_BRIGHTNESS_RANGE = (0.85, 1.15)
    _TRAIN_ZOOM_RANGE = 0.18
    _TRAIN_CONTRAST_RANGE = (0.88, 1.12)

    @staticmethod
    def _train_preprocessing_function(image: np.ndarray) -> np.ndarray:
        """Random contrast on augmented RGB in [0, 255], then EfficientNet preprocess."""
        x = tf.convert_to_tensor(np.asarray(image, dtype=np.float32))
        x = tf.clip_by_value(x, 0.0, 255.0)
        x = x / 255.0
        lo, hi = DatasetManager._TRAIN_CONTRAST_RANGE
        x = tf.image.random_contrast(x, lower=lo, upper=hi)
        x = tf.clip_by_value(x, 0.0, 1.0) * 255.0
        return preprocess_input(x.numpy())

    @staticmethod
    def clean_directory(path: Path) -> None:
        if path.exists():
            logger.info(f"Cleaning old directory: {path}")
            shutil.rmtree(path)

    @staticmethod
    def filter_raw_data() -> bool:
        logger.info("--- Step 1: Filtering Raw Data ---")
        if not RAW_DIR.exists():
            logger.error(f"Raw data not found at: {RAW_DIR}")
            return False

        DatasetManager.clean_directory(INTERMEDIATE_DIR)
        INTERMEDIATE_DIR.mkdir(parents=True)

        total_images = 0
        classes_with_images = 0
        for target_name, raw_names in CLASS_RAW_FOLDERS.items():
            dest = INTERMEDIATE_DIR / target_name
            dest.mkdir(parents=True, exist_ok=True)
            class_total = 0
            for raw_name in raw_names:
                src = _resolve_raw_folder(RAW_DIR, raw_name)
                if src is None:
                    logger.warning(
                        "Raw folder %r not found under %s (class %s).",
                        raw_name,
                        RAW_DIR,
                        target_name,
                    )
                    continue
                prefix = _sanitize_prefix(src.name)
                n = _copy_tree_images(src, dest, prefix)
                logger.info("Copied %s images from %r -> %s", n, src.name, target_name)
                class_total += n
            if class_total > 0:
                classes_with_images += 1
            total_images += class_total
            logger.info("Class %s: %s images total.", target_name, class_total)

        logger.info(
            "Step 1 complete: %s images across %s/%s non-empty classes.",
            total_images,
            classes_with_images,
            len(CLASS_RAW_FOLDERS),
        )
        return total_images > 0

    @staticmethod
    def split_dataset() -> None:
        logger.info("--- Step 2: Splitting Data (70/20/10) ---")
        if not INTERMEDIATE_DIR.exists():
            logger.error("Intermediate data missing. Filter step failed.")
            return
        DatasetManager.clean_directory(FINAL_DIR)
        splitfolders.ratio(
            INTERMEDIATE_DIR,
            output=str(FINAL_DIR),
            seed=1337,
            ratio=(0.7, 0.2, 0.1),
            group_prefix=None,
            move=False,
        )
        logger.info(f"Step 2 Complete. Data ready at: {FINAL_DIR}")

    @staticmethod
    def get_data_generators():
        if not TRAIN_DIR.exists():
            raise FileNotFoundError(f"Train directory missing: {TRAIN_DIR}")
        if not VAL_DIR.exists():
            raise FileNotFoundError(f"Val directory missing: {VAL_DIR}")

        train_datagen = ImageDataGenerator(
            preprocessing_function=DatasetManager._train_preprocessing_function,
            rotation_range=180,
            width_shift_range=0.12,
            height_shift_range=0.12,
            shear_range=0.1,
            zoom_range=DatasetManager._TRAIN_ZOOM_RANGE,
            horizontal_flip=True,
            vertical_flip=True,
            brightness_range=list(DatasetManager._TRAIN_BRIGHTNESS_RANGE),
            fill_mode="nearest",
        )
        val_datagen = ImageDataGenerator(preprocessing_function=preprocess_input)

        train_gen = train_datagen.flow_from_directory(
            TRAIN_DIR,
            target_size=IMG_SHAPE[:2],
            batch_size=BATCH_SIZE,
            class_mode="categorical",
        )
        val_gen = val_datagen.flow_from_directory(
            VAL_DIR,
            target_size=IMG_SHAPE[:2],
            batch_size=BATCH_SIZE,
            class_mode="categorical",
            shuffle=False,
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
