# AR-DermX

AR-DermX is a machine learning-driven skin disease diagnostic tool with AR-assisted workflows.

## Documentation

- Main docs index: `docs/README.md`
- Installation guide: `docs/install-instruction.md`
- API testing guide: `docs/testing-instruction.md`

## Environment Setup

### macOS (development)

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

Optional Apple Silicon GPU acceleration:

```bash
pip install -r backend/requirements-macos-metal.txt
```

### Windows (GPU training via WSL2)

```bash
python3.12 -m venv .venv-wsl
source .venv-wsl/bin/activate
pip install -r backend/requirements-wsl-gpu.txt
```

## Notes

- TensorFlow baseline in this repo is `2.21.0`.
- For NVIDIA GPU training on Windows, use WSL2 (Ubuntu) and the WSL GPU requirements file.
- Apple Metal acceleration is optional and isolated in `backend/requirements-macos-metal.txt`.
