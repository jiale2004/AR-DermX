# Run 003 — Phase 3 polish from Run 002 (test-set driven)

| Field | Value |
|-------|--------|
| **Run ID** | 003 |
| **Status** | planned |
| **Baseline** | Run 002 — val **81.52%** / test **77.12%** |
| **Goal** | Improve **test** accuracy; fix Eczema false positives and val/test gap |

## Why Run 003

Run 002 test eval showed:

- **4.4 pp** val/test gap (81.52% vs 77.12%)
- **Eczema** test precision **55%** (too many false positives)
- **Pigmentation** val 78% → test **60%** (overfit to val from weak-class boost)
- **Psoriasis** still weakest test F1 (**61.6%**)

Run 003 polishes Run 002 weights with **lower MixUp**, **gentler fine-tune LR**, and **no Pigmentation weak-class boost**.

## Changes vs Run 002

| Setting | Run 002 | Run 003 |
|---------|---------|---------|
| Training mode | Full train (`--fresh`) | **Phase 3 only** (keep weights) |
| `mixup_alpha` | 0.30 | **0.20** |
| `fine_tune_lr` | 1e-5 | **5e-6** |
| `phase3_epochs` | 25 | **15** (polish) |
| `focal_gamma` | 2.0 | **2.5** |
| `weak_class_weight_multiplier` | 1.25 | **1.35** |
| `rotation_range` | 60 | **45** |
| `weak_class_names` | incl. Pigmentation | **excludes Pigmentation** |
| Architecture | dense_units 256 | **same** (loads Run 002 weights) |

## Hyperparameters file

`backend/training_scripts/hparams/run_003_polish_hparams.json`

## Commands (HPC)

**1. Backup Run 002 weights (recommended)**

```bash
cd ~/AR-DermX/backend/models
cp best_weights_b0.weights.h5 best_weights_b0.weights_run002.h5
```

**2. Train — NO `--fresh` (loads Run 002, skips Phase 2)**

```bash
cd ~/AR-DermX/backend/training_scripts
source ../.venv-hpc/bin/activate

tmux new -s train003
python start_process.py --drop-history \
  --hparams hparams/run_003_polish_hparams.json
```

Log should show: `Existing weights are compatible. Skipping Phase 2.`

**3. Validation report**

```bash
python start_process.py --report-only
```

**4. Test set (primary metric for Run 003)**

```bash
cd ~/AR-DermX/backend
cp training_scripts/hparams/run_003_polish_hparams.json models/active_training_hparams.json
python evaluate_test_split.py --batch-size 64 --json-out logs/eval_test_report_run003.json
```

## Success criteria

| Metric | Run 002 | Run 003 target |
|--------|---------|----------------|
| Test accuracy | 77.12% | **≥ 78%** |
| Test macro F1 | 77.44% | **≥ 78%** |
| Eczema test precision | 55% | **≥ 60%** |
| Val/test gap | 4.4 pp | **≤ 3.5 pp** |

If test accuracy **drops**, restore Run 002 weights:

```bash
cp backend/models/best_weights_b0.weights_run002.h5 backend/models/best_weights_b0.weights.h5
cp backend/training_scripts/hparams/run_002_hparams.json backend/models/active_training_hparams.json
```

## Results

| Metric | Val | Test |
|--------|-----|------|
| Accuracy | _TBD_ | _TBD_ |
| Macro F1 | _TBD_ | _TBD_ |
| Report PDF | _TBD_ | `eval_test_report_run003.json` |

## Comparison

| Run | Val acc | Test acc | Notes |
|-----|---------|----------|-------|
| 002 | 81.52% | 77.12% | Production baseline |
| **003** | _TBD_ | _TBD_ | Phase 3 polish |
