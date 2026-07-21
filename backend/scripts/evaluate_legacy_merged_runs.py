#!/usr/bin/env python3
"""Rebuild the Run 000/001 merged 10-class test split and evaluate weight files.

The current ``dataset/final_split`` is Run 004 triage taxonomy and must not be used
for Run 000 / Run 001. This script rebuilds the capped merged split
(``IMAGES_PER_CLASS=6500``, seed 1337, 70/20/10) under
``dataset/merged_run_eval/`` and evaluates the listed ``.weights.h5`` files.

::

    python backend/scripts/evaluate_legacy_merged_runs.py
    python backend/scripts/evaluate_legacy_merged_runs.py --skip-rebuild
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import random
import re
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from runtime_path import BACKEND_ROOT, ensure_backend_runtime

ensure_backend_runtime()

import numpy as np
from sklearn.metrics import accuracy_score, classification_report
from tensorflow.keras import layers, models, regularizers  # type: ignore[reportMissingImports]
from tensorflow.keras.applications import EfficientNetB0, efficientnet  # type: ignore[reportMissingImports]
from tensorflow.keras.preprocessing.image import ImageDataGenerator  # type: ignore[reportMissingImports]

preprocess_input = efficientnet.preprocess_input

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

RAW_DIR = BACKEND_ROOT / "dataset" / "raw"
EVAL_ROOT = BACKEND_ROOT / "dataset" / "merged_run_eval"
INTERMEDIATE_DIR = EVAL_ROOT / "processed"
SPLIT_DIR = EVAL_ROOT / "final_split"
TEST_DIR = SPLIT_DIR / "test"
MODELS_DIR = BACKEND_ROOT / "models"
LOGS_DIR = BACKEND_ROOT / "logs"

IMAGES_PER_CLASS = 6500
SAMPLING_SEED = 1337
IMG_SHAPE = (224, 224, 3)
NUM_CLASSES = 10
_IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"}

# Merged taxonomy used for Run 000–003 (before Run 004 triage remap).
CLASS_RAW_FOLDERS: dict[str, list[str]] = {
    "01_Healthy": ["Healthy"],
    "02_Acne_And_Rosacea": ["Acne And Rosacea Photos"],
    "03_Eczema_Atopic_Dermatitis": ["Eczema Photos", "Atopic Dermatitis Photos"],
    "04_Bacterial_Infections": [
        "Cellulitis Impetigo And Other Bacterial Infections",
        "Ba Impetigo",
        "Ba  Cellulitis",
    ],
    "05_Fungal_Infections": [
        "Tinea Ringworm Candidiasis And Other Fungal Infections",
        "Fu Athlete Foot",
        "Fu Nail Fungus",
        "Fu Ringworm",
        "Nail Fungus And Other Nail Disease",
    ],
    "06_Viral_Infections": [
        "Herpes Hpv And Other Stds Photos",
        "Vi Chickenpox",
        "Vi Shingles",
        "Warts Molluscum And Other Viral Infections",
    ],
    "07_Psoriasis_Lichen_Planus": [
        "Psoriasis Pictures Lichen Planus And Related Diseases",
    ],
    "08_Benign": [
        "Benign",
        "Seborrheic Keratoses And Other Benign Tumors",
    ],
    "09_Malignant": ["Malignant"],
    "10_Pigmentation_Disorders": [
        "Light Diseases And Disorders Of Pigmentation",
    ],
}

CLASS_LABELS: tuple[str, ...] = tuple(CLASS_RAW_FOLDERS.keys())


@dataclass(frozen=True)
class LegacyMergedEvalConfig:
    """CLI configuration for merged-era weight evaluation."""

    weights_files: tuple[str, ...]
    batch_size: int
    skip_rebuild: bool
    force_rebuild: bool


class MergedSplitBuilder:
    """Rebuilds the capped merged train/val/test layout under ``merged_run_eval``."""

    def build(self) -> Path:
        if not RAW_DIR.is_dir():
            raise FileNotFoundError(f"Raw dataset missing: {RAW_DIR}")
        self._clean(EVAL_ROOT)
        INTERMEDIATE_DIR.mkdir(parents=True)
        self._sample_to_intermediate()
        self._split_with_splitfolders()
        if not TEST_DIR.is_dir():
            raise RuntimeError(f"Test split was not created at {TEST_DIR}")
        return TEST_DIR

    def _sample_to_intermediate(self) -> None:
        for target_name, raw_names in CLASS_RAW_FOLDERS.items():
            dest = INTERMEDIATE_DIR / target_name
            dest.mkdir(parents=True, exist_ok=True)
            resolved: list[tuple[str, Path, str]] = []
            for raw_name in raw_names:
                src = self._resolve_raw_folder(raw_name)
                if src is None:
                    raise FileNotFoundError(
                        f"Raw folder {raw_name!r} not found under {RAW_DIR} (class {target_name})."
                    )
                resolved.append((raw_name, src, self._sanitize_prefix(src.name)))

            quotas = self._allocate_source_quotas(len(resolved), IMAGES_PER_CLASS)
            class_total = 0
            for source_index, (raw_name, src, prefix) in enumerate(resolved):
                quota = quotas[source_index]
                available = self._collect_image_paths(src)
                if len(available) < quota:
                    raise RuntimeError(
                        f"Class {target_name} source {raw_name!r} has {len(available)} "
                        f"images but requires {quota}."
                    )
                rng = self._rng_for_source(target_name, source_index, SAMPLING_SEED)
                selected = self._sample_paths(available, quota, rng)
                class_total += self._link_selected_images(selected, dest, prefix)
                logger.info(
                    "Class %s: linked %s/%s from %r (quota %s).",
                    target_name,
                    quota,
                    len(available),
                    raw_name,
                    quota,
                )
            if class_total != IMAGES_PER_CLASS:
                raise RuntimeError(
                    f"Class {target_name}: expected {IMAGES_PER_CLASS}, got {class_total}."
                )

    def _split_with_splitfolders(self) -> None:
        import splitfolders  # noqa: PLC0415

        logger.info("Splitting merged intermediate data 70/20/10 (seed=%s).", SAMPLING_SEED)
        splitfolders.ratio(
            str(INTERMEDIATE_DIR),
            output=str(SPLIT_DIR),
            seed=SAMPLING_SEED,
            ratio=(0.7, 0.2, 0.1),
            group_prefix=None,
            move=False,
        )

    @staticmethod
    def _clean(path: Path) -> None:
        if path.exists():
            logger.info("Cleaning %s", path)
            shutil.rmtree(path)

    @staticmethod
    def _resolve_raw_folder(expected_name: str) -> Path | None:
        normalized = " ".join(expected_name.split())
        for child in RAW_DIR.iterdir():
            if not child.is_dir():
                continue
            if child.name.lower() == expected_name.lower():
                return child
            if " ".join(child.name.split()).lower() == normalized.lower():
                return child
        return None

    @staticmethod
    def _sanitize_prefix(name: str) -> str:
        collapsed = "_".join(name.split())
        safe = re.sub(r"[^0-9a-zA-Z]+", "_", collapsed)
        return (safe or "src")[:48]

    @staticmethod
    def _collect_image_paths(source: Path) -> list[Path]:
        return sorted(
            path
            for path in source.rglob("*")
            if path.is_file() and path.suffix.lower() in _IMAGE_SUFFIXES
        )

    @staticmethod
    def _allocate_source_quotas(n_sources: int, total: int) -> list[int]:
        base = total // n_sources
        remainder = total % n_sources
        return [base + (1 if index < remainder else 0) for index in range(n_sources)]

    @staticmethod
    def _rng_for_source(class_name: str, source_index: int, base_seed: int) -> random.Random:
        digest = hashlib.sha256(f"{base_seed}:{class_name}:{source_index}".encode()).hexdigest()
        seed = int(digest[:16], 16) % (2**32)
        return random.Random(seed)

    @staticmethod
    def _sample_paths(paths: list[Path], count: int, rng: random.Random) -> list[Path]:
        if count > len(paths):
            raise ValueError(f"Requested {count} samples but only {len(paths)} available.")
        if count == len(paths):
            return list(paths)
        return rng.sample(paths, count)

    @staticmethod
    def _unique_destination_file(dest_dir: Path, prefix: str, source_file: Path) -> Path:
        base = f"{prefix}__{source_file.name}"
        candidate = dest_dir / base
        if not candidate.exists():
            return candidate
        stem = source_file.stem
        suffix = source_file.suffix
        n = 1
        while True:
            candidate = dest_dir / f"{prefix}__{stem}_{n}{suffix}"
            if not candidate.exists():
                return candidate
            n += 1

    @classmethod
    def _link_selected_images(cls, selected: list[Path], dest_dir: Path, prefix: str) -> int:
        linked = 0
        for path in selected:
            target = cls._unique_destination_file(dest_dir, prefix, path)
            try:
                os.link(path, target)
            except OSError:
                try:
                    target.symlink_to(path.resolve())
                except OSError:
                    shutil.copy2(path, target)
            linked += 1
        return linked


class LegacyClassifierEvaluator:
    """Loads EfficientNet-B0 with dense_units=256 and scores a directory test set."""

    def __init__(self, *, batch_size: int) -> None:
        self._batch_size = batch_size

    def evaluate(self, weights_path: Path, test_dir: Path) -> dict[str, Any]:
        if not weights_path.is_file():
            raise FileNotFoundError(f"Weights not found: {weights_path}")
        if not test_dir.is_dir():
            raise FileNotFoundError(f"Test directory not found: {test_dir}")

        model = self._build_model()
        model.load_weights(str(weights_path))

        datagen = ImageDataGenerator(preprocessing_function=preprocess_input)
        generator = datagen.flow_from_directory(
            str(test_dir),
            target_size=IMG_SHAPE[:2],
            batch_size=self._batch_size,
            class_mode="categorical",
            shuffle=False,
        )
        ordered = tuple(name for name, _ in sorted(generator.class_indices.items(), key=lambda kv: kv[1]))
        if ordered != CLASS_LABELS:
            raise RuntimeError(
                f"Test class order mismatch. Expected {CLASS_LABELS!r}, got {ordered!r}."
            )
        if generator.samples == 0:
            raise RuntimeError(f"No images under {test_dir}.")

        y_true = generator.classes.copy()
        probs = np.asarray(model.predict(generator, verbose=1), dtype=np.float64)
        if probs.shape != (len(y_true), NUM_CLASSES):
            raise RuntimeError(f"Unexpected prediction shape {probs.shape}.")

        y_pred = np.argmax(probs, axis=1).astype(int)
        confidence = np.max(probs, axis=1)
        correct_mask = y_true == y_pred
        accuracy = float(accuracy_score(y_true, y_pred))
        report_lines = classification_report(
            y_true,
            y_pred,
            target_names=list(CLASS_LABELS),
            digits=4,
            zero_division="warn",
        )
        report_dict = classification_report(
            y_true,
            y_pred,
            target_names=list(CLASS_LABELS),
            digits=4,
            output_dict=True,
            zero_division="warn",
        )

        payload: dict[str, Any] = {
            "summary": {
                "test_directory": str(test_dir.resolve()),
                "weights_path": str(weights_path.resolve()),
                "taxonomy": "merged_10_class_run000_run001",
                "images_per_class_cap": IMAGES_PER_CLASS,
                "sampling_seed": SAMPLING_SEED,
                "num_samples": int(len(y_true)),
                "accuracy": accuracy,
                "macro_precision": float(report_dict["macro avg"]["precision"]),
                "macro_recall": float(report_dict["macro avg"]["recall"]),
                "macro_f1": float(report_dict["macro avg"]["f1-score"]),
                "weighted_f1": float(report_dict["weighted avg"]["f1-score"]),
                "mean_confidence": float(np.mean(confidence)),
                "mean_confidence_when_correct": float(np.mean(confidence[correct_mask]))
                if np.any(correct_mask)
                else float("nan"),
                "mean_confidence_when_wrong": float(np.mean(confidence[~correct_mask]))
                if np.any(~correct_mask)
                else float("nan"),
            },
            "per_class": {
                name: {
                    "precision": float(report_dict[name]["precision"]),
                    "recall": float(report_dict[name]["recall"]),
                    "f1": float(report_dict[name]["f1-score"]),
                    "support": int(report_dict[name]["support"]),
                }
                for name in CLASS_LABELS
            },
            "classification_report": report_lines,
        }
        return payload

    @staticmethod
    def _build_model() -> Any:
        base_model = EfficientNetB0(weights=None, include_top=False, input_shape=IMG_SHAPE)
        base_model.trainable = False
        inputs = layers.Input(shape=IMG_SHAPE)
        x = base_model(inputs, training=False)
        x = layers.GlobalAveragePooling2D()(x)
        x = layers.BatchNormalization()(x)
        x = layers.Dropout(0.3)(x)
        x = layers.Dense(
            256,
            activation="relu",
            kernel_regularizer=regularizers.l2(0.0005),
            name="dense_features",
        )(x)
        x = layers.Dropout(0.2)(x)
        outputs = layers.Dense(NUM_CLASSES, activation="softmax")(x)
        return models.Model(inputs, outputs)


class LegacyMergedRunEvaluationJob:
    """Orchestrates merged split rebuild + multi-weight test evaluation."""

    def __init__(self, config: LegacyMergedEvalConfig) -> None:
        self._config = config
        self._builder = MergedSplitBuilder()
        self._evaluator = LegacyClassifierEvaluator(batch_size=config.batch_size)

    def run(self) -> list[dict[str, Any]]:
        test_dir = self._ensure_test_dir()
        reports: list[dict[str, Any]] = []
        for weights_name in self._config.weights_files:
            weights_path = MODELS_DIR / weights_name
            logger.info("Evaluating %s on %s", weights_path.name, test_dir)
            report = self._evaluator.evaluate(weights_path, test_dir)
            run_key = weights_path.name.replace(".weights.h5", "").replace(".h5", "")
            out_path = LOGS_DIR / f"eval_test_report_{run_key}.json"
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
            logger.info("Wrote %s", out_path)
            summary = report["summary"]
            logger.info(
                "%s: n=%s accuracy=%.4f macro_f1=%.4f",
                weights_path.name,
                summary["num_samples"],
                summary["accuracy"],
                summary["macro_f1"],
            )
            print(f"\n=== {weights_path.name} ===")
            print(report["classification_report"])
            reports.append(report)
        return reports

    def _ensure_test_dir(self) -> Path:
        if self._config.skip_rebuild and not self._config.force_rebuild:
            if TEST_DIR.is_dir() and any(TEST_DIR.iterdir()):
                logger.info("Reusing existing test split at %s", TEST_DIR)
                return TEST_DIR
            raise FileNotFoundError(
                f"--skip-rebuild set but test split missing at {TEST_DIR}. "
                "Re-run without --skip-rebuild."
            )
        if TEST_DIR.is_dir() and any(TEST_DIR.iterdir()) and not self._config.force_rebuild:
            logger.info("Reusing existing test split at %s (pass --force-rebuild to regenerate).", TEST_DIR)
            return TEST_DIR
        return self._builder.build()


def _parse_args(argv: list[str]) -> LegacyMergedEvalConfig:
    parser = argparse.ArgumentParser(description="Evaluate Run 000/001 on merged test split.")
    parser.add_argument(
        "--weights",
        nargs="+",
        default=["run000.weights.h5", "run001.weights.h5"],
        help="Weight filenames under backend/models/.",
    )
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument(
        "--skip-rebuild",
        action="store_true",
        help="Require an existing merged_run_eval test split.",
    )
    parser.add_argument(
        "--force-rebuild",
        action="store_true",
        help="Delete and rebuild merged_run_eval even if present.",
    )
    ns = parser.parse_args(argv)
    return LegacyMergedEvalConfig(
        weights_files=tuple(ns.weights),
        batch_size=max(1, int(ns.batch_size)),
        skip_rebuild=bool(ns.skip_rebuild),
        force_rebuild=bool(ns.force_rebuild),
    )


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    cfg = _parse_args(args)
    try:
        LegacyMergedRunEvaluationJob(cfg).run()
    except (FileNotFoundError, RuntimeError, ValueError, OSError) as exc:
        logger.error("%s", exc)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
