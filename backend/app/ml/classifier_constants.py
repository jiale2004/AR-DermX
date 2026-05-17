"""Classifier layout shared by inference (must match training data layout)."""

from __future__ import annotations

# Subfolder names under dataset/final_split/train (prefix 01–10 keeps Keras order stable).
# Order must equal ``sorted(names)`` — do not reorder without checking flow_from_directory.
SKIN_CLASS_DIRECTORY_NAMES: tuple[str, ...] = (
    "01_Healthy",
    "02_Acne_And_Rosacea",
    "03_Eczema_Atopic_Dermatitis",
    "04_Bacterial_Infections",
    "05_Fungal_Infections",
    "06_Viral_Infections",
    "07_Psoriasis_Lichen_Planus",
    "08_Benign",
    "09_Malignant",
    "10_Pigmentation_Disorders",
)

# User-facing labels (same index as softmax and as SKIN_CLASS_DIRECTORY_NAMES).
SKIN_CLASS_LABELS: tuple[str, ...] = (
    "Healthy",
    "Acne and Rosacea",
    "Eczema and Atopic Dermatitis",
    "Bacterial Infections",
    "Fungal Infections",
    "Viral Infections",
    "Psoriasis and Lichen Planus",
    "Benign",
    "Malignant",
    "Pigmentation Disorders",
)

NUM_CLASSES: int = len(SKIN_CLASS_LABELS)
IMG_SHAPE: tuple[int, int, int] = (224, 224, 3)

FEATURE_LAYER_NAME: str = "dense_features"
