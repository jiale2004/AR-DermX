"""MixUp wrapper for Keras directory-flow training generators."""

from __future__ import annotations

import numpy as np

try:
    import keras

    _SequenceBase = keras.utils.Sequence
except ImportError:  # pragma: no cover
    from tensorflow.keras.utils import Sequence as _SequenceBase  # type: ignore[reportMissingImports]


class MixUpGenerator(_SequenceBase):
    """Applies MixUp to batches from an underlying ``Sequence`` / flow generator.

    Subclasses Keras ``Sequence`` so ``Model.fit()`` (Keras 3) accepts this loader.
    When ``alpha <= 0``, batches pass through unchanged (MixUp disabled).
    """

    def __init__(self, generator: _SequenceBase, *, alpha: float) -> None:
        super().__init__()
        self._generator = generator
        self._alpha = float(alpha)

    @property
    def alpha(self) -> float:
        return self._alpha

    def __len__(self) -> int:
        return len(self._generator)

    def __getitem__(self, index: int):
        batch_x, batch_y = self._generator[index]
        batch_x = np.asarray(batch_x)
        batch_y = np.asarray(batch_y)
        if self._alpha <= 0.0:
            return batch_x, batch_y

        batch_size = len(batch_x)
        if batch_size < 2:
            return batch_x, batch_y

        lam = float(np.random.beta(self._alpha, self._alpha))
        perm = np.random.permutation(batch_size)
        mixed_x = lam * batch_x + (1.0 - lam) * batch_x[perm]
        mixed_y = lam * batch_y + (1.0 - lam) * batch_y[perm]
        return np.asarray(mixed_x), np.asarray(mixed_y)

    def on_epoch_end(self) -> None:
        if hasattr(self._generator, "on_epoch_end"):
            self._generator.on_epoch_end()

    def __getattr__(self, name: str):
        return getattr(self._generator, name)
