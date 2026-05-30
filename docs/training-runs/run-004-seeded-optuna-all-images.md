# Run 004 — Seeded Optuna on all available images

| Field | Value |
|-------|--------|
| **Run ID** | 004 |
| **Date planned** | 2026-05-29 |
| **Status** | planned |
| **Host** | Lumiere `gpu-4c-l4-1g` |
| **Git commit** | Fill with `git rev-parse --short HEAD` on Lumiere |
| **Entry command** | `python start_process.py --fresh --drop-history --optuna-trials 120 --optuna-storage sqlite:///../models/run004_optuna.db --optuna-study-name run004_seeded_all_classes --seed 1337` |

## Goal

Run a reproducible Optuna search and full EfficientNet-B0 training on every configured raw dataset class separately, using all valid images instead of capping each class at 6,500 images.

## Fixed Direction

- Use one raw dataset folder as one target class.
- Do not merge related diseases into the previous 10-category layout.
- Do not remove weak classes such as Psoriasis, Benign, or Pigmentation.
- Use all valid raw images discovered under the configured source folders.
- Split the rebuilt dataset with the same 70 / 20 / 10 ratio.

## Pipeline Changes Before Run

| Area | Change |
|------|--------|
| Dataset cap | Removed fixed `IMAGES_PER_CLASS = 6500` cap |
| Class layout | Replaced 10 merged classes with 35 separate raw-folder classes |
| Filtering | `DatasetManager.filter_raw_data()` validates raw class folders and counts image files only |
| Split | Directly splits `dataset/raw` into `dataset/final_split` using 70 / 20 / 10 |
| Raw-to-split transfer | Copies files from `raw` into `final_split` with `shutil.copy2` |
| Validation | Split copies only PIL-valid images; prune `final_split` once if you used `--skip-prune-invalid-images` and see `UnidentifiedImageError` |
| Truncated JPEGs | `PIL.ImageFile.LOAD_TRUNCATED_IMAGES` enabled during training as a secondary safeguard |
| Optuna safety | Pipeline stops if Optuna cannot save valid hparams, avoiding stale/default hparams |
| Seed | Added `TRAINING_SEED = 1337` |
| Reproducibility | Added `seed_manager.py` to seed Python, NumPy, TensorFlow, and TensorFlow random state |
| Generators | Keras train/val generators receive the active seed |
| Optuna | Uses `optuna.samplers.TPESampler(seed=seed)` |
| Optuna handoff | New `optuna_best_hparams.json` is explicitly passed to the full training step |
| Fresh run behavior | `--fresh` removes old weights before pipeline state detection |
| Report | `visualize.py` now includes validation and test classification sections |

## Class Layout

Run 004 trains 35 output classes:

| Index | Class directory |
|-------|-----------------|
| 01 | `01_Acne_And_Rosacea_Photos` |
| 02 | `02_Actinic_Keratosis_Basal_Cell_Carcinoma_And_Other_Malignant_Lesions` |
| 03 | `03_Atopic_Dermatitis_Photos` |
| 04 | `04_Ba_Cellulitis` |
| 05 | `05_Ba_Impetigo` |
| 06 | `06_Benign` |
| 07 | `07_Bullous_Disease_Photos` |
| 08 | `08_Cellulitis_Impetigo_And_Other_Bacterial_Infections` |
| 09 | `09_Eczema_Photos` |
| 10 | `10_Exanthems_And_Drug_Eruptions` |
| 11 | `11_Fu_Athlete_Foot` |
| 12 | `12_Fu_Nail_Fungus` |
| 13 | `13_Fu_Ringworm` |
| 14 | `14_Hair_Loss_Photos_Alopecia_And_Other_Hair_Diseases` |
| 15 | `15_Healthy` |
| 16 | `16_Herpes_Hpv_And_Other_Stds_Photos` |
| 17 | `17_Light_Diseases_And_Disorders_Of_Pigmentation` |
| 18 | `18_Lupus_And_Other_Connective_Tissue_Diseases` |
| 19 | `19_Malignant` |
| 20 | `20_Melanoma_Skin_Cancer_Nevi_And_Moles` |
| 21 | `21_Nail_Fungus_And_Other_Nail_Disease` |
| 22 | `22_Pa_Cutaneous_Larva_Migrans` |
| 23 | `23_Poison_Ivy_Photos_And_Other_Contact_Dermatitis` |
| 24 | `24_Psoriasis_Pictures_Lichen_Planus_And_Related_Diseases` |
| 25 | `25_Rashes` |
| 26 | `26_Scabies_Lyme_Disease_And_Other_Infestations_And_Bites` |
| 27 | `27_Seborrheic_Keratoses_And_Other_Benign_Tumors` |
| 28 | `28_Systemic_Disease` |
| 29 | `29_Tinea_Ringworm_Candidiasis_And_Other_Fungal_Infections` |
| 30 | `30_Urticaria_Hives` |
| 31 | `31_Vascular_Tumors` |
| 32 | `32_Vasculitis_Photos` |
| 33 | `33_Vi_Chickenpox` |
| 34 | `34_Vi_Shingles` |
| 35 | `35_Warts_Molluscum_And_Other_Viral_Infections` |

## Data Setup

Before running on Lumiere, preserve the previous prepared data folders:

```bash
cd ~/AR-DermX/backend/dataset
mv processed processed_old
mv final_split final_split_old
```

If either folder has already been renamed or does not exist, skip that specific `mv`.

The next full pipeline run will rebuild:

- `backend/dataset/final_split/train`
- `backend/dataset/final_split/val`
- `backend/dataset/final_split/test`

`backend/dataset/processed` is no longer used for Run 004. The split is created directly from `backend/dataset/raw`.

## If Data Preparation Is Already Running Slowly

Stop the current process before pulling this update, because the older Run 004 code used `processed` as a staging folder.

Then clean partial outputs and rerun:

```bash
cd ~/AR-DermX/backend/dataset
rm -rf final_split

cd ~/AR-DermX/backend/training_scripts
git pull
source ../.venv-hpc/bin/activate
```

After the update, data preparation copies raw images directly into `final_split` (full file copies, not hard links).

If Optuna fails with `OSError: image file is truncated` or `PIL.UnidentifiedImageError`, stop Optuna and prune `final_split` before restarting:

```bash
cd ~/AR-DermX/backend/training_scripts
git pull
source ../.venv-hpc/bin/activate
python start_process.py --prune-invalid-images
```

The normal Run 004 command also prunes invalid split images automatically before Optuna starts. After a successful prune, add `--skip-prune-invalid-images` to avoid rescanning the full split.

## Command

Run from `backend/training_scripts`:

```bash
cd ~/AR-DermX/backend/training_scripts
source ../.venv-hpc/bin/activate

python start_process.py \
  --fresh \
  --drop-history \
  --optuna-trials 120 \
  --optuna-storage sqlite:///../models/run004_optuna.db \
  --optuna-study-name run004_seeded_all_classes \
  --seed 1337 \
  --skip-prune-invalid-images
```

Optional deterministic TensorFlow ops:

```bash
python start_process.py \
  --fresh \
  --drop-history \
  --optuna-trials 120 \
  --optuna-storage sqlite:///../models/run004_optuna.db \
  --optuna-study-name run004_seeded_all_classes \
  --seed 1337 \
  --skip-prune-invalid-images \
  --deterministic-ops
```

Use `--deterministic-ops` only if repeatability is more important than speed.

## Optuna

| Field | Value |
|-------|--------|
| Trials | 120 |
| Storage | `sqlite:///../models/run004_optuna.db` |
| Study name | `run004_seeded_all_classes` |
| Sampler | `TPESampler(seed=1337)` |
| Batch sizes | Optuna searches `64`, `128`, and `256` |
| Objective | Validation accuracy from shortened trial training |
| Output hparams | `backend/models/optuna_best_hparams.json` |

The full training step should use the newly written `optuna_best_hparams.json`, even if an older `active_training_hparams.json` exists.

## Training Config

| Setting | Value |
|---------|--------|
| Model | EfficientNet-B0 (ImageNet) |
| Input size | 224 x 224 |
| Classes | 35 |
| Images per class before split | All valid images found, not capped |
| Split | 70 / 20 / 10 |
| Batch size | Optuna-selected from `64`, `128`, `256` |
| MixUp | Optuna-selected |
| Warmup epochs | Optuna-selected |
| Augmentation | Optuna-selected rotation / vertical flip, plus existing train augmentation |
| Class weighting | Balanced class weights plus Optuna-selected weak-class multiplier |

## Pre-Run Checklist

- Run `git pull` on Lumiere after committing/pushing these changes.
- Confirm old data folders are preserved as `processed_old` and `final_split_old`.
- Confirm raw data still exists at `backend/dataset/raw`.
- Confirm `optuna>=3.6.0` is installed through `backend/requirements.txt`.
- Confirm enough disk space for the full uncapped processed and split datasets.
- Confirm `backend/models/best_weights_b0.weights.h5` can be replaced by this run.

## Expected Artifacts

| Artifact | Path |
|----------|------|
| Optuna DB | `backend/models/run004_optuna.db` |
| Best Optuna hparams | `backend/models/optuna_best_hparams.json` |
| Active hparams after full train | `backend/models/active_training_hparams.json` |
| Best weights | `backend/models/best_weights_b0.weights.h5` |
| Training history | `backend/logs/training_history.pkl` |
| Evaluation PDF | `backend/logs/Evaluation_Report_b0*.pdf` |

## Report Checks

The generated PDF should include:

- Validation performance summary
- Validation per-class classification report
- Validation count confusion matrix
- Validation normalized confusion matrix
- Test performance summary
- Test per-class classification report
- Test count confusion matrix
- Test normalized confusion matrix
- Validation ROC / PR / t-SNE / learning curves

## Results

Fill after completion.

| Metric | Value |
|--------|--------|
| Optuna best short-trial val accuracy | |
| Full train validation accuracy | |
| Full train validation macro F1 | |
| Full train test accuracy | |
| Full train test macro F1 | |
| Report PDF | |

### Per-Class Notes

Track weak-class movement especially:

| Class | Val recall | Test recall | Notes |
|-------|------------|-------------|-------|
| 02_Actinic_Keratosis_Basal_Cell_Carcinoma_And_Other_Malignant_Lesions | | | |
| 03_Atopic_Dermatitis_Photos | | | |
| 09_Eczema_Photos | | | |
| 17_Light_Diseases_And_Disorders_Of_Pigmentation | | | |
| 20_Melanoma_Skin_Cancer_Nevi_And_Moles | | | |
| 24_Psoriasis_Pictures_Lichen_Planus_And_Related_Diseases | | | |
| 27_Seborrheic_Keratoses_And_Other_Benign_Tumors | | | |
| 29_Tinea_Ringworm_Candidiasis_And_Other_Fungal_Infections | | | |

## Comparison Targets

| Run | Val acc | Test acc | Notes |
|-----|---------|----------|-------|
| 002 | 81.52% | 77.12% | Best production baseline |
| 003 | 78.15% | 74.03% | Regressed |
| 004 | | | Seeded Optuna + all available images |

## Next Experiment

If Run 004 improves weak-class recall or test macro F1, keep its data split and hparams as the new baseline. If it regresses, inspect whether the uncapped class imbalance hurt minority classes before moving to HSV/CIELAB, patching, or SLIC preprocessing.
