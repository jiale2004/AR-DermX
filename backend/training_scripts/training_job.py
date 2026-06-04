"""Full training job (weights + history) invoked by start_process."""

from __future__ import annotations

import logging
from pathlib import Path

from config import (
    ACTIVE_TRAINING_HPARAMS_PATH,
    NUM_CLASSES,
    SAMPLING_SEED,
    TRAINING_MANIFEST_PATH,
    TRAINING_SEED,
)
from run_artifacts import RunArtifacts
from run_manifest import TrainingRunManifest
from seed_manager import TrainingSeedManager
from training_hparams import TrainingHyperparams
from training_runner import run_training

logger = logging.getLogger(__name__)


def run_training_job(
    artifacts: RunArtifacts,
    *,
    fresh: bool = False,
    hparams_path: Path | None = None,
    training_seed: int = TRAINING_SEED,
    deterministic_ops: bool = False,
) -> bool:
    if fresh and artifacts.weights_path.exists():
        artifacts.weights_path.unlink()
        logger.info("Removed existing weights: %s", artifacts.weights_path)

    hparams = TrainingHyperparams.load_for_training(hparams_path)
    resolved_seed = TrainingSeedManager.current_seed(training_seed)
    hparams_source = str(hparams_path.resolve()) if hparams_path else "defaults/optuna/active"
    logger.info(
        "Run %s: weights=%s (%s) history=%s (%s)",
        artifacts.run_id,
        artifacts.weights_file,
        artifacts.weights_path.resolve(),
        artifacts.history_file,
        artifacts.history_path.resolve(),
    )
    logger.info(
        "Reproducibility: training_seed=%s sampling_seed=%s deterministic_ops=%s hparams=%s",
        resolved_seed,
        SAMPLING_SEED,
        deterministic_ops,
        hparams_source,
    )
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

    ok, _, _ = run_training(
        hparams,
        artifacts.weights_path,
        history_path=artifacts.history_path,
    )
    if ok:
        hparams.save_json(ACTIVE_TRAINING_HPARAMS_PATH)
        logger.info("Saved active training hyperparameters to %s", ACTIVE_TRAINING_HPARAMS_PATH)
        TrainingRunManifest(
            run_id=artifacts.run_id,
            training_seed=resolved_seed,
            sampling_seed=SAMPLING_SEED,
            deterministic_ops=deterministic_ops,
            num_classes=NUM_CLASSES,
            hparams_path=hparams_source,
            weights_file=artifacts.weights_file,
            history_file=artifacts.history_file,
        ).save_json(TRAINING_MANIFEST_PATH)
        logger.info("Saved training run manifest to %s", TRAINING_MANIFEST_PATH)
    return ok
