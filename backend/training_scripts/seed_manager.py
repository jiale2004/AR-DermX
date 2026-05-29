"""Central seed setup for reproducible training experiments."""

from __future__ import annotations

import logging
import os
import random

import numpy as np
import tensorflow as tf  # type: ignore[reportMissingImports]

logger = logging.getLogger(__name__)


class TrainingSeedManager:
    """Applies the same seed across Python, NumPy, and TensorFlow/Keras."""

    _current_seed: int | None = None

    @staticmethod
    def set_global_seed(seed: int, *, deterministic_ops: bool = False) -> None:
        os.environ["PYTHONHASHSEED"] = str(seed)
        if deterministic_ops:
            os.environ["TF_DETERMINISTIC_OPS"] = "1"

        random.seed(seed)
        np.random.seed(seed)
        tf.random.set_seed(seed)
        TrainingSeedManager._current_seed = seed

        if deterministic_ops:
            try:
                tf.config.experimental.enable_op_determinism()
            except Exception as exc:
                logger.warning("TensorFlow op determinism could not be enabled: %s", exc)

        logger.info("Global training seed set to %s.", seed)

    @staticmethod
    def current_seed(default: int) -> int:
        return TrainingSeedManager._current_seed or default
