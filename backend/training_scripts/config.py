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
BATCH_SIZE = 32
NUM_CLASSES = 8
BEST_LR = 2.8e-4
FINE_TUNE_LR = 1e-5

# Folder Mapping
FOLDER_MAPPING = {
    "Acne": "Acne And Rosacea Photos",
    "Eczema": "Eczema Photos",
    "Atopic Dermatitis": "Atopic Dermatitis Photos",
    "Bacterial Infections": "Cellulitis Impetigo And Other Bacterial Infections",
    "Fungal Infections": "Tinea Ringworm Candidiasis And Other Fungal Infections",
    "Human Papillomavirus": "Herpes Hpv And Other Stds Photos",
    "Psoriasis": "Psoriasis Pictures Lichen Planus And Related Diseases",
    "Melanoma": "Melanoma Skin Cancer Nevi And Moles",
}
