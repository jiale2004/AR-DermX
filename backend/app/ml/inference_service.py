"""
Loads TensorFlow models and runs inference. Kept separate from FastAPI routers
and DB models for a clear OOP boundary.
"""

from __future__ import annotations

import os
from typing import Any, List, Optional, Tuple

from app.core.config import get_settings


class SkinInferenceService:
    """
    Service object responsible for model lifecycle and forward passes.
    Replace stubs with Keras `load_model` and preprocessing as your pipeline matures.
    """

    def __init__(self) -> None:
        self._settings = get_settings()
        self._model = None
        self._weights_path: Optional[str] = None

    @property
    def weights_path(self) -> str:
        base = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", self._settings.models_dir)
        )
        return os.path.join(base, self._settings.h5_weights_file)

    def load(self) -> None:
        """Load Keras/TensorFlow model from disk when weights are available."""
        path = self.weights_path
        if not os.path.isfile(path):
            # Scaffold: do not import tensorflow until weights exist in dev.
            return
        # Example:
        # from tensorflow import keras
        # self._model = keras.models.load_model(path)
        # self._weights_path = path
        self._weights_path = path

    def predict(self, preprocessed_batch: Any) -> List[Tuple[str, float]]:
        """
        Run classification on a preprocessed input batch.

        Returns list of (label, confidence) pairs (adjust to your head output).
        """
        if self._model is None:
            return [("unloaded", 0.0)]
        raise NotImplementedError("Wire model output tensors to label strings.")

    def is_ready(self) -> bool:
        return self._model is not None
