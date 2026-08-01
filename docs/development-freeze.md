# Development Freeze — 17 Jul 2026

**Status:** Feature and application development is **frozen**.  
**Freeze commit:** `d42700f` (`fix(api): close admin hash exposure and redact error logs`) on `main`.  
**Declared:** 17 Jul 2026 by project owner.

Related: [`handoff.md`](handoff.md) · [`TODO-list.md`](TODO-list.md) · [`cross-stack-review-2026-07-16.md`](cross-stack-review-2026-07-16.md) · [`supervisor-progress-report.md`](supervisor-progress-report.md) · [`report.md`](report.md)

## What this freeze means

- No new product features, ML production swaps, or architecture changes unless the owner explicitly lifts the freeze.
- Documentation and dissertation/report writing may continue (typos, figures, proposal comparison) without changing application behaviour.
- Bug-fix commits are allowed only if the owner authorises them for dissertation evidence or private demo stability.
- Owner-authorized UX hotfix (20 Jul 2026): Unity static lighting/distance Capture hard-gates replaced with a Continue/Cancel reminder popup; Laplacian focus gate disabled. Re-export Unity to iOS before device check.
- Report diagrams frozen (23 Jul 2026): `docs/diagrams/01`–`11` sources + PNG/SVG under `docs/diagrams/Exports/` — see [`diagrams/FROZEN.md`](diagrams/FROZEN.md).
- Owner-authorized inference fix (25 Jul 2026): `SkinInferenceService` builds EfficientNet-B0 with ImageNet stem (`weights="imagenet"`) to match training; restores Run 004 metric parity (`76d5367`).
- Owner-authorized Run 005 HPC tooling (30 Jul 2026): `optuna_parallel_runner.py` + `tune_optuna.py` worker mode for 4-GPU parallel Optuna — **training scripts only**; production inference remains Run 004 until deploy criteria pass (`f63ad27`, `30b7353`).
- The frozen build is **private / local only**. Do not share accounts, deploy publicly, or invite external users.

## Frozen baseline (what works)

| Area | Frozen state |
|------|----------------|
| Backend | FastAPI + MySQL; JWT auth; scan verify; Grad-CAM persistence; admin (no password hashes); scan upload/rate limits; readiness health |
| Classifier | Run 004 EfficientNet-B0 (`run004.weights.h5`) |
| Live AR | YOLO + EfficientNet crop pipeline; live-session save is **client-asserted prototype data** |
| Web | Landing Try Scan (tokenless), `/scan`, account, encyclopedia, admin; web triage UI removed |
| iOS / Unity | Static capture + Live AR; disclaimer; history/export |
| Tests | Backend **29/29**; web auth-boundary **2/2**; contract CI present |

## Explicit freeze constraints

1. Bootstrap sysadmin remains `sysadmin` / `123` for the private local workflow only.
2. `/scans/live-session` rows are **not** trusted clinical records until server-issued proof exists.
3. Remaining P0/P1/P2 items in the cross-stack review stay on the backlog; they are **deferred until unfreeze**, not cancelled.
4. Complete YOLO retrain, Run 005, Find Doctor, and 3D inspection remain postponed/deferred as previously recorded.

## Allowed after freeze (without “unfreeze”)

- Writing and revising `docs/report.md` / Final Report materials.
- Exporting figures/diagrams and fixing documentation accuracy that does not change code behaviour.
- Local private demos to the supervisor using the frozen commit.
- Regenerating ignored local assets (weights copy, `.env`, Figma PNG exports) as needed for demos.

## Requires explicit unfreeze

- Any commit that changes backend, web, iOS, Unity, Docker, or CI behaviour.
- Shared or production deployment.
- Sysadmin password rotation for a wider audience (required before any non-private use).
- Closing remaining review findings (live-session integrity, auth rate limits, reset delivery, consent separation, etc.).

## How to unfreeze later

1. Owner decision recorded in `docs/TODO-list.md` and this file (date + reason).
2. Re-open the prioritized backlog from [`cross-stack-review-2026-07-16.md`](cross-stack-review-2026-07-16.md).
3. Prefer starting from freeze commit `d42700f` (or a later freeze tag if one is created).

*Last updated: 2 Aug 2026 (Run 005 parallel Optuna tooling + Week 18 logbook sync)*
