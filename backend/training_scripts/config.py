from pathlib import Path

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

# Training history lives in its own directory, separate from model weights
LOGS_DIR = BASE_DIR / "logs"
HISTORY_PATH = LOGS_DIR / "training_history.pkl"

PDF_PATH = Path.home() / "Downloads" / "AR-DermX_Evaluation.pdf"

# Model and Training Config
IMG_SHAPE = (224, 224, 3)
BATCH_SIZE = 64
BEST_LR = 2.8e-4
FINE_TUNE_LR = 1e-5

# ImageDataGenerator prefetch (threads; multiprocessing disabled because train
# preprocessing uses TensorFlow, which is unsafe to fork in worker processes).
DATA_LOADER_WORKERS = 8
DATA_LOADER_USE_MULTIPROCESSING = False
DATA_LOADER_MAX_QUEUE_SIZE = 32

# Data preparation: cap each merged class before 70/20/10 split (train/val/test).
IMAGES_PER_CLASS = 6500
SAMPLING_SEED = 1337

# Processed folder name -> raw dataset folder names (many-to-one merge).
# Raw names must match disk (case-insensitive); "Ba  Cellulitis" keeps the double space.
CLASS_RAW_FOLDERS: dict[str, list[str]] = {
    "01_Healthy": ["Healthy"],
    "02_Acne_And_Rosacea": ["Acne And Rosacea Photos"],
    "03_Eczema_Atopic_Dermatitis": ["Eczema Photos", "Atopic Dermatitis Photos"],
    "04_Bacterial_Infections": [
        "Cellulitis Impetigo And Other Bacterial Infections",
        "Ba Impetigo",
        "Ba  Cellulitis",
    ],
    "05_Fungal_Infections": [
        "Tinea Ringworm Candidiasis And Other Fungal Infections",
        "Fu Athlete Foot",
        "Fu Nail Fungus",
        "Fu Ringworm",
        "Nail Fungus And Other Nail Disease",
    ],
    "06_Viral_Infections": [
        "Herpes Hpv And Other Stds Photos",
        "Vi Chickenpox",
        "Vi Shingles",
        "Warts Molluscum And Other Viral Infections",
    ],
    "07_Psoriasis_Lichen_Planus": [
        "Psoriasis Pictures Lichen Planus And Related Diseases",
    ],
    "08_Benign": [
        "Benign",
        "Seborrheic Keratoses And Other Benign Tumors",
    ],
    "09_Malignant": ["Malignant"],
    "10_Pigmentation_Disorders": [
        "Light Diseases And Disorders Of Pigmentation",
    ],
}

# Must match len(SKIN_CLASS_LABELS) in app.ml.classifier_constants
NUM_CLASSES = len(CLASS_RAW_FOLDERS)
