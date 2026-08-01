# Run 005 — Focused Optuna for class 07 (Psoriasis / Lichen group)

| Field | Value |
|-------|--------|
| **Run ID** | 005 |
| **Date planned** | 2026-06-06 |
| **Status** | Tooling ready — HPC execution pending credits (parallel launcher added 30 Jul 2026) |
| **Baseline** | [Run 004](./run-004-seeded-optuna-all-images.md) — val **96.77%** / test **~96.94%** |
| **Host** | Lumiere `gpu-24c-l4-4g` (192 GB RAM) — **required** |
| **Git commit** | Fill with `git rev-parse --short HEAD` on Lumiere |

## Goal

Improve **test recall on class 07** (`07_Psoriasis_Pictures_Lichen_Planus_And_Related_Diseases`) from **82.95%** while keeping **melanoma (10) recall ≥ 98%** and **overall test accuracy within 0.5 pp** of Run 004.

## Baseline

- **Production (API):** [Run 004](./run-004-seeded-optuna-all-images.md) — `run004.weights.h5`, deployed locally via `H5_WEIGHTS_FILE`.
- **This run:** optional refinement; do not block shipping Run 004.

## Why Run 005 (not a full 120-trial sweep)

| Factor | Run 004 | Proposed Run 005 |
|--------|---------|------------------|
| Test macro F1 | ~96.70% | Target ≥ 96.5% (no regression) |
| Class 07 test recall | **82.95%** (weakest) | Target **≥ 88%** |
| Class 10 test recall | **99.35%** | Must stay **≥ 98%** |
| Optuna scope | Skipped | **20 trials**, narrowed search |
| Credits (estimate) | ~600 (one full train) | **~2,500–3,200** (20 trials + 1 full train) |

Uncapped 10-class data makes large Optuna studies expensive. A **focused** study targets the known failure mode without repeating Run 001’s 120-trial cost.

## Hypothesis

Class 07 is a **broad merged folder** (psoriasis, lichen planus, related). Errors may improve with:

- Higher **weak-class weight** on `07` (and possibly `02`, `03` confusions)
- Slightly stronger **rotation / shift** (texture-heavy conditions)
- Tuned **focal gamma** and **dropout** (hard-example emphasis without overfitting)
- **MixUp ≤ 0.2** (Run 004 used 0.0; small MixUp may help boundaries but risks OOM on batch 64)

## Proposed pipeline

### Phase A — Optuna search (short trials)

| Setting | Value |
|---------|--------|
| Trials | **20** (not 100+) |
| Storage | `sqlite:///../models/optuna_run005.db` |
| Study name | `run005_class07_focus` |
| Trial schedule | 8 Phase 2 + 12 Phase 3 epochs (`tuning_budget`) |
| Batch size | **32** (change `OPTUNA_BATCH_SIZE_CHOICES` before run — avoid 64 on memory) |
| MixUp search cap | **0.0–0.2** (document/code tweak before HPC) |
| Objective | Maximize **validation accuracy** (same as Run 001–004 Optuna) |

**Suggested search emphasis** (implement in `tune_optuna.py` or a Run-005 fork before credits are spent):

| Hyperparameter | Run 004 | Run 005 search range |
|----------------|---------|----------------------|
| `weak_class_weight_multiplier` | 1.25 | **1.20 – 1.50** |
| `focal_gamma` | 2.0 | **1.8 – 3.0** |
| `rotation_range` | 60 | **45 – 90** |
| `mixup_alpha` | 0.0 | **0.0 – 0.2** |
| `unfreeze_top_n` | 30 | **20 – 50** |
| `dropout_after_gap` | 0.3 | **0.25 – 0.45** |

Add **`07` to explicit weak-class list** in trial hparams (already in default set).

### Phase B — Full train with best hparams

| Setting | Value |
|---------|--------|
| `--run-id` | `run005` |
| Epochs | 15 + 25 (full schedule from `TrainingHyperparams.defaults()` merged with best trial) |
| Seed | **1337** (same split reproducibility) |
| Weights | `backend/models/run005.weights.h5` |

## Commands (Lumiere)

**Prerequisite:** `git pull`, `gpu-24c-l4-4g` (single GPU) or **`gpu-24c-l40s-4g`** (4× L40S for parallel launcher), `final_split` with 10 classes unchanged.

### Parallel Optuna (4 GPUs — recommended on L40S nodes)

From `backend/training_scripts` after activating the HPC venv:

```bash
python optuna_parallel_runner.py \
  --n-trials 20 \
  --n-gpus 4 \
  --storage sqlite:///../models/optuna_run005.db \
  --study-name run005_class07_focus \
  --seed 1337
```

Then run a full train with the exported best hparams (Phase B below) or use `start_process.py` with `--optuna-trials 0` and merged hparams.

### Optuna + full train (single pipeline invocation)

```bash
cd ~/AR-DermX/backend/training_scripts
source ../.venv-hpc/bin/activate
export TF_CPP_MIN_LOG_LEVEL=2
export XLA_FLAGS="--xla_gpu_autotune_level=0"

python start_process.py \
  --fresh \
  --drop-history \
  --run-id run005 \
  --optuna-trials 20 \
  --optuna-storage sqlite:///../models/optuna_run005.db \
  --optuna-study-name run005_class07_focus \
  --seed 1337 \
  --skip-prune-invalid-images 2>&1 | tee ~/run005_train.log
```

This runs **20 Optuna trials**, writes `models/optuna_best_hparams.json`, then **one full train** for `run005`.

### Report only (after train)

```bash
python start_process.py --run-id run005 --report-only
```

## Credit budget (for application)

| Item | Hours (est.) | Rate (`gpu-24c-l4-4g`) | Credits (est.) |
|------|----------------|-------------------------|----------------|
| 20 Optuna trials | 60–80 | 28.73/h | 1,720–2,300 |
| 1 full train | 18–22 | 28.73/h | 520–630 |
| Buffer (retry / report) | 5–10 | 28.73/h | 145–290 |
| **Total request** | | | **~2,500–3,200** |

## Success criteria

| Metric | Run 004 | Run 005 target |
|--------|---------|----------------|
| Test accuracy | ~96.94% | **≥ 96.4%** (≤ 0.5 pp drop) |
| Test macro F1 | ~96.70% | **≥ 96.2%** |
| **07 test recall** | **82.95%** | **≥ 88%** |
| **10 test recall** | **99.35%** | **≥ 98%** |
| 04 / 05 test recall | 100% | **≥ 98%** |

**Deploy rule:** Replace Run 004 with Run 005 **only if** 07 recall improves by **≥ 5 pp** without violating melanoma or overall accuracy floors.

## Expected artifacts

| Artifact | Path |
|----------|------|
| Optuna DB | `backend/models/optuna_run005.db` |
| Best hparams | `backend/models/optuna_best_hparams.json` |
| Weights | `backend/models/run005.weights.h5` |
| History | `backend/logs/run005_training_history.pkl` |
| Report | `backend/logs/Evaluation_Report_b0*.pdf` |

## Results

Fill after completion.

| Metric | Value |
|--------|--------|
| Best short-trial val acc (Optuna) | |
| Full train val acc | |
| Full train test acc | |
| Class 07 test recall | |
| Class 10 test recall | |
| Report PDF | |

## If Run 005 fails or regresses

- Keep **Run 004** as production weights.
- Consider data-side fixes: split class 07 into subclasses, or cap confusing pairs (07 vs 02/03) before another GPU study.
- Do **not** expand to 35 classes until 07 is acceptable in triage UX.

## Related

- Production baseline: [Run 004](./run-004-seeded-optuna-all-images.md)
- Index: [README](./README.md)
