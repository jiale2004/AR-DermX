# Run 004 — Seeded Optuna, 10-class triage layout

| Field | Value |
|-------|--------|
| **Run ID** | 004 |
| **Date planned** | 2026-05-29 |
| **Status** | planned |
| **Host** | Lumiere `gpu-4c-l4-1g` |
| **Git commit** | Fill with `git rev-parse --short HEAD` on Lumiere |
| **Entry command** | `python start_process.py --fresh --drop-history --optuna-trials 120 --optuna-storage sqlite:///../models/run004_triage_10.db --optuna-study-name run004_triage_10 --seed 1337 --skip-prune-invalid-images` |

## Goal

Run a reproducible **120-trial** Optuna search and full EfficientNet-B0 training on **10 triage-aligned DermNet raw folders** (one folder = one class), using **all valid images** per class (no 6,500 cap), with a **70 / 20 / 10** split and seed **1337**.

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
| Seed | `TRAINING_SEED = 1337`, `TPESampler(seed=1337)` |
| Optuna | 120 trials; batch size **64** only (lower RAM on 60 Gi nodes) |
| Class weights | sklearn **balanced** on all classes + **weak-class** multiplier (Optuna-tuned) |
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

On **Lumiere**, do **not** rebuild if upload is complete:

```bash
cd ~/AR-DermX/backend/training_scripts
source ../.venv-hpc/bin/activate
rm -f ../models/_optuna_trial_*.weights.h5

python start_process.py \
  --fresh \
  --drop-history \
  --optuna-trials 120 \
  --optuna-storage sqlite:///../models/run004_triage_10.db \
  --optuna-study-name run004_triage_10 \
  --seed 1337 \
  --skip-prune-invalid-images
```

**Resume** (next 24 h session): drop `--fresh` / `--drop-history`; set `--optuna-trials` to **remaining** trials (120 minus trials already in DB); fix `RUNNING` trials via Python if needed.

## Optuna

| Field | Value |
|-------|--------|
| Trials | **120** |
| Storage | `sqlite:///../models/run004_triage_10.db` |
| Study name | `run004_triage_10` |
| Sampler | `TPESampler(seed=1337)` |
| Batch sizes | `64` only |
| Trial schedule | Phase 2: 8 epochs, Phase 3: 12 epochs |
| Output hparams | `backend/models/optuna_best_hparams.json` |

## Training Config (full run after Optuna)

| Setting | Value |
|---------|--------|
| Model | EfficientNet-B0 (ImageNet) |
| Input size | 224 x 224 |
| Classes | **10** |
| Images per class | All valid (uncapped) |
| Split | 70 / 20 / 10 |
| Phase 2 / 3 | 15 / 20 epochs (from defaults + best hparams) |

## Expected Artifacts

| Artifact | Path |
|----------|------|
| Optuna DB | `backend/models/run004_triage_10.db` |
| Best Optuna hparams | `backend/models/optuna_best_hparams.json` |
| Best weights | `backend/models/best_weights_b0.weights.h5` |
| Evaluation PDF | `backend/logs/Evaluation_Report_b0*.pdf` |

## Results

Fill after completion.

| Metric | Value |
|--------|--------|
| Optuna best short-trial val accuracy | |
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
| 004 | | | 10 raw-folder triage classes, uncapped, seeded Optuna |

## Next Experiment

If Run 004 beats Run 002 on test macro F1 and malignant recall, deploy new weights and constants. If Healthy or majority classes dominate errors, revisit per-class caps or sampling before adding more classes.
