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
# Default training run code (weights: ``{run_id}.weights.h5`` under MODELS_DIR).
DEFAULT_RUN_ID = "run004"
# Keras 3 ModelCheckpoint(save_weights_only=True) requires "*.weights.h5"
WEIGHTS_FILE = f"{DEFAULT_RUN_ID}.weights.h5"
WEIGHTS_PATH = MODELS_DIR / WEIGHTS_FILE
OPTUNA_BEST_HPARAMS_PATH = MODELS_DIR / "optuna_best_hparams.json"
# Written after each successful training run; used for eval/inference architecture match.
ACTIVE_TRAINING_HPARAMS_PATH = MODELS_DIR / "active_training_hparams.json"
RUN_004_HPARAMS_PATH = Path(__file__).parent / "hparams" / "run_004_triage10_hparams.json"
TRAINING_MANIFEST_PATH = MODELS_DIR / "training_run_manifest.json"

# Training history lives in its own directory, separate from model weights
LOGS_DIR = BASE_DIR / "logs"
HISTORY_PATH = LOGS_DIR / f"{DEFAULT_RUN_ID}_training_history.pkl"

PDF_PATH = Path.home() / "Downloads" / "AR-DermX_Evaluation.pdf"

# Model and Training Config
IMG_SHAPE = (224, 224, 3)
BATCH_SIZE = 64
BEST_LR = 2.8e-4
FINE_TUNE_LR = 1e-5

# Data preparation keeps all valid source images, then applies a 70/20/10 split.
SAMPLING_SEED = 1337
TRAINING_SEED = 1337

# Run 004: 10 WHO/triage-aligned raw folders (one folder = one class). Order is fixed for indices 01–10.
RAW_CLASS_FOLDERS: tuple[str, ...] = (
    "Healthy",
    "Atopic Dermatitis Photos",
    "Acne And Rosacea Photos",
    "Fu Ringworm",
    "Ba Cellulitis",
    "Herpes Hpv And Other Stds Photos",
    "Psoriasis Pictures Lichen Planus And Related Diseases",
    "Scabies Lyme Disease And Other Infestations And Bites",
    "Urticaria Hives",
    "Melanoma Skin Cancer Nevi And Moles",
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
