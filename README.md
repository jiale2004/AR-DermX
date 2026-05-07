# AR-DermX

AR-DermX is a machine learning-driven skin disease diagnostic tool with AR-assisted workflows.

## Documentation

- Main docs index: `docs/README.md`
- Installation guide: `docs/install-instruction.md`
- API testing guide: `docs/testing-instruction.md`

## Environment Setup

Current machine split:

- **macOS**: use for web/frontend work, FastAPI backend work, API validation, docs, and general development.
- **Windows + WSL2**: use for machine-learning training, Optuna tuning, evaluation PDF generation, and final EfficientNet-B0 weights.

### macOS (development)

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

Optional Apple Silicon GPU acceleration for local experiments only; final ML training should still be done on Windows + WSL2:

```bash
pip install -r backend/requirements-macos-metal.txt
```

### Windows (GPU training via WSL2)

Use **Ubuntu 22.04** (or newer) under WSL2 and a recent **Windows NVIDIA driver** (`nvidia-smi` inside WSL should list your GPU). TensorFlow uses **CUDA 12 libraries from pip**, not a separate toolkit install on Windows.

**Python 3.12**: either install `python3.12` and `python3.12-venv` from apt (often via the [deadsnakes](https://launchpad.net/~deadsnakes/+archive/ubuntu/ppa) PPA) and use a normal venv, or use Miniforge/conda below (no sudo for base Python).

**venv (repo root)**

```bash
python3.12 -m venv .venv-wsl
source .venv-wsl/bin/activate
# After install, expose pip’s CUDA libs (each new shell):
#   source backend/wsl-gpu/conda-activate.d-cuda_tf.sh
pip install -r backend/requirements-wsl-gpu.txt
```

**Conda example (optional)** — conda env **`ar-dermx`**, interpreter at `~/miniforge3/envs/ar-dermx`:

```bash
source ~/miniforge3/etc/profile.d/conda.sh
conda activate ar-dermx
pip install -r backend/requirements-wsl-gpu.txt
```

After creating the conda env once, install the activation hook so **TensorFlow** can find NVIDIA’s pip wheels (**required** for GPU in many WSL setups):

```bash
mkdir -p ~/miniforge3/envs/ar-dermx/etc/conda/activate.d
cp backend/wsl-gpu/conda-activate.d-cuda_tf.sh \
  ~/miniforge3/envs/ar-dermx/etc/conda/activate.d/cuda_tf.sh
```

Same hook idea applies if you manage `LD_LIBRARY_PATH` yourself instead of conda: see `backend/wsl-gpu/conda-activate.d-cuda_tf.sh`.

**Smoke test**

```bash
python -c "import tensorflow as tf; print(tf.__version__, tf.config.list_physical_devices('GPU'))"
```

On newer GPUs you may see a TensorFlow message about **compute capability** (e.g. **12.x**) and JIT from PTX; that is expected until prebuilt kernels exist for your card.

## Notes

- TensorFlow baseline in this repo is `2.21.0`.
- For NVIDIA GPU training on Windows, use WSL2 (Ubuntu) and the WSL GPU requirements file.
- Apple Metal acceleration is optional and isolated in `backend/requirements-macos-metal.txt`.
