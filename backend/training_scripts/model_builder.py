from tensorflow.keras import layers, losses, models, optimizers, regularizers  # type: ignore[reportMissingImports]
from tensorflow.keras.applications import EfficientNetB0  # type: ignore[reportMissingImports]

from config import IMG_SHAPE, NUM_CLASSES


class ModelBuilder:
    """Single source of truth for the AR-DermX classifier architecture.

    Both training scripts and the evaluation script must build the model
    through this class to guarantee weights-only loads align correctly.
    """

    FEATURE_LAYER_NAME = "dense_features"

    @staticmethod
    def create_model(lr, trainable=False, label_smoothing=0.1):
        base_model = EfficientNetB0(
            weights="imagenet",
            include_top=False,
            input_shape=IMG_SHAPE,
        )
        base_model.trainable = trainable
        if trainable:
            for layer in base_model.layers[:-30]:
                layer.trainable = False

        inputs = layers.Input(shape=IMG_SHAPE)
        x = base_model(inputs, training=False)
        x = layers.GlobalAveragePooling2D()(x)
        x = layers.BatchNormalization()(x)
        x = layers.Dropout(0.4)(x)
        x = layers.Dense(
            256,
            activation="relu",
            kernel_regularizer=regularizers.l2(0.001),
            name=ModelBuilder.FEATURE_LAYER_NAME,
        )(x)
        x = layers.Dropout(0.3)(x)
        outputs = layers.Dense(NUM_CLASSES, activation="softmax")(x)

        model = models.Model(inputs, outputs)
        model.compile(
            optimizer=optimizers.Adam(lr),
            loss=losses.CategoricalCrossentropy(label_smoothing=label_smoothing),
            metrics=["accuracy"],
        )
        return model
