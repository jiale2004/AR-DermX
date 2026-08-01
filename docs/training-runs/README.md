# Training run log

Record **every** full training run (and major Optuna studies) in this folder so experiments stay comparable.

## After each run

1. Copy `template.md` to `run-NNN-short-description.md` (increment `NNN`, e.g. `002-batch128-no-mixup.md`).
2. Fill in hyperparameters, hardware, commands, and metrics.
3. Link the evaluation PDF path on HPC (or copy report into `backend/logs/` if you archive locally).
4. Note what you will change in the **next** run.

## Naming

`run-001-optuna-mixup-warmup.md` — zero-padded index + short slug.

## Related paths (HPC)

| Artifact | Path |
|----------|------|
| Best weights | `backend/models/{run_id}.weights.h5` (e.g. `run004.weights.h5`) |
| Optuna DB | `backend/models/optuna.db` |
| Best hparams JSON | `backend/models/optuna_best_hparams.json` |
| Training history | `backend/logs/{run_id}_training_history.pkl` (gitignored; only on the machine that trained) |
| Evaluation PDF | `backend/logs/Evaluation_Report_b0*.pdf` (gitignored; regenerate with `--report-only`) |
| Run manifest / active hparams | `backend/models/training_run_manifest.json`, `active_training_hparams.json` (gitignored; local deploy metadata) |

## Index

| Run | File | Summary | Val accuracy | Status |
|-----|------|---------|--------------|--------|
| 001 | [run-001-optuna-mixup-warmup.md](./run-001-optuna-mixup-warmup.md) | 120-trial Optuna; MixUp + warmup; batch 64 | **76.12%** | Complete |
| 002 | [run-002-focal-mixup-mild-aug.md](./run-002-focal-mixup-mild-aug.md) | Focal on; MixUp 0.3; rotation 60° | val **81.52%** / test **77.12%** | Complete |
| 003 | [run-003-polish.md](./run-003-polish.md) | Full retrain; lower MixUp; no Pigmentation boost | val 78.15% / test **74.03%** | Complete (regressed) |
| 004 | [run-004-seeded-optuna-all-images.md](./run-004-seeded-optuna-all-images.md) | 10 triage raw-folder classes; uncapped data; seed 1337; no Optuna | val **96.77%** / test **~96.94%** | Complete |
| 005 | [run-005-optuna-class07-focus.md](./run-005-optuna-class07-focus.md) | Focused Optuna (20 trials) to lift class 07 recall; parallel 4-GPU launcher ready | TBD | Tooling ready |

**Deployed for API inference (Mac dev):** `run004.weights.h5` — see Run 004 doc **Local deployment** section.

## ML expert meeting

See **[meeting.md](./meeting.md)** — progress summary, hyperparameter tables (Runs 0–003 + proposed 8-class), challenges, and questions.
