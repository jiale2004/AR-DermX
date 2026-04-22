import logging
import pickle

import tensorflow as tf  # type: ignore[reportMissingImports]
from tensorflow.keras import callbacks, losses, optimizers  # type: ignore[reportMissingImports]

from config import BEST_LR, FINE_TUNE_LR, HISTORY_PATH, MODELS_DIR, WEIGHTS_PATH
from dataset_manager import DatasetManager
from model_builder import ModelBuilder


def configure_gpu() -> None:
    gpus = tf.config.list_physical_devices("GPU")
    if not gpus:
        print("GPU not detected. Using CPU for training.")
        return
    try:
        for gpu in gpus:
            tf.config.experimental.set_memory_growth(gpu, True)
        print(f"GPU Support: {len(gpus)} device(s) active.")
    except RuntimeError as exc:
        print(f"GPU Configuration Error: {exc}")


configure_gpu()

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def _merge_histories(*histories):
    merged: dict[str, list] = {}
    for hist in histories:
        if not hist:
            continue
        for key, values in hist.items():
            merged.setdefault(key, []).extend(values)
    return merged


def main():
    MODELS_DIR.mkdir(exist_ok=True, parents=True)

    train_gen, val_gen = DatasetManager.get_data_generators()
    class_weights = DatasetManager.get_class_weights(train_gen)

    history_phase2 = None

    if WEIGHTS_PATH.exists():
        logger.info(f"Existing weights found: {WEIGHTS_PATH.name}. Skipping Phase 2.")
    else:
        logger.info("PHASE 2: Training classification head (frozen base)")
        model = ModelBuilder.create_model(BEST_LR, trainable=False)
        history_phase2 = model.fit(
            train_gen,
            validation_data=val_gen,
            epochs=15,
            class_weight=class_weights,
            callbacks=[
                callbacks.ModelCheckpoint(
                    str(WEIGHTS_PATH),
                    monitor="val_accuracy",
                    save_best_only=True,
                    save_weights_only=True,
                ),
                callbacks.ReduceLROnPlateau(
                    monitor="val_loss", patience=3, factor=0.5, verbose=1
                ),
            ],
        ).history

    logger.info("PHASE 3: Full network unfreezing")
    model = ModelBuilder.create_model(BEST_LR, trainable=False)
    try:
        model.load_weights(str(WEIGHTS_PATH))
        logger.info("Weights loaded successfully.")
    except Exception as exc:
        logger.error(f"Failed to load weights: {exc}")
        return

    base_model = model.layers[1]
    base_model.trainable = True

    model.compile(
        optimizer=optimizers.Adam(FINE_TUNE_LR),
        loss=losses.CategoricalCrossentropy(label_smoothing=0.1),
        metrics=["accuracy"],
    )

    logger.info("Commencing fine-tuning...")
    history_phase3 = model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=30,
        class_weight=class_weights,
        callbacks=[
            callbacks.ModelCheckpoint(
                str(WEIGHTS_PATH),
                monitor="val_accuracy",
                save_best_only=True,
                save_weights_only=True,
            ),
            callbacks.EarlyStopping(
                monitor="val_loss", patience=6, restore_best_weights=True, verbose=1
            ),
            callbacks.ReduceLROnPlateau(
                monitor="val_loss", patience=2, factor=0.2, min_lr=1e-7, verbose=1
            ),
        ],
    ).history

    merged = _merge_histories(history_phase2, history_phase3)
    if merged:
        with open(HISTORY_PATH, "wb") as f:
            pickle.dump(merged, f)
        logger.info(f"Training history saved to {HISTORY_PATH}")

    logger.info("Process finished successfully.")


if __name__ == "__main__":
    main()
