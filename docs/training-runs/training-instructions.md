# Training Instructions (Windows WSL2 Ubuntu)

Run the machine-learning pipeline on the **Windows machine inside WSL2 Ubuntu**, not on the current macOS development environment and not in Windows PowerShell.

Current project workflow:

- **macOS now**: frontend, FastAPI backend, docs, API validation, and general app development.
- **Windows / Lumiere HPC**: EfficientNet-B0 training, Optuna tuning, evaluation PDF generation, and run-scoped weights (e.g. **`run004.weights.h5`**) — not committed to Git.

Native Windows TensorFlow CUDA GPU support is not officially supported after TF `2.10`; install training dependencies inside Linux (see **`docs/install-instruction.md`**).

## Start from Windows → WSL → Conda → pipeline

**1. Open your Ubuntu distro from PowerShell or Command Prompt** (adjust the name if yours differs; run `wsl -l -v` to list distros):

```powershell
wsl -d Ubuntu-22.04
```

**2. In the Ubuntu shell**, load **conda into your PATH**, then activate your env (Miniforge / Miniconda / Anaconda paths differ—adjust if yours is not Miniforge):

```bash
source ~/miniforge3/etc/profile.d/conda.sh
conda activate ar-dermx
```

If you see **`conda: command not found`**, conda was never hooked into this shell: run `source .../conda.sh` first (see paths below), or once run **`conda init bash`**, close the terminal, open WSL again, then **`conda activate ar-dermx`**.

Other common install locations:

```bash
source ~/miniconda3/etc/profile.d/conda.sh   # Miniconda
source ~/anaconda3/etc/profile.d/conda.sh     # Anaconda
```

**One-off without sourcing** (if the file exists):

```bash
~/miniforge3/bin/conda activate ar-dermx
```

**3. Go to the training entry point and run the pipeline**:

```bash
cd /mnt/c/Users/<YourWindowsUser>/Documents/GitHub/AR-DermX/backend/training_scripts
python start_process.py --help
python start_process.py
```

If the repo lives on the Linux side instead of `C:`, use that path (for example `~/projects/AR-DermX/backend/training_scripts`).

---

### Same flow using a Python venv (no Conda)

```bash
wsl -d Ubuntu-22.04
cd /path/to/AR-DermX
source .venv-wsl/bin/activate
cd backend/training_scripts
python start_process.py
```

## Prerequisites

1. GPU (recommended for real training): inside WSL, `nvidia-smi` works.
2. **Conda**: environment with **`pip install -r backend/requirements.txt`** or **`pip install -r backend/requirements-wsl-gpu.txt`** from the repo root (includes training deps such as **Optuna**). If you omit Optuna, `python start_process.py` still runs; **`--optuna-trials`** requires Optuna (`pip install 'optuna>=3.6.0'`).
3. Raw dataset under `backend/dataset/raw/` matches every folder name listed in `CLASS_RAW_FOLDERS` in `backend/training_scripts/config.py`.

Do not treat macOS TensorFlow import issues, especially `tensorflow-metal` plugin errors, as blockers for ML training. Training should be validated on the Windows WSL2 environment.

## Entry point

All steps are driven by **`start_process.py`** in **`backend/training_scripts`** (see commands above). Quick reference:

```bash
python start_process.py --help
```

---

## Typical flows

### Full pipeline (nothing prepared yet)

Runs: filter raw data → split → train → evaluation PDF.

```bash
python start_process.py
```

### Data preparation only

```bash
python start_process.py --prepare-data-only
```

### Train + report when splits already exist

If `backend/dataset/final_split/train` is populated and weights are missing (or you chose to remove them), the same command trains:

```bash
python start_process.py
```

### Fresh weights (rerun Phase 2 from scratch)

```bash
python start_process.py --fresh
```

### Optuna search before training

Writes `backend/models/optuna_best_hparams.json` when trials succeed; full training then loads that file automatically.

```bash
python start_process.py --optuna-trials 15 --fresh
```

Persist / resume the study:

```bash
python start_process.py --optuna-trials 15 --optuna-storage sqlite:///optuna_ar_dermx.db --optuna-study-name ar_dermx_classifier --fresh
```

### Custom hyperparameter JSON

```bash
python start_process.py --fresh --hparams /path/to/hparams.json
```

### Force re-training when old history would skip training

If `backend/logs/{run_id}_training_history.pkl` (default `run004_training_history.pkl`) exists **and** weights exist, the pipeline skips training and only rebuilds the report. To drop stale history:

```bash
python start_process.py --drop-history --fresh
```

### Evaluation PDF only

Requires trained weights and validation data.

```bash
python start_process.py --report-only
```

---

## Outputs

| Artifact | Location |
|----------|----------|
| Best weights | `backend/models/{run_id}.weights.h5` (default `run004.weights.h5`) |
| Training curves (pickle) | `backend/logs/{run_id}_training_history.pkl` (written when training **finishes**; also after Phase 2 if Phase 3 is interrupted) |
| Optuna best hparams | `backend/models/optuna_best_hparams.json` |
| Evaluation PDF | `backend/logs/` (e.g. `Evaluation_Report_b0.pdf`; **gitignored** — copy locally if needed for the web portal) |

GPU memory growth is configured automatically on the first training step (`training_runner.configure_training_device()`).

## Current EfficientNet-B0 Training Strategy

The default hyperparameters are tuned for the latest model analysis:

- Smooth learning-rate descent with `lr_schedule="cosine_decay"` instead of relying on abrupt schedule changes.
- Focal loss enabled by default (`focal_loss_enabled=true`, `focal_gamma=2.0`) so easy classes contribute less to the gradient.
- Slightly reduced regularization (`dropout_after_gap=0.3`, `dropout_before_softmax=0.2`, `label_smoothing=0.05`) to narrow the train/validation gap.
- Mild global image augmentation to avoid over-penalizing training accuracy.
- Weak-class emphasis for Run 004 triage folders (see `weak_class_names` in `run_004_triage10_hparams.json`; multiplier **1.25**).
- Validation AP/F1 logging for weak classes when `validation_metric_frequency` > 0 (Run 004 uses **0** for speed).

---

## Troubleshooting

| Issue | What to try |
|--------|-------------|
| No `.pkl` under `backend/logs/` | Training did not complete (OOM/kill), or you are on Mac while the job ran on Lumiere. History is **not** committed to git (`backend/logs/*.pkl` is gitignored). Look for `run004_training_history.pkl`, not the old `training_history.pkl` name. |
| Report fails after “skipping training” | You had a history `.pkl` but no matching `.weights.h5`. Use `--drop-history --fresh`, or delete the stale pickle. |
| `conda: command not found` | Run `source ~/miniforge3/etc/profile.d/conda.sh` (or your install’s `etc/profile.d/conda.sh`), then `conda activate ar-dermx`. Or run `conda init bash`, restart the terminal. |
| Pipeline skips training | Happens when **both** history and weights exist. Use `--drop-history` and/or `--fresh` to force retrain. |
| `GPU not detected` | Confirm `nvidia-smi` in WSL; reinstall TF CUDA stack per install guide. |
| ImageNet weight errors | Clear stale Keras caches under `~/.keras/models/` in WSL. |

See **`docs/install-instruction.md`** for environment setup.
