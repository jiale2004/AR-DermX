# Training Instructions (WSL2 Ubuntu)

Run the pipeline inside **WSL2 Ubuntu**, not in Windows PowerShell. Native Windows does not install TensorFlow CUDA wheels for current releases; install dependencies inside Linux (see **`docs/install-instruction.md`**).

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

1. GPU (optional but recommended): inside WSL, `nvidia-smi` works.
2. **Conda**: environment with **`pip install -r backend/requirements.txt`** or **`pip install -r backend/requirements-wsl-gpu.txt`** from the repo root (includes training deps such as **Optuna**). If you omit Optuna, `python start_process.py` still runs; **`--optuna-trials`** requires Optuna (`pip install 'optuna>=3.6.0'`).
3. Raw dataset under `backend/dataset/raw/` matches `FOLDER_MAPPING` in `backend/training_scripts/config.py`.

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

If `backend/logs/training_history.pkl` exists **and** weights exist, the pipeline skips training and only rebuilds the report. To drop stale history:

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
| Best weights | `backend/models/best_weights_b0.weights.h5` |
| Training curves (pickle) | `backend/logs/training_history.pkl` |
| Optuna best hparams | `backend/models/optuna_best_hparams.json` |
| Evaluation PDF | `backend/logs/` (e.g. `Evaluation_Report_b0.pdf`) |

GPU memory growth is configured automatically on the first training step (`training_runner.configure_training_device()`).

---

## Troubleshooting

| Issue | What to try |
|--------|-------------|
| Report fails after “skipping training” | You had `training_history.pkl` but no `.weights.h5`. Use latest pipeline (requires both for skip), or run `--drop-history --fresh`, or delete the stale `.pkl`. |
| `conda: command not found` | Run `source ~/miniforge3/etc/profile.d/conda.sh` (or your install’s `etc/profile.d/conda.sh`), then `conda activate ar-dermx`. Or run `conda init bash`, restart the terminal. |
| Pipeline skips training | Happens when **both** history and weights exist. Use `--drop-history` and/or `--fresh` to force retrain. |
| `GPU not detected` | Confirm `nvidia-smi` in WSL; reinstall TF CUDA stack per install guide. |
| ImageNet weight errors | Clear stale Keras caches under `~/.keras/models/` in WSL. |

See **`docs/install-instruction.md`** for environment setup.
