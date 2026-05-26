import logging

import tensorflow as tf  # type: ignore[reportMissingImports]
from tensorflow.keras import layers, losses, models, optimizers, regularizers  # type: ignore[reportMissingImports]
from tensorflow.keras.applications import EfficientNetB0  # type: ignore[reportMissingImports]

from config import IMG_SHAPE, NUM_CLASSES
from learning_rate_schedules import WarmUpCosineDecay

logger = logging.getLogger(__name__)


class ModelBuilder:
    """Single source of truth for the AR-DermX classifier architecture.

    Both training scripts and the evaluation script must build the model
    through this class to guarantee weights-only loads align correctly.
    """

    FEATURE_LAYER_NAME = "dense_features"

    @staticmethod
    def build_optimizer(
        lr,
        *,
        lr_schedule="constant",
        steps_per_epoch=None,
        epochs=None,
        warmup_epochs=0,
    ):
        if lr_schedule == "cosine_decay" and steps_per_epoch and epochs:
            decay_steps = max(1, int(steps_per_epoch) * int(epochs))
            warmup_steps = max(0, int(warmup_epochs) * int(steps_per_epoch))
            if warmup_steps > 0:
                schedule = WarmUpCosineDecay(
                    initial_learning_rate=lr,
                    warmup_steps=warmup_steps,
                    decay_steps=decay_steps,
                    alpha=0.1,
                )
            else:
                schedule = optimizers.schedules.CosineDecay(
                    initial_learning_rate=lr,
                    decay_steps=decay_steps,
                    alpha=0.1,
                )
            return optimizers.Adam(learning_rate=schedule)
        return optimizers.Adam(lr)

    @staticmethod
    def build_loss(
        *,
        label_smoothing=0.1,
        focal_loss_enabled=False,
        focal_gamma=2.0,
        focal_alpha=0.25,
    ):
        if focal_loss_enabled:
            try:
                return losses.CategoricalFocalCrossentropy(
                    alpha=focal_alpha,
                    gamma=focal_gamma,
                    label_smoothing=label_smoothing,
                )
            except (AttributeError, TypeError):
                logger.warning(
                    "CategoricalFocalCrossentropy unavailable/incompatible; using local focal loss."
                )
                base_ce = losses.CategoricalCrossentropy(
                    label_smoothing=label_smoothing,
                    reduction="none",
                )

                def focal_loss(y_true, y_pred):
                    y_pred = tf.clip_by_value(
                        y_pred,
                        tf.keras.backend.epsilon(),
                        1.0 - tf.keras.backend.epsilon(),
                    )
                    ce = base_ce(y_true, y_pred)
                    p_t = tf.reduce_sum(y_true * y_pred, axis=-1)
                    return focal_alpha * tf.pow(1.0 - p_t, focal_gamma) * ce

                return focal_loss
        return losses.CategoricalCrossentropy(label_smoothing=label_smoothing)

    @staticmethod
    def create_model(
        lr,
        trainable=False,
        label_smoothing=0.1,
        dropout_after_gap=0.4,
        dropout_before_softmax=0.3,
        dense_units=256,
        l2_reg=0.001,
        unfreeze_top_n=30,
        lr_schedule="constant",
        steps_per_epoch=None,
        epochs=None,
        warmup_epochs=0,
        focal_loss_enabled=False,
        focal_gamma=2.0,
        focal_alpha=0.25,
    ):
        try:
            base_model = EfficientNetB0(
                weights="imagenet",
                include_top=False,
                input_shape=IMG_SHAPE,
            )
        except ValueError as exc:
            logger.warning(
                "EfficientNet ImageNet weights failed to load (%s). Using random initialization. "
                "Delete ~/.keras/models/ cached weights if this persists.",
                exc,
            )
            base_model = EfficientNetB0(
                weights=None,
                include_top=False,
                input_shape=IMG_SHAPE,
            )
        base_model.trainable = trainable
        if trainable:
            for layer in base_model.layers[:-unfreeze_top_n]:
                layer.trainable = False

        inputs = layers.Input(shape=IMG_SHAPE)
        x = base_model(inputs, training=False)
        x = layers.GlobalAveragePooling2D()(x)
        x = layers.BatchNormalization()(x)
        x = layers.Dropout(dropout_after_gap)(x)
        x = layers.Dense(
            dense_units,
            activation="relu",
            kernel_regularizer=regularizers.l2(l2_reg),
            name=ModelBuilder.FEATURE_LAYER_NAME,
        )(x)
        x = layers.Dropout(dropout_before_softmax)(x)
        outputs = layers.Dense(NUM_CLASSES, activation="softmax")(x)

        model = models.Model(inputs, outputs)
        model.compile(
            optimizer=ModelBuilder.build_optimizer(
                lr,
                lr_schedule=lr_schedule,
                steps_per_epoch=steps_per_epoch,
                epochs=epochs,
                warmup_epochs=warmup_epochs,
            ),
            loss=ModelBuilder.build_loss(
                label_smoothing=label_smoothing,
                focal_loss_enabled=focal_loss_enabled,
                focal_gamma=focal_gamma,
                focal_alpha=focal_alpha,
            ),
            metrics=["accuracy"],
        )
        return model
