import hashlib
import logging
import random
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
    DATA_LOADER_MAX_QUEUE_SIZE,
    DATA_LOADER_USE_MULTIPROCESSING,
    DATA_LOADER_WORKERS,
    FINAL_DIR,
    IMG_SHAPE,
    IMAGES_PER_CLASS,
    INTERMEDIATE_DIR,
    RAW_DIR,
    SAMPLING_SEED,
    TEST_DIR,
    TRAIN_DIR,
    VAL_DIR,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
preprocess_input = efficientnet.preprocess_input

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


def _allocate_source_quotas(n_sources: int, total: int) -> list[int]:
    if n_sources <= 0:
        raise ValueError("n_sources must be positive")
    base = total // n_sources
    remainder = total % n_sources
    return [base + (1 if index < remainder else 0) for index in range(n_sources)]


def _rng_for_source(class_name: str, source_index: int, base_seed: int) -> random.Random:
    digest = hashlib.sha256(f"{base_seed}:{class_name}:{source_index}".encode()).hexdigest()
    seed = int(digest[:16], 16) % (2**32)
    return random.Random(seed)


def _sample_paths(paths: list[Path], count: int, rng: random.Random) -> list[Path]:
    if count > len(paths):
        raise ValueError(f"Requested {count} samples but only {len(paths)} paths available.")
    if count == len(paths):
        return list(paths)
    return rng.sample(paths, count)


def _copy_selected_images(selected: list[Path], dest_dir: Path, prefix: str) -> int:
    copied = 0
    for path in selected:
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
    def prune_invalid_images(root: Path) -> int:
        """Delete files under root that have image extensions but cannot be decoded."""
        removed = 0
        if not root.exists():
            return removed
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix.lower() not in _IMAGE_SUFFIXES:
                continue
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
            "--- Step 1: Filtering Raw Data (%s images per class) ---",
            IMAGES_PER_CLASS,
        )
        if not RAW_DIR.exists():
            logger.error(f"Raw data not found at: {RAW_DIR}")
            return False

        DatasetManager.clean_directory(INTERMEDIATE_DIR)
        INTERMEDIATE_DIR.mkdir(parents=True)

        total_images = 0
        for target_name, raw_names in CLASS_RAW_FOLDERS.items():
            dest = INTERMEDIATE_DIR / target_name
            dest.mkdir(parents=True, exist_ok=True)

            resolved_sources: list[tuple[str, Path, str]] = []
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
                resolved_sources.append((raw_name, src, _sanitize_prefix(src.name)))

            quotas = _allocate_source_quotas(len(resolved_sources), IMAGES_PER_CLASS)
            class_total = 0
            for source_index, (raw_name, src, prefix) in enumerate(resolved_sources):
                quota = quotas[source_index]
                available_paths = _collect_image_paths(src)
                available_count = len(available_paths)
                if available_count < quota:
                    logger.error(
                        "Class %s source %r has %s valid images but requires %s.",
                        target_name,
                        raw_name,
                        available_count,
                        quota,
                    )
                    return False

                rng = _rng_for_source(target_name, source_index, SAMPLING_SEED)
                selected = _sample_paths(available_paths, quota, rng)
                copied = _copy_selected_images(selected, dest, prefix)
                class_total += copied
                logger.info(
                    "Class %s: sampled %s/%s from %r (quota %s).",
                    target_name,
                    copied,
                    available_count,
                    raw_name,
                    quota,
                )

            if class_total != IMAGES_PER_CLASS:
                logger.error(
                    "Class %s: expected %s images after sampling, got %s.",
                    target_name,
                    IMAGES_PER_CLASS,
                    class_total,
                )
                return False

            total_images += class_total
            logger.info("Class %s: %s images total.", target_name, class_total)

        logger.info(
            "Step 1 complete: %s images across %s classes (%s per class).",
            total_images,
            len(CLASS_RAW_FOLDERS),
            IMAGES_PER_CLASS,
        )
        return True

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
            seed=SAMPLING_SEED,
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
            workers=DATA_LOADER_WORKERS,
            use_multiprocessing=DATA_LOADER_USE_MULTIPROCESSING,
            max_queue_size=DATA_LOADER_MAX_QUEUE_SIZE,
        )
        val_gen = val_datagen.flow_from_directory(
            VAL_DIR,
            target_size=IMG_SHAPE[:2],
            batch_size=BATCH_SIZE,
            class_mode="categorical",
            shuffle=False,
            workers=DATA_LOADER_WORKERS,
            use_multiprocessing=DATA_LOADER_USE_MULTIPROCESSING,
            max_queue_size=DATA_LOADER_MAX_QUEUE_SIZE,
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
