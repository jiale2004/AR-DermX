"""Two-phase EfficientNet training loop (Phase 2 frozen head, Phase 3 partial fine-tune)."""

from __future__ import annotations

import gc
import logging
import os
import pickle
from datetime import datetime
from pathlib import Path

import numpy as np
import tensorflow as tf  # type: ignore[reportMissingImports]
from sklearn.metrics import average_precision_score, classification_report
from sklearn.preprocessing import label_binarize
from tensorflow.keras import callbacks  # type: ignore[reportMissingImports]

from dataset_manager import DatasetManager
from mixup_generator import MixUpGenerator
from model_builder import ModelBuilder
from training_hparams import TrainingHyperparams

logger = logging.getLogger(__name__)

_gpu_memory_growth_configured = False

# Run 004 triage: extra loss weight on clinically critical or easily confused classes.
_DEFAULT_WEAK_CLASSES = frozenset(
    {
        "02_Atopic_Dermatitis_Photos",
        "04_Fu_Ringworm",
        "05_Ba_Cellulitis",
        "07_Psoriasis_Pictures_Lichen_Planus_And_Related_Diseases",
        "08_Scabies_Lyme_Disease_And_Other_Infestations_And_Bites",
        "10_Melanoma_Skin_Cancer_Nevi_And_Moles",
    }
)


def resolve_weak_classes(hparams: TrainingHyperparams) -> frozenset[str]:
    if hparams.weak_class_names:
        return frozenset(hparams.weak_class_names)
    return _DEFAULT_WEAK_CLASSES


def configure_training_device() -> None:
    """Configure TensorFlow env and GPU memory growth once per process."""
    global _gpu_memory_growth_configured
    if _gpu_memory_growth_configured:
        return
    _gpu_memory_growth_configured = True
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
    os.environ.setdefault("XLA_FLAGS", "--xla_gpu_autotune_level=0")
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


def release_training_memory(*models: tf.keras.Model | None) -> None:
    """Drop Keras models and free RAM before building the next training phase."""
    for model in models:
        if model is not None:
            del model
    tf.keras.backend.clear_session()
    gc.collect()


def merge_histories(*histories: dict | None) -> dict[str, list]:
    merged: dict[str, list] = {}
    for hist in histories:
        if not hist:
            continue
        for key, values in hist.items():
            merged.setdefault(key, []).extend(values)
    return merged


def load_training_history(history_path: Path | None) -> dict[str, list] | None:
    if history_path is None or not history_path.exists():
        return None
    with open(history_path, "rb") as f:
        return pickle.load(f)


def recorded_epoch_count(history: dict[str, list] | None) -> int:
    if not history:
        return 0
    return len(history.get("loss", []))


def write_training_history(
    history_path: Path | None,
    *histories: dict | None,
) -> dict[str, list]:
    """Persist merged Keras histories to disk (safe to call after each phase)."""
    merged = merge_histories(*histories)
    if not history_path or not merged:
        return merged
    history_path.parent.mkdir(parents=True, exist_ok=True)
    with open(history_path, "wb") as f:
        pickle.dump(merged, f)
    epoch_count = len(merged.get("loss", []))
    logger.info(
        "Training history saved to %s (%s epoch(s) recorded)",
        history_path.resolve(),
        epoch_count,
    )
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


class EpochHistorySaver(callbacks.Callback):
    """Append each epoch to the history pickle so OOM mid-phase does not lose all metrics."""

    def __init__(
        self,
        history_path: Path,
        *prior_histories: dict[str, list] | None,
    ) -> None:
        super().__init__()
        self._history_path = history_path
        self._prior = merge_histories(*prior_histories)
        self._current: dict[str, list] = {}

    def on_epoch_end(self, epoch: int, logs: dict | None = None) -> None:
        if logs is None:
            return
        for key, value in logs.items():
            self._current.setdefault(key, []).append(float(value))
        write_training_history(self._history_path, self._prior, self._current)


def weights_compatible_with_hparams(
    weights_path: Path,
    *,
    best_lr: float,
    kw: dict,
) -> bool:
    probe = ModelBuilder.create_model(best_lr, trainable=False, **kw)
    try:
        probe.load_weights(str(weights_path))
        return True
    except Exception as exc:
        logger.warning("Weights not compatible with current architecture: %s", exc)
        return False
    finally:
        release_training_memory(probe)


def apply_partial_unfreeze(model, unfreeze_top_n: int) -> None:
    base_model = model.layers[1]
    base_model.trainable = True
    for layer in base_model.layers[:-unfreeze_top_n]:
        layer.trainable = False


def best_val_accuracy(history: dict[str, list]) -> float:
    acc = history.get("val_accuracy") or []
    return float(max(acc)) if acc else 0.0


def boost_weak_class_weights(
    class_weights: dict[int, float],
    class_indices: dict[str, int],
    multiplier: float,
    weak_classes: frozenset[str],
) -> dict[int, float]:
    if multiplier <= 1.0:
        return class_weights
    adjusted = dict(class_weights)
    for class_name, class_idx in class_indices.items():
        if class_name in weak_classes and class_idx in adjusted:
            adjusted[class_idx] = adjusted[class_idx] * multiplier
    return adjusted


class PerClassValidationMetrics(callbacks.Callback):
    """Logs validation AP/F1 for configured weak classes."""

    def __init__(
        self,
        val_gen,
        *,
        weak_classes: frozenset[str],
        frequency: int = 5,
    ) -> None:
        super().__init__()
        self._val_gen = val_gen
        self._frequency = max(1, int(frequency))
        self._class_names = list(val_gen.class_indices.keys())
        self._class_indices = {
            name: idx
            for name, idx in val_gen.class_indices.items()
            if name in weak_classes
        }

    def on_epoch_end(self, epoch: int, logs=None) -> None:
        if (epoch + 1) % self._frequency != 0:
            return
        if not self._class_indices:
            return

        self._val_gen.reset()
        y_true = self._val_gen.classes
        y_prob = self.model.predict(self._val_gen, verbose=0)
        y_pred = np.argmax(y_prob, axis=1)
        report = classification_report(
            y_true,
            y_pred,
            target_names=self._class_names,
            output_dict=True,
            zero_division=0,
        )
        y_true_bin = label_binarize(y_true, classes=range(len(self._class_names)))
        for class_name, class_idx in self._class_indices.items():
            ap = average_precision_score(y_true_bin[:, class_idx], y_prob[:, class_idx])
            class_metrics = report[class_name]
            logger.info(
                "Validation weak-class metric epoch=%s class=%s AP=%.4f F1=%.4f recall=%.4f precision=%.4f",
                epoch + 1,
                class_name,
                ap,
                class_metrics["f1-score"],
                class_metrics["recall"],
                class_metrics["precision"],
            )


def make_callbacks(
    *,
    weights_path: Path,
    hparams: TrainingHyperparams,
    phase: str,
    val_gen,
    history_path: Path | None = None,
    prior_history: dict[str, list] | None = None,
) -> list[callbacks.Callback]:
    callback_list: list[callbacks.Callback] = [
        callbacks.ModelCheckpoint(
            str(weights_path),
            monitor="val_accuracy",
            save_best_only=True,
            save_weights_only=True,
        ),
    ]
    if hparams.validation_metric_frequency > 0:
        callback_list.append(
            PerClassValidationMetrics(
                val_gen,
                weak_classes=resolve_weak_classes(hparams),
                frequency=hparams.validation_metric_frequency,
            )
        )
    if history_path is not None:
        callback_list.append(EpochHistorySaver(history_path, prior_history))
    if phase == "phase3":
        callback_list.append(
            callbacks.EarlyStopping(
                monitor="val_loss",
                patience=hparams.early_stopping_patience,
                restore_best_weights=True,
                verbose=1,
            )
        )
    if hparams.lr_schedule != "cosine_decay":
        callback_list.append(
            callbacks.ReduceLROnPlateau(
                monitor="val_loss",
                patience=(
                    hparams.reduce_lr_patience_phase2
                    if phase == "phase2"
                    else hparams.reduce_lr_patience_phase3
                ),
                factor=0.5 if phase == "phase2" else 0.2,
                min_lr=1e-7 if phase == "phase3" else 0.0,
                verbose=1,
            )
        )
    return callback_list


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

    train_gen, val_gen = DatasetManager.get_data_generators(
        batch_size=hparams.batch_size,
        rotation_range=hparams.rotation_range,
        vertical_flip=hparams.vertical_flip,
    )
    weak_classes = resolve_weak_classes(hparams)
    class_weights = boost_weak_class_weights(
        DatasetManager.get_class_weights(train_gen),
        train_gen.class_indices,
        hparams.weak_class_weight_multiplier,
        weak_classes,
    )
    if hparams.mixup_alpha > 0.0:
        train_gen = MixUpGenerator(train_gen, alpha=hparams.mixup_alpha)
    logger.info(
        "Training strategy: batch_size=%s mixup_alpha=%s warmup_epochs=%s rotation_range=%s "
        "vertical_flip=%s weak_classes=%s lr_schedule=%s focal_loss=%s gamma=%s alpha=%s "
        "weak_class_weight_multiplier=%s",
        hparams.batch_size,
        hparams.mixup_alpha,
        hparams.warmup_epochs,
        hparams.rotation_range,
        hparams.vertical_flip,
        sorted(weak_classes),
        hparams.lr_schedule,
        hparams.focal_loss_enabled,
        hparams.focal_gamma,
        hparams.focal_alpha,
        hparams.weak_class_weight_multiplier,
    )

    kw = dict(
        dropout_after_gap=hparams.dropout_after_gap,
        dropout_before_softmax=hparams.dropout_before_softmax,
        dense_units=hparams.dense_units,
        l2_reg=hparams.l2_reg,
        label_smoothing=hparams.label_smoothing,
        unfreeze_top_n=hparams.unfreeze_top_n,
        lr_schedule=hparams.lr_schedule,
        warmup_epochs=hparams.warmup_epochs,
        steps_per_epoch=len(train_gen),
        focal_loss_enabled=hparams.focal_loss_enabled,
        focal_gamma=hparams.focal_gamma,
        focal_alpha=hparams.focal_alpha,
    )

    history_phase2: dict[str, list] | None = None
    phase2_model: tf.keras.Model | None = None
    prior_history = load_training_history(history_path) if save_history else None
    phase2_epochs_done = recorded_epoch_count(prior_history)
    weights_ok = (
        weights_path.exists()
        and weights_compatible_with_hparams(
            weights_path,
            best_lr=hparams.best_lr,
            kw=kw,
        )
    )
    if weights_path.exists() and not weights_ok:
        backup_incompatible_weights(weights_path)
        weights_ok = False
        phase2_epochs_done = 0
        prior_history = None

    run_phase2 = (not weights_ok) or phase2_epochs_done < hparams.phase2_epochs
    phase2_initial_epoch = 0
    if run_phase2 and weights_ok and phase2_epochs_done > 0:
        phase2_initial_epoch = phase2_epochs_done
        logger.info(
            "Resuming Phase 2 at epoch %s/%s (weights + history checkpoint).",
            phase2_initial_epoch + 1,
            hparams.phase2_epochs,
        )
    elif not run_phase2:
        logger.info(
            "Phase 2 complete (%s/%s epochs recorded). Skipping Phase 2.",
            phase2_epochs_done,
            hparams.phase2_epochs,
        )
        history_phase2 = prior_history
    elif weights_ok and phase2_epochs_done == 0:
        logger.warning(
            "Weights exist at %s but no training history; starting Phase 2 from epoch 1 "
            "and loading checkpoint weights.",
            weights_path.name,
        )

    if run_phase2:
        logger.info("PHASE 2: Training classification head (frozen base)")
        phase2_model = ModelBuilder.create_model(
            hparams.best_lr,
            trainable=False,
            epochs=hparams.phase2_epochs,
            **kw,
        )
        if weights_ok:
            phase2_model.load_weights(str(weights_path))
            logger.info("Loaded weights for Phase 2 continuation.")
        phase2_fit_history = phase2_model.fit(
            train_gen,
            validation_data=val_gen,
            epochs=hparams.phase2_epochs,
            initial_epoch=phase2_initial_epoch,
            class_weight=class_weights,
            verbose=tensorflow_verbose,
            callbacks=make_callbacks(
                weights_path=weights_path,
                hparams=hparams,
                phase="phase2",
                val_gen=val_gen,
                history_path=history_path if save_history else None,
                prior_history=prior_history if phase2_initial_epoch > 0 else None,
            ),
        ).history
        history_phase2 = merge_histories(prior_history, phase2_fit_history)
        if save_history:
            write_training_history(history_path, history_phase2)
        release_training_memory(phase2_model)
        phase2_model = None

    if recorded_epoch_count(history_phase2) < hparams.phase2_epochs:
        logger.error(
            "Phase 2 incomplete (%s/%s epochs). Aborting before Phase 3.",
            recorded_epoch_count(history_phase2),
            hparams.phase2_epochs,
        )
        return False, 0.0, history_phase2 or {}

    logger.info("PHASE 3: Fine-tuning (unfreeze top base layers)")
    model = ModelBuilder.create_model(
        hparams.best_lr,
        trainable=False,
        epochs=hparams.phase2_epochs,
        **kw,
    )
    try:
        model.load_weights(str(weights_path))
        logger.info("Weights loaded successfully.")
    except Exception as exc:
        logger.error("Failed to load weights from %s: %s", weights_path, exc)
        return False, 0.0, {}

    apply_partial_unfreeze(model, hparams.unfreeze_top_n)

    model.compile(
        optimizer=ModelBuilder.build_optimizer(
            hparams.fine_tune_lr,
            lr_schedule=hparams.lr_schedule,
            steps_per_epoch=len(train_gen),
            epochs=hparams.phase3_epochs,
            warmup_epochs=hparams.warmup_epochs,
        ),
        loss=ModelBuilder.build_loss(
            label_smoothing=hparams.label_smoothing,
            focal_loss_enabled=hparams.focal_loss_enabled,
            focal_gamma=hparams.focal_gamma,
            focal_alpha=hparams.focal_alpha,
        ),
        metrics=["accuracy"],
    )

    history_phase3 = model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=hparams.phase3_epochs,
        class_weight=class_weights,
        verbose=tensorflow_verbose,
        callbacks=make_callbacks(
            weights_path=weights_path,
            hparams=hparams,
            phase="phase3",
            val_gen=val_gen,
            history_path=history_path if save_history else None,
            prior_history=history_phase2,
        ),
    ).history

    merged = merge_histories(history_phase2, history_phase3)
    best_acc = best_val_accuracy(merged)

    if save_history:
        write_training_history(history_path, history_phase2, history_phase3)

    logger.info("Training complete.")
    return True, best_acc, merged
