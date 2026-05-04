"""Two-phase EfficientNet training loop (Phase 2 frozen head, Phase 3 partial fine-tune)."""

from __future__ import annotations

import logging
import pickle
from datetime import datetime
from pathlib import Path

import tensorflow as tf  # type: ignore[reportMissingImports]
from tensorflow.keras import callbacks, losses, optimizers  # type: ignore[reportMissingImports]

from dataset_manager import DatasetManager
from model_builder import ModelBuilder
from training_hparams import TrainingHyperparams

logger = logging.getLogger(__name__)

_gpu_memory_growth_configured = False


def configure_training_device() -> None:
    """Enable TensorFlow GPU memory growth once per process (no-op if no GPU)."""
    global _gpu_memory_growth_configured
    if _gpu_memory_growth_configured:
        return
    _gpu_memory_growth_configured = True
    gpus = tf.config.list_physical_devices("GPU")
    if not gpus:
        logger.info("No GPU detected; training on CPU.")
        return
    try:
        for gpu in gpus:
            tf.config.experimental.set_memory_growth(gpu, True)
        logger.info("GPU memory growth enabled (%s device(s)).", len(gpus))
    except RuntimeError as exc:
        logger.warning("GPU configuration skipped: %s", exc)


def merge_histories(*histories: dict | None) -> dict[str, list]:
    merged: dict[str, list] = {}
    for hist in histories:
        if not hist:
            continue
        for key, values in hist.items():
            merged.setdefault(key, []).extend(values)
    return merged


def backup_incompatible_weights(weights_path: Path) -> None:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = weights_path.with_name(f"{weights_path.stem}_incompatible_{ts}.h5")
    weights_path.rename(backup_path)
    logger.warning(
        "Backed up incompatible weights to %s. "
        "A new training run will generate compatible weights.",
        backup_path,
    )


def apply_partial_unfreeze(model, unfreeze_top_n: int) -> None:
    base_model = model.layers[1]
    base_model.trainable = True
    for layer in base_model.layers[:-unfreeze_top_n]:
        layer.trainable = False


def best_val_accuracy(history: dict[str, list]) -> float:
    acc = history.get("val_accuracy") or []
    return float(max(acc)) if acc else 0.0


def run_training(
    hparams: TrainingHyperparams,
    weights_path: Path,
    *,
    history_path: Path | None = None,
    save_history: bool = True,
    tensorflow_verbose: int | str = 1,
) -> tuple[bool, float, dict[str, list]]:
    """Phase 2 (frozen backbone) + Phase 3 (partial fine-tune). Returns (ok, best_val_acc, merged_history)."""
    configure_training_device()
    weights_path.parent.mkdir(exist_ok=True, parents=True)

    train_gen, val_gen = DatasetManager.get_data_generators()
    class_weights = DatasetManager.get_class_weights(train_gen)

    kw = dict(
        dropout_after_gap=hparams.dropout_after_gap,
        dropout_before_softmax=hparams.dropout_before_softmax,
        dense_units=hparams.dense_units,
        l2_reg=hparams.l2_reg,
        label_smoothing=hparams.label_smoothing,
        unfreeze_top_n=hparams.unfreeze_top_n,
    )

    history_phase2 = None
    run_phase2 = not weights_path.exists()
    if not run_phase2:
        logger.info("Existing weights found: %s. Checking compatibility...", weights_path.name)
        probe = ModelBuilder.create_model(hparams.best_lr, trainable=False, **kw)
        try:
            probe.load_weights(str(weights_path))
            logger.info("Existing weights are compatible. Skipping Phase 2.")
        except Exception as exc:
            logger.warning("Existing weights are incompatible: %s", exc)
            backup_incompatible_weights(weights_path)
            run_phase2 = True

    if run_phase2:
        logger.info("PHASE 2: Training classification head (frozen base)")
        model = ModelBuilder.create_model(hparams.best_lr, trainable=False, **kw)
        history_phase2 = model.fit(
            train_gen,
            validation_data=val_gen,
            epochs=hparams.phase2_epochs,
            class_weight=class_weights,
            verbose=tensorflow_verbose,
            callbacks=[
                callbacks.ModelCheckpoint(
                    str(weights_path),
                    monitor="val_accuracy",
                    save_best_only=True,
                    save_weights_only=True,
                ),
                callbacks.ReduceLROnPlateau(
                    monitor="val_loss",
                    patience=hparams.reduce_lr_patience_phase2,
                    factor=0.5,
                    verbose=1,
                ),
            ],
        ).history

    logger.info("PHASE 3: Fine-tuning (unfreeze top base layers)")
    model = ModelBuilder.create_model(hparams.best_lr, trainable=False, **kw)
    try:
        model.load_weights(str(weights_path))
        logger.info("Weights loaded successfully.")
    except Exception as exc:
        logger.error("Failed to load weights from %s: %s", weights_path, exc)
        return False, 0.0, {}

    apply_partial_unfreeze(model, hparams.unfreeze_top_n)

    model.compile(
        optimizer=optimizers.Adam(hparams.fine_tune_lr),
        loss=losses.CategoricalCrossentropy(label_smoothing=hparams.label_smoothing),
        metrics=["accuracy"],
    )

    history_phase3 = model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=hparams.phase3_epochs,
        class_weight=class_weights,
        verbose=tensorflow_verbose,
        callbacks=[
            callbacks.ModelCheckpoint(
                str(weights_path),
                monitor="val_accuracy",
                save_best_only=True,
                save_weights_only=True,
            ),
            callbacks.EarlyStopping(
                monitor="val_loss",
                patience=hparams.early_stopping_patience,
                restore_best_weights=True,
                verbose=1,
            ),
            callbacks.ReduceLROnPlateau(
                monitor="val_loss",
                patience=hparams.reduce_lr_patience_phase3,
                factor=0.2,
                min_lr=1e-7,
                verbose=1,
            ),
        ],
    ).history

    merged = merge_histories(history_phase2, history_phase3)
    best_acc = best_val_accuracy(merged)

    if save_history and history_path and merged:
        history_path.parent.mkdir(parents=True, exist_ok=True)
        with open(history_path, "wb") as f:
            pickle.dump(merged, f)
        logger.info("Training history saved to %s", history_path)

    logger.info("Training complete.")
    return True, best_acc, merged
