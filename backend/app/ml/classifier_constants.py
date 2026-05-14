"""Classifier layout shared by inference (must match training data layout)."""

from __future__ import annotations

# Keras ImageDataGenerator assigns class indices by alphanumeric folder order under
# dataset/final_split/train (short names from FOLDER_MAPPING keys).
SKIN_CLASS_LABELS: tuple[str, ...] = (
    "Acne",
    "Atopic Dermatitis",
    "Bacterial Infections",
    "Eczema",
    "Fungal Infections",
    "Human Papillomavirus",
    "Melanoma",
    "Psoriasis",
)

NUM_CLASSES: int = len(SKIN_CLASS_LABELS)
IMG_SHAPE: tuple[int, int, int] = (224, 224, 3)

FEATURE_LAYER_NAME: str = "dense_features"
