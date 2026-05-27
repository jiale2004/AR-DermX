"""Full training job (weights + history) invoked by start_process."""

from __future__ import annotations

import logging
from pathlib import Path

from config import ACTIVE_TRAINING_HPARAMS_PATH, HISTORY_PATH, WEIGHTS_PATH
from training_hparams import TrainingHyperparams
from training_runner import run_training

logger = logging.getLogger(__name__)


def run_training_job(*, fresh: bool = False, hparams_path: Path | None = None) -> bool:
    if fresh and WEIGHTS_PATH.exists():
        WEIGHTS_PATH.unlink()
        logger.info("Removed existing weights: %s", WEIGHTS_PATH)

    hparams = TrainingHyperparams.load_for_training(hparams_path)
    logger.info(
        "Training with hyperparameters: batch_size=%s mixup_alpha=%s warmup_epochs=%s "
        "best_lr=%s fine_tune_lr=%s phase2_epochs=%s phase3_epochs=%s "
        "unfreeze_top_n=%s dense_units=%s lr_schedule=%s focal_loss=%s weak_class_weight_multiplier=%s",
        hparams.batch_size,
        hparams.mixup_alpha,
        hparams.warmup_epochs,
        hparams.best_lr,
        hparams.fine_tune_lr,
        hparams.phase2_epochs,
        hparams.phase3_epochs,
        hparams.unfreeze_top_n,
        hparams.dense_units,
        hparams.lr_schedule,
        hparams.focal_loss_enabled,
        hparams.weak_class_weight_multiplier,
    )

    ok, _, _ = run_training(hparams, WEIGHTS_PATH, history_path=HISTORY_PATH)
    if ok:
        hparams.save_json(ACTIVE_TRAINING_HPARAMS_PATH)
        logger.info("Saved active training hyperparameters to %s", ACTIVE_TRAINING_HPARAMS_PATH)
    return ok
