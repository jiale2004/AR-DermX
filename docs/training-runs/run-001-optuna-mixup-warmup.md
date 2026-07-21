# Run 001 — Optuna (120 trials) + MixUp + warmup

| Field | Value |
|-------|--------|
| **Run ID** | 001 |
| **Date started** | 2026-05-26 |
| **Date completed** | 2026-05-26 |
| **Status** | complete |
| **Host** | Lumiere — `gpu-4c-l4-1g-dy-g62xl-2` (NVIDIA L4, ~23 GB VRAM) |
| **User** | 22059034 |
| **Project path** | `/home/user/22059034/AR-DermX` |

## Goal

First full pipeline with expanded Optuna search (batch size, MixUp, LR warmup) after baseline ~**76.8%** val accuracy (Run 0 / pre-Optuna, `Evaluation_Report_b0_001.pdf`).

## Optuna study

| Field | Value |
|-------|--------|
| Trials | 120 |
| Storage | `sqlite:///.../backend/models/optuna.db` |
| Study name | `ar_dermx_classifier` |
| Short-trial schedule | Phase 2: 8 epochs, Phase 3: 12 epochs |
| JSON auto-save | Failed path check initially; best params recovered from DB |

Command:

```bash
cd ~/AR-DermX/backend/training_scripts
source ../.venv-hpc/bin/activate
python start_process.py --optuna-trials 120 --fresh \
  --optuna-storage sqlite:///$(pwd)/../models/optuna.db
```

## Best hyperparameters (from training log / Optuna best trial)

Values observed at full-train start (`2026-05-26 20:41:34`):

| Parameter | Value |
|-----------|--------|
| `batch_size` | 64 |
| `mixup_alpha` | ~0.112 |
| `warmup_epochs` | 2 |
| `lr_schedule` | cosine_decay |
| `focal_loss_enabled` | **false** |
| `focal_gamma` | ~1.69 |
| `focal_alpha` | ~0.38 |
| `weak_class_weight_multiplier` | ~1.13 |

Other Optuna knobs (LR, dropout, unfreeze, etc.) — paste full JSON when available:

```bash
cat ~/AR-DermX/backend/models/optuna_best_hparams.json
```

## Full training

| Setting | Value |
|---------|--------|
| Model | EfficientNet-B0 (ImageNet transfer learning) |
| Input size | 224×224 |
| Classes | 10 merged DermNet classes |
| `IMAGES_PER_CLASS` | 6500 |
| Split | 70 / 20 / 10 (train ~45.5k / val ~13k / test ~6.5k total) |
| Phase 2 epochs | 15 |
| Phase 3 epochs | 20 |
| MixUp | Yes (`MixUpGenerator`, alpha ~0.11) |
| Warmup | 2 epochs (linear → cosine) |

Command:

```bash
python start_process.py --fresh --drop-history
```

## Pipeline issues during this run

1. **`optuna_best_hparams.json` not found** — wrong path (`../models/` from repo root). Correct: `backend/models/optuna_best_hparams.json`. Exported manually from `optuna.db` if needed.
2. **First full-train attempt failed** — `Unrecognized data type: MixUpGenerator` (Keras 3). Fixed by subclassing `keras.utils.Sequence` in `mixup_generator.py`. Retrain succeeded.

## Results

**Report:** `backend/logs/Evaluation_Report_b0(5).pdf`  
**Weights:** `best_weights_b0.weights.h5`  
**Eval set:** validation (13,000 images, 1,300 per class)

| Metric | Value |
|--------|--------|
| Val accuracy | **76.12%** |
| Macro avg precision | 77.48% |
| Macro avg recall | 76.12% |
| Macro F1 | **76.35%** |
| Weighted F1 | 76.35% |
| vs Run 0 (~76.82% val) | **−0.70 pp** accuracy, **−0.68 pp** macro F1 |

### Per-class (recall from confusion matrix)

| Class | Recall | AP | AUC | Notes |
|-------|--------|-----|-----|-------|
| 01 Healthy | 100.0% | 1.00 | 1.00 | Perfect |
| 02 Acne & Rosacea | 85.0% | 0.83 | 0.98 | Solid |
| 03 Eczema & Atopic | 70.7% | 0.72 | 0.94 | ↓ vs Run 0 |
| 04 Bacterial | 73.0% | 0.89 | 0.97 | |
| 05 Fungal | 76.9% | 0.89 | 0.97 | |
| 06 Viral | 73.8% | 0.86 | 0.96 | |
| 07 Psoriasis | **61.5%** | **0.65** | 0.94 | Still weakest AP |
| 08 Benign | **65.3%** | 0.79 | 0.95 | 193 → Malignant |
| 09 Malignant | **93.2%** | 0.93 | 0.99 | ↑ vs Run 0 (~90.5%) |
| 10 Pigmentation | **61.9%** | 0.77 | 0.96 | ↓ vs Run 0 (~67%) |

### Main confusions (off-diagonal)

| True class | Predicted as | Count |
|------------|--------------|-------|
| Benign | Malignant | **193** |
| Psoriasis | Eczema | 216 |
| Psoriasis | Viral | 104 |
| Pigmentation | Acne | 156 |
| Pigmentation | Eczema | 147 |
| Eczema | Psoriasis | 133 |
| Eczema | Viral | 79 |
| Viral | Psoriasis | 104 |

### Learning curves (from report)

- ~35 epochs total (Phase 2 + 3); val accuracy peaks around **~76%** with train acc higher ( mild overfitting gap).
- Val loss flat/rising in later epochs — early stopping likely saved best checkpoint.

### Takeaway

120-trial Optuna + low MixUp (α≈0.11) + warmup + **focal loss off** did **not** beat Run 0 on overall val metrics. Malignant recall improved; Psoriasis, Benign, Pigmentation, and headline accuracy **slightly regressed**. Next runs should change fewer axes and target weak classes / augmentation — not repeat the same Optuna winner.

## Artifacts on HPC

| File | Notes |
|------|--------|
| `backend/models/best_weights_b0.weights.h5` | Production weights |
| `backend/models/optuna.db` | 120 trials |
| `backend/models/optuna_best_hparams.json` | Used for this train |
| `backend/logs/training_history.pkl` | Curves |
| `backend/logs/Evaluation_Report_b0*.pdf` | Report |

## Comparison to Run 0 (baseline)

| Run | Val acc | Macro F1 | MixUp | Optuna | Batch |
|-----|---------|----------|-------|--------|-------|
| 0 (pre-Optuna) | 76.82% | 77.03% | No | No | 64 |
| **001** | **76.12%** | **76.35%** | Yes (~0.11) | 120 trials | 64 |

Run 001 delta: **−0.70 pp** val accuracy, **−0.68 pp** macro F1 vs Run 0.

## Ideas for Run 002 (parameter experiments)

Run 001 showed Optuna’s best combo **underperformed Run 0**. For Run 002, **do not reuse Run 001 hparams wholesale**. Pick 1–2 changes:

| Priority | Experiment | Rationale |
|----------|------------|-----------|
| **1** | `focal_loss_enabled=true` + Run 0–style LRs | Optuna disabled focal; weak classes still lag |
| **2** | `mixup_alpha=0.25–0.35` (fixed) or MixUp off | α≈0.11 may be too weak to help boundaries |
| **3** | Reduce `rotation_range` 180 → **45–60°** | Inflammatory/infectious overlap |
| **4** | Weak-class boost: add **Benign + Pigmentation** | 193 Benign→Malignant errors |
| **5** | `batch_size=128` + scaled LR | Speed only; unlikely to fix weak classes alone |
| **6** | Longer Phase 3 (25–30 ep) | Val loss plateaued before epoch 35 |

**Avoid:** another 120-trial Optuna with the same space before fixing augmentation / focal / class weights.

Suggested next command (example — batch 128, manual hparams JSON):

```bash
# After editing config or passing custom --hparams JSON
python start_process.py --fresh --drop-history
```

Copy `template.md` → `run-002-<slug>.md` before starting Run 002.
