import logging
import shutil
from pathlib import Path

import numpy as np
import splitfolders  # type: ignore[reportMissingImports]
from sklearn.utils.class_weight import compute_class_weight
from tensorflow.keras.applications import efficientnet  # type: ignore[reportMissingImports]
from tensorflow.keras.preprocessing.image import ImageDataGenerator  # type: ignore[reportMissingImports]

from config import (
    BATCH_SIZE,
    FINAL_DIR,
    FOLDER_MAPPING,
    IMG_SHAPE,
    INTERMEDIATE_DIR,
    RAW_DIR,
    TRAIN_DIR,
    VAL_DIR,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
preprocess_input = efficientnet.preprocess_input


class DatasetManager:
    """Data preparation and Keras generator factory."""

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

        copied_count = 0
        for target_name, long_name in FOLDER_MAPPING.items():
            found = False
            for folder in RAW_DIR.iterdir():
                if folder.name.lower() == long_name.lower():
                    dest = INTERMEDIATE_DIR / target_name
                    shutil.copytree(folder, dest)
                    logger.info(f"Class '{target_name}': Found and copied.")
                    copied_count += 1
                    found = True
                    break
            if not found:
                logger.warning(f"Class '{target_name}': NOT FOUND in raw dataset.")

        logger.info(f"Step 1 Complete. Copied {copied_count}/{len(FOLDER_MAPPING)} classes.")
        return copied_count > 0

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
            preprocessing_function=preprocess_input,
            rotation_range=20,
            width_shift_range=0.12,
            height_shift_range=0.12,
            shear_range=0.1,
            zoom_range=0.15,
            horizontal_flip=True,
            brightness_range=[0.9, 1.1],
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
