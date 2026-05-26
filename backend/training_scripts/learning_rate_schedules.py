"""Learning-rate schedules for two-phase EfficientNet training."""

from __future__ import annotations

import tensorflow as tf  # type: ignore[reportMissingImports]
from tensorflow.keras import optimizers  # type: ignore[reportMissingImports]


class WarmUpCosineDecay(tf.keras.optimizers.schedules.LearningRateSchedule):
    """Linear warmup followed by cosine decay to ``alpha * initial_learning_rate``."""

    def __init__(
        self,
        initial_learning_rate: float,
        warmup_steps: int,
        decay_steps: int,
        *,
        alpha: float = 0.1,
        name: str | None = None,
    ) -> None:
        super().__init__()
        self.initial_learning_rate = float(initial_learning_rate)
        self.warmup_steps = int(max(0, warmup_steps))
        self.decay_steps = int(max(1, decay_steps))
        self.alpha = float(alpha)
        self._cosine_decay = optimizers.schedules.CosineDecay(
            initial_learning_rate=self.initial_learning_rate,
            decay_steps=self.decay_steps,
            alpha=self.alpha,
        )
        self.name = name or "WarmUpCosineDecay"

    def __call__(self, step):
        step_f = tf.cast(step, tf.float32)
        initial_lr = tf.cast(self.initial_learning_rate, tf.float32)
        warmup_steps = tf.cast(self.warmup_steps, tf.float32)

        if self.warmup_steps <= 0:
            return self._cosine_decay(step_f)

        warmup_lr = initial_lr * (step_f / tf.maximum(warmup_steps, 1.0))
        decay_lr = self._cosine_decay(step_f - warmup_steps)
        return tf.cond(step_f < warmup_steps, lambda: warmup_lr, lambda: decay_lr)

    def get_config(self) -> dict:
        return {
            "initial_learning_rate": self.initial_learning_rate,
            "warmup_steps": self.warmup_steps,
            "decay_steps": self.decay_steps,
            "alpha": self.alpha,
            "name": self.name,
        }
