import logging

from tensorflow.keras import layers, losses, models, optimizers, regularizers  # type: ignore[reportMissingImports]
from tensorflow.keras.applications import EfficientNetB0  # type: ignore[reportMissingImports]

from config import IMG_SHAPE, NUM_CLASSES

logger = logging.getLogger(__name__)


class ModelBuilder:
    """Single source of truth for the AR-DermX classifier architecture.

    Both training scripts and the evaluation script must build the model
    through this class to guarantee weights-only loads align correctly.
    """

    FEATURE_LAYER_NAME = "dense_features"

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
            optimizer=optimizers.Adam(lr),
            loss=losses.CategoricalCrossentropy(label_smoothing=label_smoothing),
            metrics=["accuracy"],
        )
        return model
