# Run 003 — Full retrain (Run 003 hyperparameters)

| Field | Value |
|-------|--------|
| **Run ID** | 003 |
| **Date completed** | 2026-05-28 |
| **Status** | complete — **regressed vs Run 002** |
| **Training mode** | Full retrain from top (`--fresh --drop-history`) |
| **Baseline** | Run 002 — val **81.52%** / test **77.12%** |

## Goal

Improve **test** accuracy vs Run 002 by lowering MixUp, milder augmentation, higher focal gamma, and removing Pigmentation from weak-class boost.

## Changes vs Run 002

| Setting | Run 002 | Run 003 |
|---------|---------|---------|
| Training mode | Full train (15 + 25 ep) | Full train (**15 + 15 ep**) |
| `mixup_alpha` | 0.30 | **0.20** |
| `fine_tune_lr` | 1e-5 | **5e-6** |
| `phase3_epochs` | 25 | **15** |
| `focal_gamma` | 2.0 | **2.5** |
| `weak_class_weight_multiplier` | 1.25 | **1.35** |
| `rotation_range` | 60 | **45** |
| `weak_class_names` | incl. Pigmentation | **excludes Pigmentation** |

## Hyperparameters file

`backend/training_scripts/hparams/run_003_polish_hparams.json`

## Results

**Val report:** `backend/logs/Evaluation_Report_b0_003.pdf`  
**Test eval:** `evaluate_test_split.py` (6,500 images)

| Metric | Run 002 val | **Run 003 val** | Run 002 test | **Run 003 test** |
|--------|-------------|-----------------|--------------|------------------|
| Accuracy | 81.52% | **78.15%** | 77.12% | **74.03%** |
| Macro F1 | 81.67% | **78.49%** | 77.44% | **74.34%** |
| Val/test gap | 4.40 pp | **4.12 pp** | — | — |

**Verdict:** Run 003 **underperformed Run 002** on both val (−3.37 pp) and test (−3.09 pp). Success criteria not met.

### Per-class — validation (from confusion matrix)

| Class | Val recall | AP | vs Run 002 val recall |
|-------|------------|-----|------------------------|
| 01 Healthy | 100.0% | 1.00 | = |
| 02 Acne & Rosacea | 83.5% | 0.87 | −3.7 pp |
| 03 Eczema & Atopic | 78.5% | 0.76 | −0.9 pp |
| 04 Bacterial | 75.5% | 0.91 | −4.3 pp |
| 05 Fungal | 79.2% | 0.89 | −1.6 pp |
| 06 Viral | 76.2% | 0.87 | −4.4 pp |
| 07 Psoriasis | **65.5%** | **0.70** | −2.3 pp |
| 08 Benign | 70.1% | 0.77 | −2.3 pp |
| 09 Malignant | 86.2% | 0.92 | −2.6 pp |
| 10 Pigmentation | **66.8%** | 0.84 | −11.4 pp |

### Per-class — test

| Class | Test precision | Test recall | Test F1 | vs Run 002 test recall |
|-------|----------------|-------------|---------|-------------------------|
| 01 Healthy | 99.54% | 99.85% | 99.69% | −0.2 pp |
| 02 Acne & Rosacea | 72.35% | 79.69% | 75.84% | −1.5 pp |
| 03 Eczema & Atopic | **53.01%** | 75.85% | 62.41% | −3.4 pp |
| 04 Bacterial | 93.65% | 70.31% | 80.32% | −2.9 pp |
| 05 Fungal | 83.68% | 74.92% | 79.06% | −1.7 pp |
| 06 Viral | 74.40% | 72.00% | 73.18% | −7.1 pp |
| 07 Psoriasis | **51.09%** | **64.77%** | **57.12%** | +1.1 pp |
| 08 Benign | 67.90% | 65.08% | 66.46% | −3.5 pp |
| 09 Malignant | 86.91% | 87.85% | 87.38% | −1.2 pp |
| 10 Pigmentation | 81.45% | **50.00%** | **61.96%** | **−10.5 pp** |

### Main confusions (validation)

| True class | Predicted as | Count |
|------------|--------------|-------|
| Psoriasis | Eczema | **228** |
| Pigmentation | Eczema | **147** |
| Pigmentation | Acne | **112** |
| Benign | Malignant | **156** |
| Eczema | Psoriasis | 134 |

### Why Run 003 failed

1. **Fewer epochs** — 30 total (15+15) vs Run 002’s 40 (15+25); likely under-trained.
2. **Removing Pigmentation weak boost** — test Pigmentation recall collapsed to **50%** (was 60.5% on Run 002 test).
3. **Lower MixUp + lower LR** — did not fix Eczema precision (test **53%**, target was ≥60%).
4. **Full retrain from scratch** — lost Run 002’s strong checkpoint; polish-from-002 was never completed successfully.

### Learning curves (report)

~30 epochs; val accuracy peaked ~**78%** — below Run 002’s ~81–82%.

## Recommendation

**Restore Run 002 as production baseline.**

```bash
cd ~/AR-DermX/backend/models
cp best_weights_b0.weights_run002.h5 best_weights_b0.weights.h5
cp ../training_scripts/hparams/run_002_hparams.json active_training_hparams.json
```

For thesis / supervisor reporting:

| Run | Val acc | Test acc | Use? |
|-----|---------|----------|------|
| 002 | **81.52%** | **77.12%** | **Yes — best model** |
| 003 | 78.15% | 74.03% | No — discard |

## Comparison

| Run | Val acc | Test acc | Macro F1 (test) | Notes |
|-----|---------|----------|-----------------|-------|
| 002 | **81.52%** | **77.12%** | **77.44%** | **Production baseline** |
| 003 | 78.15% | 74.03% | 74.34% | Full retrain; regressed |

## If experimenting further (Run 004 ideas)

Only if needed — Run 002 is already strong:

- Start from **Run 002 weights**, Phase 3 only, **keep** Pigmentation in weak classes
- Use Run 002 epoch budget (phase3_epochs **25**)
- Tune **one** knob: e.g. `mixup_alpha` 0.25 only
- Always judge on **test** set
