"""MixUp wrapper for Keras directory-flow training generators."""

from __future__ import annotations

import numpy as np


class MixUpGenerator:
    """Applies MixUp to batches from an underlying image generator.

    When ``alpha <= 0``, batches pass through unchanged (MixUp disabled).
    """

    def __init__(self, generator, *, alpha: float) -> None:
        self._generator = generator
        self._alpha = float(alpha)

    @property
    def alpha(self) -> float:
        return self._alpha

    def __len__(self) -> int:
        return len(self._generator)

    def __getitem__(self, index: int):
        batch_x, batch_y = self._generator[index]
        if self._alpha <= 0.0:
            return batch_x, batch_y

        batch_size = len(batch_x)
        if batch_size < 2:
            return batch_x, batch_y

        lam = np.random.beta(self._alpha, self._alpha)
        perm = np.random.permutation(batch_size)
        mixed_x = lam * batch_x + (1.0 - lam) * batch_x[perm]
        mixed_y = lam * batch_y + (1.0 - lam) * batch_y[perm]
        return mixed_x, mixed_y

    def on_epoch_end(self) -> None:
        if hasattr(self._generator, "on_epoch_end"):
            self._generator.on_epoch_end()

    def __getattr__(self, name: str):
        return getattr(self._generator, name)
