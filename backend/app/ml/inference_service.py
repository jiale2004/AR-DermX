"""
Loads TensorFlow models and runs inference. Kept separate from FastAPI routers
and DB models for a clear OOP boundary.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, List, Optional, Tuple


from app.core.config import get_settings
from app.ml.classifier_constants import (
    FEATURE_LAYER_NAME,
    IMG_SHAPE,
    NUM_CLASSES,
    SKIN_CLASS_LABELS,
)

logger = logging.getLogger(__name__)


class SkinInferenceService:
    """
    Service object responsible for model lifecycle and forward passes.

    Builds EfficientNet-B0 with the same backbone stem and head layout as
    ``training_scripts.model_builder.ModelBuilder`` (ImageNet stem, including
    the extra Rescaling layer Keras attaches when ``weights="imagenet"``), then
    loads the run weights from the training manifest / settings. Architecture
    hyperparameters (dropout widths, dense units, L2) are read from
    ``active_training_hparams.json`` or ``optuna_best_hparams.json`` beside the
    weights file when present; otherwise training defaults are used.
    """

    _ACTIVE_HPARAM_JSON_NAME = "active_training_hparams.json"
    _HPARAM_JSON_NAME = "optuna_best_hparams.json"

    def __init__(self) -> None:
        self._settings = get_settings()
        self._model = None
        self._weights_path: Optional[str] = None

    @property
    def weights_path(self) -> str:
        base = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", self._settings.models_dir)
        )
        manifest_path = os.path.join(base, "training_run_manifest.json")
        if os.path.isfile(manifest_path):
            try:
                with open(manifest_path, encoding="utf-8") as handle:
                    data = json.load(handle)
                weights_file = data.get("weights_file")
                if weights_file:
                    candidate = os.path.join(base, weights_file)
                    if os.path.isfile(candidate):
                        return candidate
            except (OSError, json.JSONDecodeError, TypeError) as exc:
                logger.warning("Could not read training_run_manifest.json: %s", exc)
        return os.path.join(base, self._settings.h5_weights_file)

    def load(self) -> None:
        """Load weights into an EfficientNet-B0 classifier graph."""
        path = self.weights_path
        if not os.path.isfile(path):
            logger.warning("Classifier weights not found at %s; inference disabled.", path)
            self._model = None
            self._weights_path = None
            return

        try:
            from tensorflow.keras import layers, models, regularizers  # noqa: PLC0415
            from tensorflow.keras.applications import EfficientNetB0  # noqa: PLC0415
        except Exception as exc:
            logger.exception(
                "TensorFlow import failed; scan inference disabled until TensorFlow is fixed."
            )
            self._model = None
            self._weights_path = None
            return

        hparams = self._architecture_hyperparameters(os.path.dirname(path))
        # Must match ModelBuilder: Keras EfficientNetB0(weights="imagenet") includes
        # an extra stem Rescaling layer that weights=None omits. Building with
        # weights=None loads run checkpoints but changes the forward graph and
        # silently drops test accuracy (Run004: 96.94% -> 93.36%).
        try:
            base_model = EfficientNetB0(
                weights="imagenet",
                include_top=False,
                input_shape=IMG_SHAPE,
            )
        except ValueError as exc:
            logger.error(
                "EfficientNet ImageNet stem failed to initialize (%s). "
                "Refusing weights=None fallback because it mismatches the "
                "training graph. Fix ~/.keras/models/ ImageNet cache or network, "
                "then reload.",
                exc,
            )
            self._model = None
            self._weights_path = None
            return

        base_model.trainable = False
        inputs = layers.Input(shape=IMG_SHAPE)
        x = base_model(inputs, training=False)
        x = layers.GlobalAveragePooling2D()(x)
        x = layers.BatchNormalization()(x)
        x = layers.Dropout(float(hparams["dropout_after_gap"]))(x)
        x = layers.Dense(
            int(hparams["dense_units"]),
            activation="relu",
            kernel_regularizer=regularizers.l2(float(hparams["l2_reg"])),
            name=FEATURE_LAYER_NAME,
        )(x)
        x = layers.Dropout(float(hparams["dropout_before_softmax"]))(x)
        outputs = layers.Dense(NUM_CLASSES, activation="softmax")(x)
        model = models.Model(inputs, outputs)

        try:
            model.load_weights(path)
        except Exception:
            logger.exception("Failed to load weights from %s", path)
            self._model = None
            self._weights_path = None
            return

        nested_count = len(base_model.layers)
        if nested_count < 238:
            logger.warning(
                "EfficientNet backbone has %s nested layers (expected >= 238 for "
                "the ImageNet stem used in training). Predictions may not match "
                "training/report metrics.",
                nested_count,
            )

        self._model = model
        self._weights_path = path
        logger.info(
            "Loaded skin classifier weights from %s (EfficientNet nested layers=%s)",
            path,
            nested_count,
        )

    def predict(self, preprocessed_batch: Any) -> List[Tuple[str, float]]:
        """
        Run classification on a preprocessed input batch.

        ``preprocessed_batch`` must match training: RGB 224x224 after
        ``tensorflow.keras.applications.efficientnet.preprocess_input``.
        """
        if self._model is None:
            return [("unloaded", 0.0)]

        import numpy as np  # noqa: PLC0415

        probs = self._model.predict(preprocessed_batch, verbose=0)
        probs = np.asarray(probs, dtype=np.float64)[0]
        return [(SKIN_CLASS_LABELS[i], float(probs[i])) for i in range(NUM_CLASSES)]

    def is_ready(self) -> bool:
        return self._model is not None

    @property
    def keras_model(self) -> Any:
        """Expose the loaded Keras model for batch evaluation (or ``None``)."""
        return self._model

    def _architecture_hyperparameters(self, models_dir: str) -> dict[str, float | int]:
        """Defaults align with ``TrainingHyperparams.defaults()``."""
        defaults: dict[str, float | int] = {
            "dropout_after_gap": 0.3,
            "dropout_before_softmax": 0.2,
            "dense_units": 256,
            "l2_reg": 0.0005,
        }
        for name in (self._ACTIVE_HPARAM_JSON_NAME, self._HPARAM_JSON_NAME):
            path = os.path.join(models_dir, name)
            if not os.path.isfile(path):
                continue
            try:
                with open(path, encoding="utf-8") as fh:
                    raw = json.load(fh)
            except (OSError, json.JSONDecodeError) as exc:
                logger.warning("Could not read %s (%s); trying next.", path, exc)
                continue
            out = dict(defaults)
            for key in defaults:
                if key in raw:
                    out[key] = raw[key]
            return out
        return defaults
