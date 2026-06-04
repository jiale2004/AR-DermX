#!/usr/bin/env python3
"""
AR-DermX training & evaluation pipeline — single entry point.

Run from ``backend/training_scripts``::

    python start_process.py

Smart progression:

1. **History + weights** — skip training; generate evaluation PDF only.
2. **History without weights** — stale state; retrain if data splits exist (history overwritten).
3. **Weights without history** — retrain to regenerate history, then PDF.
4. **Data splits ready, no weights** — train, then PDF.
5. **Nothing ready** — filter raw data → split → train → PDF.

See ``python start_process.py --help`` for flags.
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

try:
    from config import (
        DEFAULT_RUN_ID,
        LOGS_DIR,
        OPTUNA_BEST_HPARAMS_PATH,
        TRAIN_DIR,
        TRAINING_SEED,
    )
    from dataset_manager import DatasetManager
    from run_artifacts import RunArtifacts, build_run_artifacts
    from seed_manager import TrainingSeedManager
    from training_job import run_training_job
    from visualize import main as visualize_main
except ImportError as exc:
    print(f"CRITICAL ERROR: Could not import required modules. Details: {exc}")
    sys.exit(1)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

DIVIDER = "=" * 50


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="AR-DermX pipeline: prepare data, train (optional Optuna), evaluate.",
    )
    parser.add_argument(
        "--fresh",
        action="store_true",
        help="Delete saved weights before training so Phase 2 runs from scratch.",
    )
    parser.add_argument(
        "--drop-history",
        action="store_true",
        help=(
            "Delete {run_id}_training_history.pkl under backend/logs/ so the pipeline "
            "does not skip straight to report-only mode."
        ),
    )
    parser.add_argument(
        "--hparams",
        type=Path,
        default=None,
        help="JSON hyperparameters; default uses models/optuna_best_hparams.json if present.",
    )
    parser.add_argument(
        "--optuna-trials",
        type=int,
        default=0,
        metavar="N",
        help="If N > 0, run Optuna search before training (writes models/optuna_best_hparams.json on success).",
    )
    parser.add_argument(
        "--optuna-storage",
        type=str,
        default=None,
        help="Optional Optuna RDB URL (e.g. sqlite:///optuna_ar_dermx.db).",
    )
    parser.add_argument(
        "--optuna-study-name",
        type=str,
        default="ar_dermx_classifier",
        help="Study name when --optuna-storage is set.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=TRAINING_SEED,
        help="Seed for Python, NumPy, TensorFlow/Keras, generators, and Optuna sampler.",
    )
    parser.add_argument(
        "--deterministic-ops",
        action="store_true",
        help="Request deterministic TensorFlow ops where supported. This can reduce training speed.",
    )
    parser.add_argument(
        "--report-only",
        action="store_true",
        help="Only generate the evaluation PDF (no data prep or training).",
    )
    parser.add_argument(
        "--prepare-data-only",
        action="store_true",
        help="Only filter raw data and split train/val/test; exit.",
    )
    parser.add_argument(
        "--prune-invalid-images",
        action="store_true",
        help="Remove corrupt/unreadable images from train/val/test splits, then exit.",
    )
    parser.add_argument(
        "--skip-prune-invalid-images",
        action="store_true",
        help="Skip expensive train/val/test image validation before Optuna and training.",
    )
    parser.add_argument(
        "--run-id",
        type=str,
        default=DEFAULT_RUN_ID,
        help="Run code for weights/history files (e.g. run004 -> models/run004.weights.h5).",
    )
    return parser.parse_args(argv)


def check_history_exists(artifacts: RunArtifacts) -> bool:
    return artifacts.history_path.exists()


def check_model_trained(artifacts: RunArtifacts) -> bool:
    return artifacts.weights_path.exists()


def check_data_ready() -> bool:
    return TRAIN_DIR.exists() and any(TRAIN_DIR.iterdir())


def run_data_preparation() -> bool:
    logger.info("\n[STEP 1] Data preparation starting...")
    if DatasetManager.filter_raw_data():
        DatasetManager.split_dataset()
        logger.info(">> Step 1 complete: data filtered and split.")
        return True
    logger.error(">> Step 1 FAILED: filtering produced no usable data.")
    return False


def maybe_run_optuna(args: argparse.Namespace) -> None:
    if args.optuna_trials <= 0:
        return
    try:
        from tune_optuna import run_hyperparameter_search
    except ImportError as exc:
        logger.error(
            "Optuna is not installed but --optuna-trials was set. "
            "Install with: pip install 'optuna>=3.6.0' or pip install -r backend/requirements.txt — (%s)",
            exc,
        )
        sys.exit(1)
    if args.skip_prune_invalid_images:
        logger.info("\n[OPTUNA] Skipping invalid-image prune before hyperparameter search.")
    else:
        logger.info("\n[OPTUNA] Pruning invalid images before hyperparameter search...")
        removed = DatasetManager.prune_invalid_images_in_splits()
        logger.info(">> Removed %s invalid image(s) before Optuna.", removed)
    logger.info("\n[OPTUNA] Hyperparameter search starting...")
    ok = run_hyperparameter_search(
        args.optuna_trials,
        storage=args.optuna_storage,
        study_name=args.optuna_study_name,
        seed=args.seed,
    )
    if ok:
        logger.info(">> Optuna finished; best hparams saved.")
        args.hparams = OPTUNA_BEST_HPARAMS_PATH
        logger.info(">> Training will use Optuna hparams: %s", OPTUNA_BEST_HPARAMS_PATH)
    else:
        logger.error(
            ">> Optuna did not save best hparams. Stopping so this run does not train "
            "with stale/default hyperparameters."
        )
        sys.exit(1)


def run_training_step(args: argparse.Namespace, artifacts: RunArtifacts) -> bool:
    logger.info("\n[STEP 2] Training starting...")
    try:
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        if args.skip_prune_invalid_images:
            logger.info("Skipping invalid-image prune before training.")
        else:
            DatasetManager.prune_invalid_images_in_splits()
        ok = run_training_job(
            artifacts,
            fresh=args.fresh,
            hparams_path=args.hparams,
            training_seed=args.seed,
            deterministic_ops=args.deterministic_ops,
        )
        if ok:
            logger.info(">> Step 2 complete: model trained and history saved.")
            return True
        logger.error(">> Step 2 FAILED: training returned unsuccessful status.")
        return False
    except Exception as exc:
        logger.error(">> Step 2 FAILED: %s", exc)
        return False


def run_visualization(artifacts: RunArtifacts) -> bool:
    logger.info("\n[STEP 3] Generating evaluation report...")
    try:
        ok = visualize_main(artifacts)
        if ok:
            logger.info(">> Step 3 complete: evaluation PDF generated.")
            return True
        logger.error(">> Step 3 FAILED: report generation returned unsuccessful status.")
        return False
    except Exception as exc:
        logger.warning(">> Step 3 warning: could not generate report. Error: %s", exc)
        return False


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    artifacts = build_run_artifacts(args.run_id)
    TrainingSeedManager.set_global_seed(args.seed, deterministic_ops=args.deterministic_ops)
    logger.info("Run id=%s weights=%s", artifacts.run_id, artifacts.weights_path)

    if args.drop_history and artifacts.history_path.exists():
        artifacts.history_path.unlink()
        logger.info("Removed training history: %s", artifacts.history_path)

    if args.fresh and artifacts.weights_path.exists():
        artifacts.weights_path.unlink()
        logger.info("Removed existing weights: %s", artifacts.weights_path)

    if args.report_only:
        logger.info(DIVIDER + "\n   REPORT ONLY\n" + DIVIDER)
        run_visualization(artifacts)
        return 0

    if args.prepare_data_only:
        logger.info(DIVIDER + "\n   PREPARE DATA ONLY\n" + DIVIDER)
        return 0 if run_data_preparation() else 1

    if args.prune_invalid_images:
        logger.info(DIVIDER + "\n   PRUNE INVALID IMAGES\n" + DIVIDER)
        removed = DatasetManager.prune_invalid_images_in_splits()
        logger.info("Removed %s invalid image(s) from splits.", removed)
        return 0

    logger.info(DIVIDER)
    logger.info("   AR-DermX PIPELINE (run %s)", artifacts.run_id)
    logger.info(DIVIDER)

    # ── State 1: history + weights → report only ─────────────────────────────
    if check_history_exists(artifacts) and check_model_trained(artifacts):
        logger.info(
            "\n>> Training history and weights found.\n"
            ">> Skipping data preparation and training.\n"
            ">> Jumping directly to report generation."
        )
        run_visualization(artifacts)

    # ── Stale history without weights ────────────────────────────────────────
    elif check_history_exists(artifacts) and not check_model_trained(artifacts):
        logger.warning(
            "\n>> %s exists but weights are missing at %s.\n"
            ">> Re-running training (history will be replaced when training completes).",
            artifacts.history_file,
            artifacts.weights_path,
        )
        if check_data_ready():
            maybe_run_optuna(args)
            if run_training_step(args, artifacts):
                run_visualization(artifacts)
        else:
            logger.error(
                ">> Cannot train: prepared splits not found. Run data preparation first, "
                "or delete the stale history file: %s",
                artifacts.history_path,
            )

    # ── State 2: weights exist, no history ─────────────────────────────────
    elif check_model_trained(artifacts):
        logger.info(
            "\n>> Weights found at: %s\n"
            ">> No training history found.\n"
            ">> Re-running training to regenerate history, then report.",
            artifacts.weights_path,
        )
        maybe_run_optuna(args)
        if run_training_step(args, artifacts):
            run_visualization(artifacts)

    # ── State 3: data ready, no weights ───────────────────────────────────
    elif check_data_ready():
        logger.info("\n>> Data is ready but no weights found.\n>> Starting training.")
        maybe_run_optuna(args)
        if run_training_step(args, artifacts):
            run_visualization(artifacts)

    # ── State 4: nothing ready ─────────────────────────────────────────────
    else:
        logger.info("\n>> Nothing ready. Running full pipeline from scratch.")
        if run_data_preparation():
            maybe_run_optuna(args)
            if run_training_step(args, artifacts):
                run_visualization(artifacts)

    logger.info("\n" + DIVIDER)
    logger.info("   PIPELINE FINISHED")
    logger.info(DIVIDER)
    return 0


if __name__ == "__main__":
    sys.exit(main())
