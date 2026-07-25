# AR-DermX Docs Index

Use these guides for local setup and verification:

- **Development freeze (17 Jul 2026):** [`development-freeze.md`](development-freeze.md) — feature work frozen at `d42700f`; private/local only; report writing may continue
- Application TODO / roadmap: [`TODO-list.md`](TODO-list.md) (rolling **recent implementation progress** at top; open items deferred until unfreeze)
- **Cross-stack code review (16 Jul 2026):** [`cross-stack-review-2026-07-16.md`](cross-stack-review-2026-07-16.md) — prioritized findings; P0 items 1, 2, and 4 closed the same day; live-session integrity remains open (deferred under freeze)
- **Session handoff (current state):** [`handoff.md`](handoff.md) — resume after report writing, HPC, device QA, or team change
- **Project report draft:** [`report.md`](report.md) — Section 1: tech stack and progress (for proposal comparison)
- **Weekly logbook / supervisor progress report:** [`supervisor-progress-report.md`](supervisor-progress-report.md) — narrative account of work done each week (from 4 May 2026 through **26 Jul 2026**), including rationale, technical decisions, and cumulative status
- **Final-report diagrams (FROZEN 23 Jul 2026):** [`diagrams/README.md`](diagrams/README.md) — draw.io sources + PNG/SVG exports under [`diagrams/Exports/`](diagrams/Exports/)
- **Training run log:** [`training-runs/README.md`](training-runs/README.md) — Run 004 is current production baseline (`run004.weights.h5`)
- Web app (routes, auth, profile, UI stack): [`frontend-web/README.md`](../frontend-web/README.md)
- Web design system (colors, typography, shells): [`frontend-web/DESIGN.md`](../frontend-web/DESIGN.md)
- Web scan upload (`/scan`, raw model + Grad-CAM) and home sample demo (`#try-scan`): [`frontend-web/README.md`](../frontend-web/README.md)
- Figma source (web UI prototype, MCP-connected): [`figma_instructions/figma-instructions.md`](figma_instructions/figma-instructions.md)
- **Figma handoff (tokens, components, breakpoints, states):** [`figma_instructions/figma-handoff.md`](figma_instructions/figma-handoff.md)
- Figma mobile plan + `UI/` screenshot inventory: [`figma_instructions/figma-mobile-ui-plan.md`](figma_instructions/figma-mobile-ui-plan.md) — canonical page `03 Mobile iOS UI (FROZEN)`
- Figma mobile QA (Phase 5) + exports: [`figma_instructions/figma-mobile-qa.md`](figma_instructions/figma-mobile-qa.md), [`figma-exports/mobile/`](figma-exports/mobile/)
- Figma web UI exports (desktop W00–W14 plus W05b/W11b states; W15 triage retired): [`figma-exports/WebUI/`](figma-exports/WebUI/)
- iOS + Unity integration: [`mobile-ios-unity-integration.md`](mobile-ios-unity-integration.md)
- **Live AR Scan (Unity):** [`../mobile-ios/UnityProject/Assets/AR-DermX/LIVE_SCAN.md`](../mobile-ios/UnityProject/Assets/AR-DermX/LIVE_SCAN.md) — two-stage live pipeline: YOLO box + EfficientNet crop classification
- Installation (macOS + Windows WSL2 GPU): [`install-instruction.md`](install-instruction.md)
- Model training (WSL2 / Lumiere HPC): [`training-runs/training-instructions.md`](training-runs/training-instructions.md)
- Docker Compose local stack: [`docker-instruction.md`](docker-instruction.md)
- API testing with Postman Desktop: [`testing-instruction.md`](testing-instruction.md)
- Connectivity and auth testing: [`connectivity-testing.md`](connectivity-testing.md)
- **API contract index (auth / scans / admin):** [`api-contract.md`](api-contract.md)
- Image verification testing: [`image-verification-instruction.md`](image-verification-instruction.md)
- **Anatomical prior filtering + Grad-CAM (flagship triage feature):** [`anatomical-prior-filtering.md`](anatomical-prior-filtering.md)
- **Weekly docs automation (Sunday 23:59 MYT):** [`automation/weekly-docs-logbook-automation.md`](automation/weekly-docs-logbook-automation.md)
- **Final-report diagrams (draw.io):** [`diagrams/README.md`](diagrams/README.md) — ERD, use case, component, deployment, class, sequence, activity, state, ML pipeline (Word export guide included)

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

For full platform-specific steps and troubleshooting, follow [`install-instruction.md`](install-instruction.md).

## Model weights (local, not in Git)

Training checkpoints live under `backend/models/` (gitignored). **Production default:** `run004.weights.h5` (Run 004, 10-class triage layout).

After cloning or on a new machine:

1. Copy `run004.weights.h5` from your training host (or set `WEIGHTS_URL` and run `backend/download_weights.sh` when a release URL exists).
2. Set `H5_WEIGHTS_FILE=run004.weights.h5` in `backend/.env` (matches `.env.example`).
3. Optionally copy `training_scripts/hparams/run_004_triage10_hparams.json` → `backend/models/active_training_hparams.json` and add `training_run_manifest.json` (see Run 004 doc).
4. Restart Uvicorn; confirm `model_ready: true` on `POST /api/v1/scans/verify` and non-null `gradcam_image_base64` when `heatmap_summary.max_value > 0`.
5. Optional: send `body_part=face` (or other zone) to verify anatomical prior fields — see [`anatomical-prior-filtering.md`](anatomical-prior-filtering.md).

## Unity (`mobile-ios/UnityProject`)

- Version control `Assets/`, `Packages/`, and `ProjectSettings/`.
- Generated folders (`Library/`, `Temp/`, `Logs/`, `UserSettings/`, etc.) are listed in the root `.gitignore` under `mobile-ios/UnityProject/`. Open the project in Unity Editor; it will recreate local caches.
- iOS Xcode export (`mobile-ios/Builds/`) is gitignored; embed via [`mobile-ios-unity-integration.md`](mobile-ios-unity-integration.md).
