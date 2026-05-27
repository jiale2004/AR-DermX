# Run 002 — Focal loss + stronger MixUp + milder augmentation

| Field | Value |
|-------|--------|
| **Run ID** | 002 |
| **Date** | _fill when started_ |
| **Status** | planned |
| **Host** | Lumiere `gpu-4c-l4-1g` |
| **Baseline to beat** | Run 0 — **76.82%** val acc / **77.03%** macro F1 |

## Goal

Improve on Run 001 (76.12%) by fixing what Optuna got wrong: **focal loss off**, **weak MixUp**, **aggressive rotation (180° + vertical flip)**, and **narrow weak-class weighting**.

## Changes vs Run 001

| Setting | Run 001 (Optuna) | Run 002 |
|---------|------------------|---------|
| Hparams source | `optuna_best_hparams.json` | `run_002_hparams.json` |
| `focal_loss_enabled` | false | **true** |
| `mixup_alpha` | ~0.11 | **0.30** |
| `rotation_range` | 180 | **60** |
| `vertical_flip` | true | **false** |
| `weak_class_weight_multiplier` | ~1.13 | **1.25** |
| Weak classes | Eczema, Fungal, Psoriasis | + **Benign, Pigmentation** |
| `phase3_epochs` | 20 | **25** |
| `unfreeze_top_n` | (Optuna) | **50** |
| Optuna | 120 trials | **skipped** |

## Hyperparameters file

`backend/training_scripts/hparams/run_002_hparams.json`

## Commands (HPC)

```bash
cd ~/AR-DermX/backend/training_scripts
source ../.venv-hpc/bin/activate

# IMPORTANT: pass --hparams so Run 001 optuna JSON is NOT used
tmux new -s train002
python start_process.py --fresh --drop-history \
  --hparams hparams/run_002_hparams.json
```

After training, rename or note the evaluation PDF (e.g. `Evaluation_Report_b0(6).pdf`).

## Expected impact

| Target | Mechanism |
|--------|-----------|
| Psoriasis / Eczema / Viral overlap | Milder rotation; MixUp 0.3 |
| Benign → Malignant (193 errors in Run 001) | Focal loss + Benign in weak-class boost |
| Pigmentation recall | Weak-class boost + less flip/rotation |
| Overall val acc | Aim **≥ 77%** (beat Run 0) |

## Results

| Metric | Value |
|--------|--------|
| Val accuracy | _TBD_ |
| Macro F1 | _TBD_ |
| Report PDF | _TBD_ |

## Comparison

| Run | Val acc | Macro F1 |
|-----|---------|----------|
| 0 | 76.82% | 77.03% |
| 001 | 76.12% | 76.35% |
| **002** | _TBD_ | _TBD_ |
