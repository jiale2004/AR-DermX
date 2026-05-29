"""Classifier layout shared by inference (must match training data layout)."""

from __future__ import annotations

# Subfolder names under dataset/final_split/train (numeric prefix keeps Keras order stable).
# Order must equal ``sorted(names)`` — do not reorder without checking flow_from_directory.
SKIN_CLASS_DIRECTORY_NAMES: tuple[str, ...] = (
    "01_Acne_And_Rosacea_Photos",
    "02_Actinic_Keratosis_Basal_Cell_Carcinoma_And_Other_Malignant_Lesions",
    "03_Atopic_Dermatitis_Photos",
    "04_Ba_Cellulitis",
    "05_Ba_Impetigo",
    "06_Benign",
    "07_Bullous_Disease_Photos",
    "08_Cellulitis_Impetigo_And_Other_Bacterial_Infections",
    "09_Eczema_Photos",
    "10_Exanthems_And_Drug_Eruptions",
    "11_Fu_Athlete_Foot",
    "12_Fu_Nail_Fungus",
    "13_Fu_Ringworm",
    "14_Hair_Loss_Photos_Alopecia_And_Other_Hair_Diseases",
    "15_Healthy",
    "16_Herpes_Hpv_And_Other_Stds_Photos",
    "17_Light_Diseases_And_Disorders_Of_Pigmentation",
    "18_Lupus_And_Other_Connective_Tissue_Diseases",
    "19_Malignant",
    "20_Melanoma_Skin_Cancer_Nevi_And_Moles",
    "21_Nail_Fungus_And_Other_Nail_Disease",
    "22_Pa_Cutaneous_Larva_Migrans",
    "23_Poison_Ivy_Photos_And_Other_Contact_Dermatitis",
    "24_Psoriasis_Pictures_Lichen_Planus_And_Related_Diseases",
    "25_Rashes",
    "26_Scabies_Lyme_Disease_And_Other_Infestations_And_Bites",
    "27_Seborrheic_Keratoses_And_Other_Benign_Tumors",
    "28_Systemic_Disease",
    "29_Tinea_Ringworm_Candidiasis_And_Other_Fungal_Infections",
    "30_Urticaria_Hives",
    "31_Vascular_Tumors",
    "32_Vasculitis_Photos",
    "33_Vi_Chickenpox",
    "34_Vi_Shingles",
    "35_Warts_Molluscum_And_Other_Viral_Infections",
)

# User-facing labels (same index as softmax and as SKIN_CLASS_DIRECTORY_NAMES).
SKIN_CLASS_LABELS: tuple[str, ...] = (
    "Acne and Rosacea",
    "Actinic Keratosis, Basal Cell Carcinoma, and Other Malignant Lesions",
    "Atopic Dermatitis",
    "Bacterial Cellulitis",
    "Bacterial Impetigo",
    "Benign",
    "Bullous Disease",
    "Cellulitis, Impetigo, and Other Bacterial Infections",
    "Eczema",
    "Exanthems and Drug Eruptions",
    "Fungal Athlete Foot",
    "Fungal Nail Fungus",
    "Fungal Ringworm",
    "Hair Loss, Alopecia, and Other Hair Diseases",
    "Healthy",
    "Herpes, HPV, and Other STDs",
    "Light Diseases and Disorders of Pigmentation",
    "Lupus and Other Connective Tissue Diseases",
    "Malignant",
    "Melanoma, Skin Cancer, Nevi, and Moles",
    "Nail Fungus and Other Nail Disease",
    "Cutaneous Larva Migrans",
    "Poison Ivy and Other Contact Dermatitis",
    "Psoriasis, Lichen Planus, and Related Diseases",
    "Rashes",
    "Scabies, Lyme Disease, and Other Infestations and Bites",
    "Seborrheic Keratoses and Other Benign Tumors",
    "Systemic Disease",
    "Tinea, Ringworm, Candidiasis, and Other Fungal Infections",
    "Urticaria Hives",
    "Vascular Tumors",
    "Vasculitis",
    "Viral Chickenpox",
    "Viral Shingles",
    "Warts, Molluscum, and Other Viral Infections",
)

NUM_CLASSES: int = len(SKIN_CLASS_LABELS)
IMG_SHAPE: tuple[int, int, int] = (224, 224, 3)

FEATURE_LAYER_NAME: str = "dense_features"
