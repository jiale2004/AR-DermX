#!/usr/bin/env python3
"""Evaluate saved EfficientNet-B0 weights on ``dataset/final_split/test``.

Produces accuracy, aggregate confidence statistics, and per-file confidence scores.

Run from the backend directory (so ``app`` resolves on ``sys.path``)::

    cd backend && python evaluate_test_split.py
    cd backend && python evaluate_test_split.py --json-out eval_test_report.json
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.metrics import accuracy_score, classification_report
from tensorflow.keras.applications import efficientnet  # type: ignore[reportMissingImports]
from tensorflow.keras.preprocessing.image import ImageDataGenerator  # type: ignore[reportMissingImports]

from app.ml.classifier_constants import (
    IMG_SHAPE,
    NUM_CLASSES,
    SKIN_CLASS_DIRECTORY_NAMES,
    SKIN_CLASS_LABELS,
)
from app.ml.inference_service import SkinInferenceService

preprocess_input = efficientnet.preprocess_input

_BACKEND_ROOT = Path(__file__).resolve().parent
_DEFAULT_TEST_DIR = _BACKEND_ROOT / "dataset" / "final_split" / "test"

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class EvaluateTestSplitConfig:
    """CLI configuration for :class:`TestSplitEvaluator`."""

    test_dir: Path
    batch_size: int
    json_out: Path | None


class TestSplitEvaluator:
    """Runs the deployed classifier graph on a directory-backed test generator."""

    def __init__(self, config: EvaluateTestSplitConfig) -> None:
        self._config = config

    def run(self) -> dict[str, Any]:
        test_dir = self._config.test_dir.resolve()
        if not test_dir.is_dir():
            raise FileNotFoundError(
                f"Test directory not found: {test_dir}. "
                "Run dataset filtering/splitting first (see training_scripts)."
            )

        service = SkinInferenceService()
        service.load()
        model = service.keras_model
        if model is None:
            raise RuntimeError(
                "Classifier weights could not be loaded. Expected weights file at "
                f"{service.weights_path} (and optional optuna_best_hparams.json in "
                "the same directory)."
            )

        datagen = ImageDataGenerator(preprocessing_function=preprocess_input)
        generator = datagen.flow_from_directory(
            str(test_dir),
            target_size=IMG_SHAPE[:2],
            batch_size=self._config.batch_size,
            class_mode="categorical",
            shuffle=False,
        )

        self._assert_label_order(generator.class_indices)

        if generator.samples == 0:
            raise RuntimeError(f"No images found under {test_dir}.")

        paths = list(generator.filepaths)
        y_true_idx = generator.classes.copy()
        probs = model.predict(generator, verbose=1)
        probs = np.asarray(probs, dtype=np.float64)

        if probs.shape != (len(y_true_idx), NUM_CLASSES):
            raise RuntimeError(
                f"Unexpected prediction shape {probs.shape}; "
                f"expected ({len(y_true_idx)}, {NUM_CLASSES})."
            )

        y_pred_idx = np.argmax(probs, axis=1).astype(int)
        confidence = np.max(probs, axis=1)

        accuracy = float(accuracy_score(y_true_idx, y_pred_idx))
        correct_mask = y_true_idx == y_pred_idx
        mean_conf = float(np.mean(confidence))
        mean_conf_correct = (
            float(np.mean(confidence[correct_mask]))
            if np.any(correct_mask)
            else float("nan")
        )
        mean_conf_wrong = (
            float(np.mean(confidence[~correct_mask]))
            if np.any(~correct_mask)
            else float("nan")
        )

        ordered_names = [name for name, _ in sorted(generator.class_indices.items(), key=lambda kv: kv[1])]
        report_lines = classification_report(
            y_true_idx,
            y_pred_idx,
            target_names=ordered_names,
            digits=4,
            zero_division="warn",
        )

        samples: list[dict[str, Any]] = []
        test_root = test_dir.resolve()
        for i, raw_path in enumerate(paths):
            rel = str(Path(raw_path).resolve().relative_to(test_root))
            ti = int(y_true_idx[i])
            pi = int(y_pred_idx[i])
            samples.append(
                {
                    "path": rel.replace("\\", "/"),
                    "true_label": SKIN_CLASS_LABELS[ti],
                    "predicted_label": SKIN_CLASS_LABELS[pi],
                    "confidence": float(confidence[i]),
                    "correct": bool(correct_mask[i]),
                }
            )

        payload: dict[str, Any] = {
            "summary": {
                "test_directory": str(test_dir),
                "weights_path": service.weights_path,
                "num_samples": len(samples),
                "accuracy": accuracy,
                "mean_confidence": mean_conf,
                "mean_confidence_when_correct": mean_conf_correct,
                "mean_confidence_when_wrong": mean_conf_wrong,
            },
            "classification_report": report_lines,
            "samples": samples,
        }
        return payload

    @staticmethod
    def _assert_label_order(class_indices: dict[str, int]) -> None:
        ordered = tuple(name for name, _ in sorted(class_indices.items(), key=lambda kv: kv[1]))
        if ordered != SKIN_CLASS_DIRECTORY_NAMES:
            raise RuntimeError(
                "Test folder class order does not match SKIN_CLASS_DIRECTORY_NAMES. "
                f"Expected {SKIN_CLASS_DIRECTORY_NAMES!r}, got {ordered!r}. "
                "Align processed class folders with training_scripts CLASS_RAW_FOLDERS keys."
            )


def _parse_args(argv: list[str]) -> EvaluateTestSplitConfig:
    parser = argparse.ArgumentParser(description="Evaluate classifier on final_split/test.")
    parser.add_argument(
        "--test-dir",
        type=Path,
        default=_DEFAULT_TEST_DIR,
        help=f"Directory with per-class subfolders (default: {_DEFAULT_TEST_DIR}).",
    )
    parser.add_argument("--batch-size", type=int, default=32, help="Inference batch size.")
    parser.add_argument(
        "--json-out",
        type=Path,
        default=None,
        help="Optional path to write full JSON report (summary + per-sample confidence).",
    )
    ns = parser.parse_args(argv)
    return EvaluateTestSplitConfig(
        test_dir=ns.test_dir,
        batch_size=max(1, int(ns.batch_size)),
        json_out=ns.json_out,
    )


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    cfg = _parse_args(args)
    evaluator = TestSplitEvaluator(cfg)
    try:
        report = evaluator.run()
    except (FileNotFoundError, RuntimeError) as exc:
        logger.error("%s", exc)
        return 1

    summary = report["summary"]
    logger.info(
        "Test evaluation: n=%s accuracy=%.4f mean_confidence=%.4f "
        "mean_confidence_correct=%s mean_confidence_wrong=%s",
        summary["num_samples"],
        summary["accuracy"],
        summary["mean_confidence"],
        summary["mean_confidence_when_correct"],
        summary["mean_confidence_when_wrong"],
    )
    print(report["classification_report"])

    if cfg.json_out is not None:
        out_path = cfg.json_out.resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        logger.info("Wrote JSON report to %s", out_path)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
