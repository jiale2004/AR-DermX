# Run 004 — Seeded 10-class triage (no Optuna)

| Field | Value |
|-------|--------|
| **Run ID** | 004 |
| **Date planned** | 2026-05-29 |
| **Date completed** | 2026-06-06 |
| **Status** | **complete** |
| **Host** | Lumiere `gpu-24c-l4-4g` (192 GB RAM; resumed with warm-start weights) |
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
**Final training settings:** `batch_size` **32**, `mixup_alpha` **0.0**, `unfreeze_top_n` **30**, `validation_metric_frequency` **0** (no extra full-val `predict` callback).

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
| Batch / MixUp | 32 / 0.0 |
| Train / val / test images | 53,251 / 15,211 / 7,618 |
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

| Metric | Value |
|--------|--------|
| Training epochs (history) | **40** (15 Phase 2 + 25 Phase 3) |
| Best validation accuracy (history) | **96.77%** |
| Final validation accuracy (history) | **96.72%** |
| Test accuracy (weighted, from per-class report) | **~96.94%** |
| Test macro F1 | **~96.70%** |
| Report PDF | `backend/logs/Evaluation_Report_b0_004.pdf` |

### Test per-class report (`run004.weights.h5`)

| Class | Precision | Recall | F1 | Support |
|-------|-----------|--------|-----|---------|
| 01_Healthy | 0.9987 | 0.9987 | 0.9987 | 777 |
| 02_Atopic_Dermatitis_Photos | 0.9486 | 0.9647 | 0.9566 | 765 |
| 03_Acne_And_Rosacea_Photos | 0.9602 | 0.9518 | 0.9560 | 685 |
| 04_Fu_Ringworm | 1.0000 | 1.0000 | 1.0000 | 814 |
| 05_Ba_Cellulitis | 1.0000 | 1.0000 | 1.0000 | 809 |
| 06_Herpes_Hpv_And_Other_Stds_Photos | 0.9583 | 0.9768 | 0.9675 | 776 |
| 07_Psoriasis_Pictures_Lichen_Planus_And_Related_Diseases | 0.9262 | 0.8295 | 0.8752 | 651 |
| 08_Scabies_Lyme_Disease_And_Other_Infestations_And_Bites | 0.9526 | 0.9625 | 0.9575 | 773 |
| 09_Urticaria_Hives | 0.9925 | 0.9888 | 0.9906 | 800 |
| 10_Melanoma_Skin_Cancer_Nevi_And_Moles | 0.9431 | 0.9935 | 0.9677 | 768 |

### Per-class notes (priority recall)

| Class | Test recall | Notes |
|-------|-------------|-------|
| 01_Healthy | **99.87%** | Strong false-positive control |
| 05_Ba_Cellulitis | **100%** | Bacterial triage — perfect on test |
| 07_Psoriasis_Pictures_Lichen_Planus_And_Related_Diseases | **82.95%** | Weakest class; main error source |
| 08_Scabies_Lyme_Disease_And_Other_Infestations_And_Bites | **96.25%** | Parasitic / NTD — solid |
| 10_Melanoma_Skin_Cancer_Nevi_And_Moles | **99.35%** | Do-not-miss malignant — excellent recall |

## Comparison Targets

| Run | Val acc | Test acc | Notes |
|-----|---------|----------|-------|
| 001 | 76.12% | — | 10 merged classes, 6500 cap, 120 Optuna trials |
| 002 | 81.52% | 77.12% | Production baseline (different 10-class merge) |
| 004 | **96.77%** | **~96.94%** | 10 triage raw-folder classes, uncapped data, seed 1337, no Optuna |

**Caveat:** Run 002 and Run 004 use **different class definitions** (merged vs raw-folder triage layout). Metrics are not directly comparable; Run 004 is the correct layout for current `classifier_constants.py` and deployment.

## Next Experiment

**Run 004 is deployed** as the API default (`run004.weights.h5`, `H5_WEIGHTS_FILE` in `.env.example`). Monitor real-world performance on class **07** (psoriasis/lichen group). If 07 errors dominate in the field, run **[Run 005](./run-005-optuna-class07-focus.md)** (focused Optuna) or adjust weak-class weights before expanding beyond 10 classes.

## Local deployment (API / Postman / iOS)

Weights and manifest files are **gitignored**. On a dev machine after training:

```bash
# Weights already at backend/models/run004.weights.h5 from Lumiere copy or scp

cp backend/training_scripts/hparams/run_004_triage10_hparams.json \
   backend/models/active_training_hparams.json

# Optional manifest (inference prefers weights_file when present):
# Edit run_id / paths as needed — see training_job.py TrainingRunManifest fields.

# backend/.env
# H5_WEIGHTS_FILE=run004.weights.h5

cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Verify: `POST /api/v1/scans/verify` with `assets/sample_scans/` → `"model_ready": true`, Grad-CAM overlay, optional `body_part` for anatomical priors. See [`docs/image-verification-instruction.md`](../image-verification-instruction.md) and [`docs/anatomical-prior-filtering.md`](../anatomical-prior-filtering.md).
