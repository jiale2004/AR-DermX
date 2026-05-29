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

Run a reproducible Optuna search and full EfficientNet-B0 training on the full 10-class dataset, using all valid images available in each configured class instead of capping each class at 6,500 images.

## Fixed Direction

- Keep all current 10 target classes from `CLASS_RAW_FOLDERS`.
- Do not remove weak classes such as Psoriasis, Benign, or Pigmentation.
- Keep the current merged disease categories as separate target labels.
- Use all valid raw images discovered under the configured source folders.
- Split the rebuilt dataset with the same 70 / 20 / 10 ratio.

## Pipeline Changes Before Run

| Area | Change |
|------|--------|
| Dataset cap | Removed fixed `IMAGES_PER_CLASS = 6500` cap |
| Filtering | `DatasetManager.filter_raw_data()` now indexes all image files per configured raw source |
| Raw-to-processed transfer | Uses hard links where possible; falls back to `shutil.copy2` only when hard links fail |
| Validation | Expensive PIL validation is deferred until the existing pre-training split prune |
| Split | Still uses `splitfolders.ratio(..., ratio=(0.7, 0.2, 0.1))` |
| Split transfer | Uses `move=True` so `final_split` is built by moving processed hard links instead of copying image bytes again |
| Seed | Added `TRAINING_SEED = 1337` |
| Reproducibility | Added `seed_manager.py` to seed Python, NumPy, TensorFlow, and TensorFlow random state |
| Generators | Keras train/val generators receive the active seed |
| Optuna | Uses `optuna.samplers.TPESampler(seed=seed)` |
| Optuna handoff | New `optuna_best_hparams.json` is explicitly passed to the full training step |
| Fresh run behavior | `--fresh` removes old weights before pipeline state detection |
| Report | `visualize.py` now includes validation and test classification sections |

## Data Setup

Before running on Lumiere, preserve the previous prepared data folders:

```bash
cd ~/AR-DermX/backend/dataset
mv processed processed_old
mv final_split final_split_old
```

If either folder has already been renamed or does not exist, skip that specific `mv`.

The next full pipeline run will rebuild:

- `backend/dataset/processed`
- `backend/dataset/final_split/train`
- `backend/dataset/final_split/val`
- `backend/dataset/final_split/test`

For speed, `processed` is now a temporary staging area. It may be emptied by the split step because `splitfolders` moves the staged hard links into `final_split`.

## If Data Preparation Is Already Running Slowly

Stop the current process before pulling this update, because the old code copies every file into `processed` and then copies again into `final_split`.

Then clean partial outputs and rerun:

```bash
cd ~/AR-DermX/backend/dataset
rm -rf processed final_split

cd ~/AR-DermX/backend/training_scripts
git pull
source ../.venv-hpc/bin/activate
```

After the update, data preparation should be much faster on the same filesystem because hard links avoid duplicating image bytes.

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
  --seed 1337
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
| Objective | Validation accuracy from shortened trial training |
| Output hparams | `backend/models/optuna_best_hparams.json` |

The full training step should use the newly written `optuna_best_hparams.json`, even if an older `active_training_hparams.json` exists.

## Training Config

| Setting | Value |
|---------|--------|
| Model | EfficientNet-B0 (ImageNet) |
| Input size | 224 x 224 |
| Classes | 10 |
| Images per class before split | All valid images found, not capped |
| Split | 70 / 20 / 10 |
| Batch size | Optuna-selected |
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
| 03_Eczema_Atopic_Dermatitis | | | |
| 05_Fungal_Infections | | | |
| 07_Psoriasis_Lichen_Planus | | | |
| 08_Benign | | | |
| 09_Malignant | | | |
| 10_Pigmentation_Disorders | | | |

## Comparison Targets

| Run | Val acc | Test acc | Notes |
|-----|---------|----------|-------|
| 002 | 81.52% | 77.12% | Best production baseline |
| 003 | 78.15% | 74.03% | Regressed |
| 004 | | | Seeded Optuna + all available images |

## Next Experiment

If Run 004 improves weak-class recall or test macro F1, keep its data split and hparams as the new baseline. If it regresses, inspect whether the uncapped class imbalance hurt minority classes before moving to HSV/CIELAB, patching, or SLIC preprocessing.
