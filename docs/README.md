# AR-DermX Docs Index

Use these guides for local setup and verification:

- Application TODO / roadmap: [`TODO-list.md`](TODO-list.md) (rolling **recent implementation progress** at top)
- **Weekly logbook / supervisor progress report:** [`supervisor-progress-report.md`](supervisor-progress-report.md) — narrative account of work done each week (from 4 May 2026), including rationale, technical decisions, and cumulative status
- Web app (routes, auth, UI stack): [`frontend-web/README.md`](../frontend-web/README.md)
- Web design system (colors, typography, shells): [`frontend-web/DESIGN.md`](../frontend-web/DESIGN.md)
- Installation (macOS + Windows WSL2 GPU): `docs/install-instruction.md`
- Model training (WSL2 Ubuntu): `docs/training-instructions.md`
- Docker Compose local stack: `docs/docker-instruction.md`
- API testing with Postman Desktop: `docs/testing-instruction.md`
- Connectivity and auth testing: `docs/connectivity-testing.md`
- Image verification testing: `docs/image-verification-instruction.md`

## Quick Start

Use **macOS** for current application development (frontend, backend, docs, API checks). Use **Windows + WSL2** when you are ready to continue machine-learning training.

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

### Windows + WSL2 (GPU training)

```bash
python3.12 -m venv .venv-wsl
source .venv-wsl/bin/activate
pip install -r backend/requirements-wsl-gpu.txt
```

For full platform-specific steps and troubleshooting, follow `docs/install-instruction.md`.

## Unity (`mobile-ios/UnityProject`)

- Version control `Assets/`, `Packages/`, and `ProjectSettings/`.
- Generated folders (`Library/`, `Temp/`, `Logs/`, `UserSettings/`, etc.) are listed in the root `.gitignore` under `mobile-ios/UnityProject/`. Open the project in Unity Editor; it will recreate local caches.
