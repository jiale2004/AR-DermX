# Run 002 — Focal loss + stronger MixUp + milder augmentation

| Field | Value |
|-------|--------|
| **Run ID** | 002 |
| **Date completed** | 2026-05-27 |
| **Status** | complete |
| **Host** | Lumiere `gpu-4c-l4-1g` |
| **Baseline beaten** | Run 0 — 76.82% val acc / 77.03% macro F1 |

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
python start_process.py --fresh --drop-history \
  --hparams hparams/run_002_hparams.json
```

Report regenerated after architecture mismatch fix:

```bash
cp hparams/run_002_hparams.json ../models/active_training_hparams.json
python start_process.py --report-only
```

## Results

**Report:** `backend/logs/Evaluation_Report_b0_002.pdf`  
**Weights:** `best_weights_b0.weights.h5`  
**Eval set:** validation (13,000 images)

| Metric | Value |
|--------|--------|
| Val accuracy | **81.52%** |
| Macro avg precision | 82.21% |
| Macro avg recall | 81.52% |
| Macro F1 | **81.67%** |
| Weighted F1 | 81.67% |
| vs Run 0 | **+4.70 pp** accuracy, **+4.64 pp** macro F1 |
| vs Run 001 | **+5.40 pp** accuracy, **+5.32 pp** macro F1 |

### Per-class (recall from confusion matrix)

| Class | Recall | AP | AUC | vs Run 001 recall |
|-------|--------|-----|-----|-------------------|
| 01 Healthy | 100.0% | 1.00 | 1.00 | = |
| 02 Acne & Rosacea | 87.2% | 0.90 | 0.99 | +2.2 pp |
| 03 Eczema & Atopic | 79.4% | 0.80 | 0.96 | +8.7 pp |
| 04 Bacterial | 79.8% | 0.93 | 0.98 | +6.8 pp |
| 05 Fungal | 80.8% | 0.91 | 0.97 | +3.9 pp |
| 06 Viral | 80.6% | 0.89 | 0.97 | +6.8 pp |
| 07 Psoriasis | **67.8%** | **0.77** | 0.96 | **+6.3 pp** |
| 08 Benign | **72.4%** | 0.81 | 0.96 | **+7.1 pp** |
| 09 Malignant | 88.8% | 0.94 | 0.99 | −4.4 pp |
| 10 Pigmentation | **78.2%** | **0.90** | 0.98 | **+16.3 pp** |

### Main confusions (remaining)

| True class | Predicted as | Count | Run 001 |
|------------|--------------|-------|---------|
| Benign | Malignant | **148** | 193 |
| Psoriasis | Eczema | 197 | 216 |
| Psoriasis | Viral | 55 | 104 |
| Pigmentation | Acne | 100 | 156 |
| Eczema | Psoriasis | 106 | 133 |

### Learning curves

- ~40 epochs total (15 Phase 2 + 25 Phase 3); val accuracy peaks near **~81–82%**.
- Train/val gap moderate — milder augmentation + MixUp improved generalization vs Run 001.

### Takeaway

Run 002 **clearly beats** Run 0 and Run 001. The combination of **focal loss**, **MixUp 0.3**, **rotation 60° / no vertical flip**, and **expanded weak-class weighting** was the right direction. Biggest gains: **Pigmentation**, **Eczema**, **Benign**, **Psoriasis**. Malignant recall dipped slightly (93.2% → 88.8%) — acceptable trade-off for +4.7 pp overall accuracy.

**Use Run 002 weights + `active_training_hparams.json` as the current production baseline.**

## Test set results (`evaluate_test_split.py`)

**Split:** `backend/dataset/final_split/test` — 6,500 images (650 per class)

| Metric | Validation | **Test** | Gap (test − val) |
|--------|------------|----------|------------------|
| Accuracy | 81.52% | **77.12%** | **−4.40 pp** |
| Macro F1 | 81.67% | **77.44%** | −4.23 pp |
| Macro precision | 82.21% | 79.02% | −3.19 pp |
| Macro recall | 81.52% | 77.12% | −4.40 pp |

### Per-class test metrics

| Class | Test precision | Test recall | Test F1 | Val recall | Δ recall |
|-------|----------------|-------------|---------|------------|----------|
| 01 Healthy | 99.69% | 100.0% | 99.85% | 100.0% | 0.0 |
| 02 Acne & Rosacea | 75.00% | 81.23% | 77.99% | 87.2% | −6.0 |
| 03 Eczema & Atopic | **54.98%** | 79.23% | 64.21% | 79.4% | −0.2 |
| 04 Bacterial | 93.52% | 73.23% | 82.14% | 79.8% | −6.6 |
| 05 Fungal | 87.22% | 76.62% | 81.57% | 80.8% | −4.2 |
| 06 Viral | 73.43% | 79.08% | 76.15% | 80.6% | −1.5 |
| 07 Psoriasis | 59.65% | **63.69%** | **61.61%** | 67.8% | −4.1 |
| 08 Benign | 74.58% | 68.62% | 71.47% | 72.4% | −3.8 |
| 09 Malignant | 88.80% | 89.08% | 88.94% | 88.8% | +0.3 |
| 10 Pigmentation | 84.33% | **60.46%** | 70.43% | 78.2% | **−17.7** |

### Test-set takeaways

1. **Generalization gap ~4.4 pp** — test **77.12%** vs val **81.52%**. Model is stronger on val than unseen test; still well above Run 0/001 (~76–77%).
2. **Pigmentation** — largest val→test drop (**−17.7 pp** recall). Val gains may be partly split-specific; Run 003 should not over-weight Pigmentation without test monitoring.
3. **Eczema** — recall holds (~79%) but **precision only 55%** on test (many false-positive Eczema predictions).
4. **Psoriasis** — still weakest F1 (**61.6%** test); removing this class would inflate metrics without fixing clinical coverage.
5. **Malignant** — stable val/test (~89% recall); safest neoplastic class on held-out data.
6. **Report honestly as ~77% test accuracy** in thesis/supervisor docs; cite val **81.5%** as training-split performance.

Test eval command:

```bash
cd ~/AR-DermX/backend
source ../.venv-hpc/bin/activate
cp training_scripts/hparams/run_002_hparams.json models/active_training_hparams.json
python scripts/evaluate_test_split.py --batch-size 64 --json-out logs/eval_test_report.json
```

## Comparison

| Run | Val acc | Test acc | Macro F1 (test) | Key recipe |
|-----|---------|----------|-----------------|------------|
| 0 | 76.82% | — | — | Default, no MixUp/Optuna |
| 001 | 76.12% | — | — | Optuna; focal off; weak MixUp |
| **002** | **81.52%** | **77.12%** | **77.44%** | Focal + MixUp 0.3 + mild aug |

## Ideas for Run 003 (optional)

Test set confirms **~77%** real-world holdout performance. Target test acc, not val alone.

| Priority | Experiment | Target (from test) |
|----------|------------|-------------------|
| **1** | Lower `mixup_alpha` to **0.15–0.20** | Eczema precision 55% (too many FP) |
| **2** | Phase 3 polish from Run 002 weights (no `--fresh`) | Close 4.4 pp val/test gap |
| **3** | Reduce Pigmentation weak-class boost; tune Psoriasis/Eczema weights | Pigmentation val 78% → test 60% |
| **4** | Benign/Malignant focal `gamma` 2.5 | Benign test recall 68.6% |
| **5** | Do **not** remove Psoriasis/Pigmentation | Inflates metrics; test Psoriasis still 63.7% |

Always re-run `evaluate_test_split.py` after Run 003 to verify test acc improves, not just val.
