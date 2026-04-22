#!/usr/bin/env python3
"""
AR-DermX Master Pipeline Trigger
=================================
Smart entry point with 4-state progression:

  State 1 — History exists
            > Directly generate evaluation report (skip everything else).

  State 2 — Weights exist, no history
            > Re-run training (Phase 3 fine-tune resumes from weights)
                then generate report.

  State 3 — Data ready, no weights
            > Run full training pipeline then generate report.

  State 4 — Nothing ready
            > Filter raw data → split → train → generate report.

Run from the training_scripts directory:
    python start_process.py
"""

import logging
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

try:
    from config import HISTORY_PATH, LOGS_DIR, TRAIN_DIR, WEIGHTS_PATH
    from filter_data import filter_raw_data, split_dataset
    from train import main as train_main
    from visualize import main as visualize_main
except ImportError as exc:
    print(f"CRITICAL ERROR: Could not import required scripts. Details: {exc}")
    sys.exit(1)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

DIVIDER = "=" * 50


def check_history_exists() -> bool:
    return HISTORY_PATH.exists()


def check_model_trained() -> bool:
    return WEIGHTS_PATH.exists()


def check_data_ready() -> bool:
    return TRAIN_DIR.exists() and any(TRAIN_DIR.iterdir())


def run_data_preparation() -> bool:
    logger.info("\n[STEP 1] Data preparation starting...")
    if filter_raw_data():
        split_dataset()
        logger.info(">> Step 1 complete: data filtered and split.")
        return True
    logger.error(">> Step 1 FAILED. Stopping pipeline.")
    return False


def run_training() -> bool:
    logger.info("\n[STEP 2] Training starting...")
    try:
        LOGS_DIR.mkdir(exist_ok=True, parents=True)
        ok = train_main()
        if ok:
            logger.info(">> Step 2 complete: model trained and history saved.")
            return True
        logger.error(">> Step 2 FAILED: training pipeline returned unsuccessful status.")
        return False
    except Exception as exc:
        logger.error(f">> Step 2 FAILED: {exc}")
        return False


def run_visualization() -> bool:
    logger.info("\n[STEP 3] Generating evaluation report...")
    try:
        ok = visualize_main()
        if ok:
            logger.info(">> Step 3 complete: evaluation PDF generated.")
            return True
        logger.error(">> Step 3 FAILED: report generation returned unsuccessful status.")
        return False
    except Exception as exc:
        logger.warning(f">> Step 3 warning: could not generate report. Error: {exc}")
        return False


def main():
    logger.info(DIVIDER)
    logger.info("   AR-DermX MASTER PIPELINE")
    logger.info(DIVIDER)

    # ── State 1: history already saved ──────────────────────────────────────
    if check_history_exists():
        logger.info(
            f"\n>> Training history found at: {HISTORY_PATH}\n"
            ">> Skipping data preparation and training.\n"
            ">> Jumping directly to report generation."
        )
        run_visualization()

    # ── State 2: weights exist but no history ───────────────────────────────
    elif check_model_trained():
        logger.info(
            f"\n>> Weights found at: {WEIGHTS_PATH}\n"
            ">> No training history found.\n"
            ">> Re-running training to regenerate history, then report."
        )
        if run_training():
            run_visualization()

    # ── State 3: data ready but no weights ──────────────────────────────────
    elif check_data_ready():
        logger.info(
            "\n>> Data is ready but no weights found.\n"
            ">> Starting training from scratch."
        )
        if run_training():
            run_visualization()

    # ── State 4: nothing ready — full pipeline ───────────────────────────────
    else:
        logger.info("\n>> Nothing ready. Running full pipeline from scratch.")
        if run_data_preparation():
            if run_training():
                run_visualization()

    logger.info("\n" + DIVIDER)
    logger.info("   PIPELINE FINISHED")
    logger.info(DIVIDER)


if __name__ == "__main__":
    main()
