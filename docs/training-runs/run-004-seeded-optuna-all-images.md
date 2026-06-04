# Run 004 — Seeded 10-class triage (no Optuna)

| Field | Value |
|-------|--------|
| **Run ID** | 004 |
| **Date planned** | 2026-05-29 |
| **Status** | planned |
| **Host** | Lumiere `gpu-4c-l4-1g` |
| **Git commit** | Fill with `git rev-parse --short HEAD` on Lumiere |
| **Entry command** | See **Primary command (no Optuna)** below |

## Goal

Full EfficientNet-B0 training on **10 triage-aligned DermNet raw folders** (one folder = one class), **all valid images** per class, **70 / 20 / 10** split, **fixed hyperparameters** (Run 002–style), **reproducible seed 1337** — **without Optuna**.

## Primary command (no Optuna)

Run from `backend/training_scripts` after uploading `final_split` (10 classes per split):

```bash
cd ~/AR-DermX/backend/training_scripts
source ../.venv-hpc/bin/activate

export TF_CPP_MIN_LOG_LEVEL=2
export XLA_FLAGS="--xla_gpu_autotune_level=0"

python start_process.py \
  --fresh \
  --drop-history \
  --run-id run004 \
  --hparams hparams/run_004_triage10_hparams.json \
  --seed 1337 \
  --skip-prune-invalid-images
```

Optional stricter reproducibility (slower):

```bash
python start_process.py \
  --fresh \
  --drop-history \
  --run-id run004 \
  --hparams hparams/run_004_triage10_hparams.json \
  --seed 1337 \
  --deterministic-ops \
  --skip-prune-invalid-images
```

## Reproducibility (seed)

| Seed | Where | Value |
|------|--------|--------|
| **Training** | `--seed` → `TrainingSeedManager` (Python, NumPy, TensorFlow, Keras generators) | **1337** |
| **Train/val/test split** | `SAMPLING_SEED` in `config.py` (Mac `--prepare-data-only`) | **1337** |

After a successful train, metadata is written to:

- `backend/models/training_run_manifest.json` (seed, `run_id`, `weights_file`, hparams path)
- `backend/models/active_training_hparams.json`

## Run-scoped artifacts (`--run-id`)

| `--run-id` | Weights | History |
|------------|---------|---------|
| `run004` (default) | `models/run004.weights.h5` | `logs/run004_training_history.pkl` |
| `run002` | `models/run002.weights.h5` | `logs/run002_training_history.pkl` |

The API loads weights from `training_run_manifest.json` when present, else `h5_weights_file` in settings (`run004.weights.h5` by default).

## Hyperparameters

File: `backend/training_scripts/hparams/run_004_triage10_hparams.json`  
Based on Run **002** (focal loss, rotation 60°) with **10-class** `weak_class_names`.  
**OOM-safe defaults (60 Gi node):** `batch_size` **32**, `mixup_alpha` **0.2**, `unfreeze_top_n` **30**, `validation_metric_frequency` **0** (no extra full-val `predict` callback).

## If the run is OOM-killed

1. `git pull` on Lumiere so you have the low-memory hparams and `release_training_memory()` between Phase 2 and Phase 3.
2. Confirm nothing else is using RAM (`free -h`; kill stray `python` jobs).
3. Re-run with `--fresh` only if Phase 2 did not finish; otherwise resume without `--fresh` (Phase 3 only if weights exist).
4. If it still dies: cap large classes on Mac during `--prepare-data-only` (e.g. max 5k–8k per folder), or use a higher-memory node.

## Fixed Direction

- **10 classes** chosen for global triage coverage (healthy baseline, inflammatory, fungal, bacterial, viral, autoimmune, parasitic, allergic, malignant).
- **One raw folder = one softmax class** (not the old merged 10-category Run 001 layout).
- **All valid images** under each configured raw folder; no per-class cap.
- **Prepare data on Mac**, upload `final_split` to Lumiere to save prep credits (user-managed rename of old splits).

## Pipeline Changes

| Area | Change |
|------|--------|
| Class layout | **10** raw-folder classes (see table below) |
| Dataset cap | No `IMAGES_PER_CLASS` cap |
| Split | `dataset/raw` → `dataset/final_split` (70 / 20 / 10), `shutil.copy2` |
| Seed | `TRAINING_SEED = 1337`, manifest in `training_run_manifest.json` |
| Optuna | **Skipped** (fixed hparams JSON) |
| Class weights | sklearn **balanced** + weak-class multiplier **1.25** |
| Inference | `classifier_constants.py` aligned with training dir names |

## Class Layout (order fixed)

| Index | Directory | Raw folder | Triage role |
|-------|-----------|------------|-------------|
| 01 | `01_Healthy` | `Healthy` | Control baseline |
| 02 | `02_Atopic_Dermatitis_Photos` | `Atopic Dermatitis Photos` | Inflammatory |
| 03 | `03_Acne_And_Rosacea_Photos` | `Acne And Rosacea Photos` | Inflammatory |
| 04 | `04_Fu_Ringworm` | `Fu Ringworm` | Fungal |
| 05 | `05_Ba_Cellulitis` | `Ba Cellulitis` | Bacterial |
| 06 | `06_Herpes_Hpv_And_Other_Stds_Photos` | `Herpes Hpv And Other Stds Photos` | Viral |
| 07 | `07_Psoriasis_Pictures_Lichen_Planus_And_Related_Diseases` | `Psoriasis Pictures Lichen Planus And Related Diseases` | Autoimmune |
| 08 | `08_Scabies_Lyme_Disease_And_Other_Infestations_And_Bites` | `Scabies Lyme Disease And Other Infestations And Bites` | Parasitic |
| 09 | `09_Urticaria_Hives` | `Urticaria Hives` | Allergic |
| 10 | `10_Melanoma_Skin_Cancer_Nevi_And_Moles` | `Melanoma Skin Cancer Nevi And Moles` | Malignant |

Default **weak-class** boost (extra multiplier on top of balanced weights):  
`02`, `04`, `05`, `07`, `08`, `10` (see `training_runner.py`).

## Data Setup (Mac → Lumiere)

On **Mac** (after `git pull` with this config):

```bash
cd backend/training_scripts
# optional: rename/archive old splits under backend/dataset yourself

python start_process.py --prepare-data-only
python start_process.py --prune-invalid-images   # once
```

Upload `backend/dataset/final_split/` to Lumiere. Confirm **exactly 10** class folders under `train/`, `val/`, and `test/` matching the table above.

On **Lumiere**, use the **Primary command** above (no Optuna).

## Training Config

| Setting | Value |
|---------|--------|
| Model | EfficientNet-B0 (ImageNet) |
| Input size | 224 x 224 |
| Classes | **10** |
| Images per class | All valid (uncapped) |
| Split | 70 / 20 / 10 |
| Phase 2 / 3 | 15 / 25 epochs (hparams JSON) |
| Batch / MixUp | 32 / 0.2 |
| Fine-tune depth | Top 30 layers |

## Expected Artifacts

| Artifact | Path |
|----------|------|
| Hparams | `backend/training_scripts/hparams/run_004_triage10_hparams.json` |
| Weights | `backend/models/run004.weights.h5` (`--run-id run004`) |
| History | `backend/logs/run004_training_history.pkl` |
| Run manifest (seed + paths) | `backend/models/training_run_manifest.json` |
| Evaluation PDF | `backend/logs/Evaluation_Report_b0*.pdf` |

## Results

Fill after completion.

| Metric | Value |
|--------|--------|
| Full train validation accuracy | |
| Full train test accuracy | |
| Report PDF | |

### Per-Class Notes (priority recall)

| Class | Val recall | Test recall | Notes |
|-------|------------|-------------|-------|
| 01_Healthy | | | False-positive control |
| 05_Ba_Cellulitis | | | Bacterial triage |
| 08_Scabies_Lyme_Disease_And_Other_Infestations_And_Bites | | | Parasitic / NTD |
| 10_Melanoma_Skin_Cancer_Nevi_And_Moles | | | Do-not-miss malignant |

## Comparison Targets

| Run | Val acc | Test acc | Notes |
|-----|---------|----------|-------|
| 001 | 76.12% | — | 10 merged classes, 6500 cap, 120 Optuna trials |
| 002 | 81.52% | 77.12% | Production baseline (different 10-class merge) |
| 004 | | | 10 triage classes, seed 1337, no Optuna, Run 002–style hparams |

## Next Experiment

If Run 004 beats Run 002 on test macro F1 and malignant recall, deploy new weights and constants. If Healthy or majority classes dominate errors, revisit per-class caps or sampling before adding more classes.
