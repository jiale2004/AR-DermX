"""
Hyperparameter search with Optuna (shortened epochs per trial).

Writes best hyperparameters to models/optuna_best_hparams.json when trials succeed.
Imported only when start_process runs with --optuna-trials > 0.
"""

from __future__ import annotations

import gc
import logging
from pathlib import Path

import optuna
import tensorflow as tf

from config import MODELS_DIR, NUM_CLASSES, OPTUNA_BEST_HPARAMS_PATH, TRAINING_SEED
from seed_manager import TrainingSeedManager
from training_hparams import TrainingHyperparams
from training_runner import run_training

logger = logging.getLogger(__name__)

# Expanded search space (batch size, mixup, warmup) needs sufficient coverage.
RECOMMENDED_MIN_TRIALS = 100

# Single value => fixed batch (no categorical suggest). Avoids Optuna "dynamic value space"
# errors when resuming a study that was created with a different batch_size choice list.
# Run 005 on Lumiere gpu-24c-l40s-4g (48 GB L40S): fixed batch 64 for parallel Optuna.
OPTUNA_BATCH_SIZE_CHOICES: tuple[int, ...] = (64,)

_SQLITE_CONNECT_TIMEOUT_S = 120


def build_optuna_storage(storage: str) -> str | optuna.storages.RDBStorage:
    """Use a timeout-backed RDBStorage for SQLite so parallel workers can share one DB."""
    if not storage.startswith("sqlite:"):
        return storage
    # Prefer absolute paths — relative sqlite:///../... is unreliable across workers.
    if storage.startswith("sqlite:///") and not storage.startswith("sqlite:////"):
        raw_path = storage.removeprefix("sqlite:///")
        if raw_path != ":memory:" and not raw_path.startswith("//"):
            abs_path = Path(raw_path).expanduser().resolve()
            abs_path.parent.mkdir(parents=True, exist_ok=True)
            storage = f"sqlite:///{abs_path}"
    return optuna.storages.RDBStorage(
        url=storage,
        engine_kwargs={"connect_args": {"timeout": _SQLITE_CONNECT_TIMEOUT_S}},
    )


def _resolve_batch_size(trial: optuna.Trial) -> int:
    if len(OPTUNA_BATCH_SIZE_CHOICES) == 1:
        return int(OPTUNA_BATCH_SIZE_CHOICES[0])
    return int(trial.suggest_categorical("batch_size", list(OPTUNA_BATCH_SIZE_CHOICES)))


def _suggest_learning_rates(trial: optuna.Trial, batch_size: int) -> tuple[float, float]:
    """Batch-conditional LR ranges (conservative scaling for fine-tune LR)."""
    if batch_size <= 64:
        best_lr = trial.suggest_float("best_lr", 1e-5, 5e-4, log=True)
        fine_tune_lr = trial.suggest_float("fine_tune_lr", 1e-7, 5e-5, log=True)
    elif batch_size <= 128:
        best_lr = trial.suggest_float("best_lr", 2e-4, 8e-4, log=True)
        fine_tune_lr = trial.suggest_float("fine_tune_lr", 5e-6, 3e-5, log=True)
    else:
        best_lr = trial.suggest_float("best_lr", 3e-4, 1e-3, log=True)
        fine_tune_lr = trial.suggest_float("fine_tune_lr", 8e-6, 4e-5, log=True)
    return best_lr, fine_tune_lr


def objective(trial: optuna.Trial, *, seed: int = TRAINING_SEED) -> float:
    trial_weights = MODELS_DIR / f"_optuna_trial_{trial.number}.weights.h5"
    try:
        tf.keras.backend.clear_session()
        gc.collect()
        TrainingSeedManager.set_global_seed(seed + trial.number)

        base = TrainingHyperparams.defaults()
        budget = TrainingHyperparams.tuning_budget(base)
        batch_size = _resolve_batch_size(trial)
        best_lr, fine_tune_lr = _suggest_learning_rates(trial, batch_size)

        hparams = TrainingHyperparams(
            best_lr=best_lr,
            fine_tune_lr=fine_tune_lr,
            phase2_epochs=budget.phase2_epochs,
            phase3_epochs=budget.phase3_epochs,
            unfreeze_top_n=trial.suggest_int("unfreeze_top_n", 20, 50),
            dropout_after_gap=trial.suggest_float("dropout_after_gap", 0.25, 0.45),
            dropout_before_softmax=trial.suggest_float("dropout_before_softmax", 0.15, 0.45),
            dense_units=trial.suggest_categorical("dense_units", [128, 256, 384]),
            l2_reg=trial.suggest_float("l2_reg", 1e-5, 5e-3, log=True),
            label_smoothing=trial.suggest_float("label_smoothing", 0.05, 0.15),
            early_stopping_patience=budget.early_stopping_patience,
            reduce_lr_patience_phase2=base.reduce_lr_patience_phase2,
            reduce_lr_patience_phase3=base.reduce_lr_patience_phase3,
            lr_schedule=base.lr_schedule,
            focal_loss_enabled=trial.suggest_categorical("focal_loss_enabled", [True, False]),
            focal_gamma=trial.suggest_float("focal_gamma", 1.8, 3.0),
            focal_alpha=trial.suggest_float("focal_alpha", 0.2, 0.5),
            validation_metric_frequency=0,
            weak_class_weight_multiplier=trial.suggest_float(
                "weak_class_weight_multiplier",
                1.20,
                1.50,
            ),
            batch_size=batch_size,
            mixup_alpha=trial.suggest_float("mixup_alpha", 0.0, 0.2),
            warmup_epochs=trial.suggest_int("warmup_epochs", 0, 5),
            rotation_range=trial.suggest_categorical("rotation_range", [45.0, 60.0, 90.0]),
            vertical_flip=trial.suggest_categorical("vertical_flip", [False, True]),
        )

        ok, best_acc, _ = run_training(
            hparams,
            trial_weights,
            history_path=None,
            save_history=False,
            tensorflow_verbose=0,
        )
        if not ok:
            logger.warning("Trial %s returned unsuccessful training status.", trial.number)
            return 0.0
        return best_acc
    except Exception as exc:
        logger.warning("Trial %s failed: %s", trial.number, exc, exc_info=True)
        return 0.0
    finally:
        tf.keras.backend.clear_session()
        gc.collect()
        if trial_weights.exists():
            try:
                trial_weights.unlink()
            except OSError:
                logger.warning("Could not delete trial weights file (may still be locked): %s", trial_weights)


def save_best_as_full_training(study: optuna.Study) -> TrainingHyperparams:
    base = TrainingHyperparams.defaults()
    p = study.best_trial.params
    # Full train schedule matches Run 004/005 plan (15+25), not the short Optuna budget.
    final_hp = TrainingHyperparams(
        best_lr=p["best_lr"],
        fine_tune_lr=p["fine_tune_lr"],
        phase2_epochs=15,
        phase3_epochs=25,
        unfreeze_top_n=p["unfreeze_top_n"],
        dropout_after_gap=p["dropout_after_gap"],
        dropout_before_softmax=p["dropout_before_softmax"],
        dense_units=p["dense_units"],
        l2_reg=p["l2_reg"],
        label_smoothing=p["label_smoothing"],
        early_stopping_patience=base.early_stopping_patience,
        reduce_lr_patience_phase2=base.reduce_lr_patience_phase2,
        reduce_lr_patience_phase3=base.reduce_lr_patience_phase3,
        lr_schedule=base.lr_schedule,
        focal_loss_enabled=p.get("focal_loss_enabled", base.focal_loss_enabled),
        focal_gamma=p.get("focal_gamma", base.focal_gamma),
        focal_alpha=p.get("focal_alpha", base.focal_alpha),
        validation_metric_frequency=0,
        weak_class_weight_multiplier=p.get(
            "weak_class_weight_multiplier",
            base.weak_class_weight_multiplier,
        ),
        batch_size=int(p.get("batch_size", OPTUNA_BATCH_SIZE_CHOICES[0])),
        mixup_alpha=float(p.get("mixup_alpha", base.mixup_alpha)),
        warmup_epochs=int(p.get("warmup_epochs", base.warmup_epochs)),
        rotation_range=float(p.get("rotation_range", base.rotation_range)),
        vertical_flip=bool(p.get("vertical_flip", base.vertical_flip)),
        weak_class_names=(
            "02_Atopic_Dermatitis_Photos",
            "04_Fu_Ringworm",
            "05_Ba_Cellulitis",
            "07_Psoriasis_Pictures_Lichen_Planus_And_Related_Diseases",
            "08_Scabies_Lyme_Disease_And_Other_Infestations_And_Bites",
            "10_Melanoma_Skin_Cancer_Nevi_And_Moles",
        ),
    )
    final_hp.save_json(OPTUNA_BEST_HPARAMS_PATH)
    logger.info("Saved best hyperparameters (full schedule) to %s", OPTUNA_BEST_HPARAMS_PATH)
    return final_hp


def run_hyperparameter_search(
    n_trials: int,
    *,
    storage: str | None = None,
    study_name: str = "ar_dermx_classifier",
    seed: int = TRAINING_SEED,
    save_best: bool = True,
) -> bool:
    """Run Optuna study; returns True if best hparams were saved (or save_best is False)."""
    if n_trials <= 0:
        return True

    if n_trials < RECOMMENDED_MIN_TRIALS:
        logger.warning(
            "Optuna trial count (%s) is below recommended minimum (%s) for the expanded "
            "search space (batch_size, mixup_alpha, warmup_epochs, plus existing knobs). "
            "Consider --optuna-trials %s or higher on HPC.",
            n_trials,
            RECOMMENDED_MIN_TRIALS,
            RECOMMENDED_MIN_TRIALS,
        )

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    sampler = optuna.samplers.TPESampler(seed=seed)

    if storage:
        study = optuna.create_study(
            study_name=study_name,
            storage=build_optuna_storage(storage),
            direction="maximize",
            load_if_exists=True,
            sampler=sampler,
        )
    else:
        study = optuna.create_study(direction="maximize", sampler=sampler)

    logger.info(
        "Starting Optuna study (%s trials, seed=%s, save_best=%s)...",
        n_trials,
        seed,
        save_best,
    )
    study.optimize(
        lambda trial: objective(trial, seed=seed),
        n_trials=n_trials,
        show_progress_bar=True,
    )

    if not save_best:
        logger.info(
            "Worker finished %s trial(s); skipping best-hparams save (launcher will finalize).",
            n_trials,
        )
        return True

    return finalize_best_hparams(study)


def finalize_best_hparams(study: optuna.Study) -> bool:
    """Persist full-schedule hparams from the shared study best trial."""
    best_val = study.best_value
    logger.info("Best trial: value=%s params=%s", best_val, study.best_trial.params)

    random_floor = (1.0 / NUM_CLASSES) * 0.5
    if best_val is None or best_val < random_floor:
        logger.error(
            "Best validation accuracy (%s) is below %.4f (guess threshold). "
            "Not saving %s — inspect trial logs.",
            best_val,
            random_floor,
            OPTUNA_BEST_HPARAMS_PATH,
        )
        return False

    save_best_as_full_training(study)
    return True


def load_study(
    *,
    storage: str,
    study_name: str,
    seed: int = TRAINING_SEED,
) -> optuna.Study:
    """Load an existing shared study (for parallel-run finalization)."""
    return optuna.create_study(
        study_name=study_name,
        storage=build_optuna_storage(storage),
        direction="maximize",
        load_if_exists=True,
        sampler=optuna.samplers.TPESampler(seed=seed),
    )
