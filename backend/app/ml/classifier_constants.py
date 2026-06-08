"""Classifier layout shared by inference (must match training data layout)."""

from __future__ import annotations

# Subfolder names under dataset/final_split/train (numeric prefix keeps Keras order stable).
# Order must equal ``sorted(names)`` — do not reorder without checking flow_from_directory.
SKIN_CLASS_DIRECTORY_NAMES: tuple[str, ...] = (
    "01_Healthy",
    "02_Atopic_Dermatitis_Photos",
    "03_Acne_And_Rosacea_Photos",
    "04_Fu_Ringworm",
    "05_Ba_Cellulitis",
    "06_Herpes_Hpv_And_Other_Stds_Photos",
    "07_Psoriasis_Pictures_Lichen_Planus_And_Related_Diseases",
    "08_Scabies_Lyme_Disease_And_Other_Infestations_And_Bites",
    "09_Urticaria_Hives",
    "10_Melanoma_Skin_Cancer_Nevi_And_Moles",
)

# User-facing labels (same index as softmax and as SKIN_CLASS_DIRECTORY_NAMES).
SKIN_CLASS_LABELS: tuple[str, ...] = (
    "Healthy",
    "Atopic Dermatitis",
    "Acne and Rosacea",
    "Fungal Ringworm",
    "Bacterial Cellulitis",
    "Herpes, HPV, and Other STDs",
    "Psoriasis, Lichen Planus, and Related Diseases",
    "Scabies, Lyme Disease, and Other Infestations and Bites",
    "Urticaria (Hives)",
    "Melanoma, Skin Cancer, Nevi, and Moles",
)

NUM_CLASSES: int = len(SKIN_CLASS_LABELS)
IMG_SHAPE: tuple[int, int, int] = (224, 224, 3)

FEATURE_LAYER_NAME: str = "dense_features"

# Last conv activation inside EfficientNet-B0 (Grad-CAM target per .cursorrules).
GRADCAM_LAYER_NAME: str = "top_activation"

# Stable `disease_info.disease_code` values aligned with classifier label indices.
SKIN_CLASS_DISEASE_CODES: tuple[str, ...] = (
    "healthy",
    "atopic_dermatitis",
    "acne_and_rosacea",
    "fungal_ringworm",
    "bacterial_cellulitis",
    "herpes_hpv_and_other_stds",
    "psoriasis_lichen_and_related",
    "scabies_lyme_and_infestations",
    "urticaria_hives",
    "melanoma_skin_cancer_nevi_and_moles",
)


def disease_code_for_label(label: str) -> str | None:
    """Map a classifier label to the seeded `disease_info` primary key."""
    try:
        index = SKIN_CLASS_LABELS.index(label)
    except ValueError:
        return None
    return SKIN_CLASS_DISEASE_CODES[index]
