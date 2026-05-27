# Run NNN — short title

| Field | Value |
|-------|--------|
| **Run ID** | NNN |
| **Date** | YYYY-MM-DD |
| **Status** | planned / running / complete / failed |
| **Host** | e.g. `gpu-4c-l4-1g-dy-g62xl-2` (Lumiere) |
| **Git commit** | `git rev-parse --short HEAD` |
| **Entry command** | e.g. `python start_process.py --fresh --drop-history` |

## Goal

What this run is testing (one sentence).

## Optuna (if any)

| Field | Value |
|-------|--------|
| Trials | |
| Storage | `sqlite:///backend/models/optuna.db` |
| Study name | `ar_dermx_classifier` |
| Best short-trial val acc | |

## Hyperparameters

Paste from `backend/models/optuna_best_hparams.json` or `TrainingHyperparams.defaults()`.

```json
{
}
```

## Training config (fixed)

| Setting | Value |
|---------|--------|
| Model | EfficientNet-B0 (ImageNet) |
| Input size | 224×224 |
| Classes | 10 |
| Images per class (pre-split) | 6500 |
| Split | 70 / 20 / 10 |
| Phase 2 epochs | |
| Phase 3 epochs | |

## Code / pipeline notes

- Augmentation changes, bugfixes, or branch-specific behaviour.

## Results

| Metric | Value |
|--------|--------|
| Val accuracy | |
| Macro F1 | |
| Weighted F1 | |
| Evaluated on | val / test |
| Report PDF | `backend/logs/Evaluation_Report_b0(...).pdf` |

### Per-class (optional)

| Class | Recall | F1 | Notes |
|-------|--------|-----|-------|
| | | | |

### Weak classes

Psoriasis, Benign, Pigmentation, Eczema/Fungal confusions — brief notes.

## Comparison to previous run

| Run | Val acc | Macro F1 | Notes |
|-----|---------|----------|-------|
| | | | |

## Next experiment

What to change next and why.
