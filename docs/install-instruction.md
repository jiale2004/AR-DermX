# Installation Instruction (macOS + Windows GPU)

This guide sets up AR-DermX for:
- macOS development
- Windows training with NVIDIA RTX 5060 Ti (GPU) via WSL2

The recommended TensorFlow baseline is `2.21.x` for both environments to keep behavior consistent.

## 1) Version Baseline

- Python: `3.12` (recommended; `3.12.2` is supported)
- TensorFlow: `2.21.x`
- Package manager: `pip` in a virtual environment

## 2) macOS Development Setup

Use this on macOS for local development and validation.

### Step 1: Install Python 3.12

```bash
brew install python@3.12
```

### Step 2: Create and activate virtual environment

From project root:

```bash
cd /path/to/AR-DermX
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
```

### Step 3: Install backend dependencies

```bash
pip install -r backend/requirements.txt
```

### Step 4: Verify TensorFlow install

```bash
python -c "import tensorflow as tf; print('TF:', tf.__version__); print('GPUs:', tf.config.list_physical_devices('GPU'))"
```

Expected:
- Apple Silicon baseline setup is CPU-safe and stable.
- Intel macOS is typically CPU-only.

### Optional Step: Apple Silicon Metal acceleration

Only do this if you specifically want local GPU acceleration on macOS:

```bash
pip install -r backend/requirements-macos-metal.txt
python -c "import tensorflow as tf; print(tf.config.list_physical_devices('GPU'))"
```

If TensorFlow import fails with a `libmetal_plugin.dylib` error, remove Metal plugin and keep the baseline stack:

```bash
pip uninstall -y tensorflow-metal
```

## 3) Windows GPU Training Setup (RTX 5060 Ti)

Use WSL2 Ubuntu for TensorFlow GPU training. Native Windows TensorFlow CUDA GPU support is not officially supported after TF `2.10`.

### Step 1: Install prerequisites on Windows (PowerShell as Administrator)

Install WSL2:

```powershell
wsl --install -d Ubuntu
```

Reboot if prompted, then install/update the NVIDIA Windows driver that supports WSL2 CUDA.

### Step 2: Open Ubuntu (WSL2) and prepare system

```bash
sudo apt update
sudo apt install -y python3.12 python3.12-venv python3-pip build-essential
```

### Step 3: Create and activate virtual environment in WSL2

```bash
cd /mnt/c/path/to/AR-DermX
python3.12 -m venv .venv-wsl
source .venv-wsl/bin/activate
python -m pip install --upgrade pip setuptools wheel
```

### Step 4: Install WSL2 GPU dependencies

```bash
pip install -r backend/requirements-wsl-gpu.txt
```

### Step 5: Verify GPU is visible to TensorFlow

```bash
nvidia-smi
python -c "import tensorflow as tf; print('TF:', tf.__version__); print('GPUs:', tf.config.list_physical_devices('GPU'))"
```

If the GPU list is non-empty, training can use GPU.

### Step 6: Run the project GPU check script

```bash
python backend/training_scripts/testgpu.py
```

## 4) Common Problems and Fixes

- `GPU not detected` in WSL2:
  - Confirm `nvidia-smi` works inside WSL2.
  - Reinstall/update Windows NVIDIA driver with WSL support.
  - Recreate the venv and reinstall `tensorflow[and-cuda]`.

- macOS import error mentioning `libmetal_plugin.dylib`:
  - Your TensorFlow and `tensorflow-metal` versions are incompatible.
  - Keep `backend/requirements.txt` as baseline (CPU-safe).
  - Install Metal only when needed using `backend/requirements-macos-metal.txt`.

- Installed `tensorflow==2.12.x` on Windows:
  - Upgrade to `2.21.0` in WSL2 environment.
  - `2.12.x` is too old for modern RTX 50-series workflows.

- NumPy conflicts:
  - Remove old fixed pins from local env and let pip resolve against TF 2.21.
  - Use a clean venv when upgrading major ML dependencies.

## 5) Repository Mapping

This repository now uses:
- `backend/requirements.txt` for baseline dependencies (`tensorflow==2.21.0`).
- `backend/requirements-wsl-gpu.txt` for WSL2 GPU training (`tensorflow[and-cuda]==2.21.0`).
- `backend/requirements-macos-metal.txt` for optional Apple Silicon Metal acceleration.

