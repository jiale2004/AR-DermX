"""Thin CLI wrapper around DatasetManager so callers can run filter/split standalone."""

import logging

from dataset_manager import DatasetManager

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def filter_raw_data() -> bool:
    return DatasetManager.filter_raw_data()


def split_dataset() -> None:
    DatasetManager.split_dataset()


if __name__ == "__main__":
    logger.info("Starting Data Preparation Pipeline...")
    if filter_raw_data():
        split_dataset()
        logger.info("ALL DONE. You can now run 'train.py'.")
    else:
        logger.error("Pipeline failed during filtering.")
