from pathlib import Path
import re

# Paths
BASE_DIR = Path(__file__).parent.parent
RAW_DIR = BASE_DIR / "dataset" / "raw"
INTERMEDIATE_DIR = BASE_DIR / "dataset" / "processed"
FINAL_DIR = BASE_DIR / "dataset" / "final_split"
TRAIN_DIR = FINAL_DIR / "train"
VAL_DIR = FINAL_DIR / "val"
TEST_DIR = FINAL_DIR / "test"
MODELS_DIR = BASE_DIR / "models"
# Keras 3 ModelCheckpoint(save_weights_only=True) requires "*.weights.h5"
WEIGHTS_FILE = "best_weights_b0.weights.h5"
WEIGHTS_PATH = MODELS_DIR / WEIGHTS_FILE
OPTUNA_BEST_HPARAMS_PATH = MODELS_DIR / "optuna_best_hparams.json"
# Written after each successful training run; used for eval/inference architecture match.
ACTIVE_TRAINING_HPARAMS_PATH = MODELS_DIR / "active_training_hparams.json"

# Training history lives in its own directory, separate from model weights
LOGS_DIR = BASE_DIR / "logs"
HISTORY_PATH = LOGS_DIR / "training_history.pkl"

PDF_PATH = Path.home() / "Downloads" / "AR-DermX_Evaluation.pdf"

# Model and Training Config
IMG_SHAPE = (224, 224, 3)
BATCH_SIZE = 64
BEST_LR = 2.8e-4
FINE_TUNE_LR = 1e-5

# Data preparation keeps all valid source images, then applies a 70/20/10 split.
SAMPLING_SEED = 1337
TRAINING_SEED = 1337

# One raw dataset folder per training class. Do not merge these for Run 004.
RAW_CLASS_FOLDERS: tuple[str, ...] = (
    "Acne And Rosacea Photos",
    "Actinic Keratosis Basal Cell Carcinoma And Other Malignant Lesions",
    "Atopic Dermatitis Photos",
    "Ba Cellulitis",
    "Ba Impetigo",
    "Benign",
    "Bullous Disease Photos",
    "Cellulitis Impetigo And Other Bacterial Infections",
    "Eczema Photos",
    "Exanthems And Drug Eruptions",
    "Fu Athlete Foot",
    "Fu Nail Fungus",
    "Fu Ringworm",
    "Hair Loss Photos Alopecia And Other Hair Diseases",
    "Healthy",
    "Herpes Hpv And Other Stds Photos",
    "Light Diseases And Disorders Of Pigmentation",
    "Lupus And Other Connective Tissue Diseases",
    "Malignant",
    "Melanoma Skin Cancer Nevi And Moles",
    "Nail Fungus And Other Nail Disease",
    "Pa Cutaneous Larva Migrans",
    "Poison Ivy Photos And Other Contact Dermatitis",
    "Psoriasis Pictures Lichen Planus And Related Diseases",
    "Rashes",
    "Scabies Lyme Disease And Other Infestations And Bites",
    "Seborrheic Keratoses And Other Benign Tumors",
    "Systemic Disease",
    "Tinea Ringworm Candidiasis And Other Fungal Infections",
    "Urticaria Hives",
    "Vascular Tumors",
    "Vasculitis Photos",
    "Vi Chickenpox",
    "Vi Shingles",
    "Warts Molluscum And Other Viral Infections",
)


def _class_directory_name(index: int, raw_folder_name: str) -> str:
    collapsed = "_".join(raw_folder_name.split())
    safe = re.sub(r"[^0-9a-zA-Z]+", "_", collapsed).strip("_")
    return f"{index:02d}_{safe}"


CLASS_RAW_FOLDERS: dict[str, list[str]] = {
    _class_directory_name(index, raw_name): [raw_name]
    for index, raw_name in enumerate(RAW_CLASS_FOLDERS, start=1)
}

# Must match len(SKIN_CLASS_LABELS) in app.ml.classifier_constants for deployed inference.
NUM_CLASSES = len(CLASS_RAW_FOLDERS)
