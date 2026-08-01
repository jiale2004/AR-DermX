# AR-DermX — Session Handoff

**As of:** 2 Aug 2026  
**Development status:** **FROZEN** (private/local only) — see [`development-freeze.md`](development-freeze.md)  
**Audience:** Next developer, supervisor, or future you resuming after report writing / HPC / device QA.

Related: [`report.md`](report.md) (proposal comparison draft) · [`TODO-list.md`](TODO-list.md) · [`cross-stack-review-2026-07-16.md`](cross-stack-review-2026-07-16.md) · [`supervisor-progress-report.md`](supervisor-progress-report.md) · [`development-freeze.md`](development-freeze.md)

---

## Executive summary

AR-DermX is a **working full-stack screening prototype**: FastAPI + MySQL backend, React web portal, Unity AR iOS app, and the current Run 004 EfficientNet-B0 classifier baseline. Live AR uses a **two-stage pipeline** (YOLO box → EfficientNet crop classification).

**Proposal change (localisation):** Planned **U-Net lesion segmentation was cancelled** and **replaced by YOLO** bounding-box localisation (plus Grad-CAM for explainability on static verify). No U-Net model, mask dataset, or segmentation API exists in the repo; do not resume U-Net unless the freeze is lifted and scope is reopened explicitly.

**Development freeze (17 Jul 2026):** Feature/application work stops at commit **`d42700f`**. Further effort is dissertation/report writing and private supervisor demos. Owner-authorized post-freeze fixes: Unity capture reminder UX (`ad63b36`, 20 Jul); inference EfficientNet stem alignment (`76d5367`, 25 Jul); Run 005 parallel Optuna HPC tooling (`f63ad27`/`30b7353`, 30 Jul — training-only, Run 004 still deployed). Do not share or publicly deploy this build.

**Latest sprint before freeze (14–16 Jul 2026):**

1. **HPC YOLO full retrain** completed on partial lesions dataset; evaluated on lesions test and AR-DermX healthy images.
2. **Full weights** (`runs/detect/full/weights/best.pt`) wired for **Live AR device trial** via `backend/.env` (local only; not committed).
3. **Backend model lifecycle** — FastAPI lifespan preload + `GET /api/v1/health/ready`.
4. **Unity** — persistent capture disclaimer above safe area; gallery button aligned with torch; re-export and device QA completed.
5. **Backend CI** — model-free authentication and scan API contract tests run in GitHub Actions (includes 413/429 scan abuse cases).
6. **Web** — **Try Scan** section restored on landing `/`; **implemented web UI is source of truth** for Figma updates (do not remove product sections to match Figma-only layouts).
7. **Secret hardening** — JWT/MySQL fallbacks removed; ignored environment values are required (`SECRET_KEY` ≥ 32 chars, `DATABASE_URL`, Compose MySQL passwords). Bootstrap sysadmin password remains `123` by project-owner instruction.
8. **Scan abuse protection** — Configurable **10 MiB** transport/file cap (`MAX_SCAN_UPLOAD_BYTES`) and separate per-IP rolling limits for static scan (**10**/60s), Live AR poll (**60**/60s), and live-session (**10**/60s). HTTP **413** / **429** (+ `Retry-After`). Process-local limiter — use Redis before multi-worker deploy.
9. **Cross-stack audit** — Read-only backend/web/iOS/Unity/CI review completed. Backend 26/26 tests and web build passed; web lint and current Swift-only build failed. P0/P1 findings are tracked in [`cross-stack-review-2026-07-16.md`](cross-stack-review-2026-07-16.md).
10. **Home demo non-persistence** — `HomeScanDemo` now uses a dedicated tokenless API method, so signed-in visitors cannot save bundled samples to history. Web authorization-boundary tests pass **2/2** and the production build passes.
11. **P0 privacy closure** — `/admin/users` no longer serializes password hashes; validation/error logs redact submitted input and secrets. Backend suite passes **29/29**. Live-session records remain client-asserted prototype data and are not suitable for trusted clinical records.
12. **Web triage removal** — `/triage` and web triage/advice UI removed by product decision; backend/mobile FR-06 fields retained.

---

## Current tech stack

| Layer | Technology | Notes |
|-------|------------|-------|
| Backend API | Python 3, FastAPI, Uvicorn, SQLAlchemy | JWT auth; routers / schemas / services separation |
| Database | MySQL | Scan records, users, diseases, visualizations |
| Classifier | TensorFlow/Keras EfficientNet-B0 | `run004.weights.h5`; 224×224; Grad-CAM |
| Localisation | Ultralytics YOLOv8n (not U-Net) | U-Net segmentation cancelled; YOLO boxes for Live AR; default prod: `train_tight/best.pt`; trial: `full/best.pt` |
| Web | React 18, Vite, Tailwind | Marketing, auth, `/scan`, admin, home demo |
| Mobile | Unity 6000 + AR Foundation/ARKit, SwiftUI host | iOS 15+; native URLSession for live verify/save |
| ML training (GPU) | WSL2 / Lumiere HPC (L4) | Run 004 prod; YOLO retrain test pipeline under `training_scripts/yolo_retrain_test/` |
| Design | Figma (web + mobile frozen) | Web code leads; Figma follows implemented UI |

---

## What works today

### Backend

- `POST /api/v1/scans/verify` — static image verify (public demo + optional JWT persist).
- `POST /api/v1/scans/verify-raw` — live AR polling (`X-Live-Scan-Poll: 1`).
- `POST /api/v1/scans/live-session` — Stop & Save best live frame; currently client-asserted and unsuitable for trusted clinical records.
- Grad-CAM + original JPEG persistence; `/me/scans/{id}/original` and `/gradcam`.
- Triage (`red` / `orange` / `green`) + clinical advice; consent and quality gates.
- Admin: overview, user scan counts, disease editor. `/admin/users` omits password hashes and per-user scan details.
- Error logs redact validation input, passwords, tokens, authorization/cookie values, and other common secrets.
- `GET /api/v1/health/ready` — classifier + YOLO readiness (basename only).
- Scan abuse protection — streaming size cap + per-route per-IP rate limits (see [`api-contract.md`](api-contract.md)).

### Web (`frontend-web`)

- `/` — hero, **Try the screening model** (`#try-scan`), How it fits together.
- Home demo requests are always anonymous/non-persistent, even when a valid web session exists; `/scan` remains authenticated and persistent.
- `/scan` — authenticated upload with Grad-CAM result.
- `/account`, `/disease-info`, `/admin`, and legal pages. The former `/triage` route and all web triage/advice presentation were removed on 16 Jul 2026.

### iOS / Unity

- Live AR + static capture; soft lighting/distance reminder popup (Capture always available); Unity focus gate disabled; disclaimer on both modes.
- Two-stage live labels: full-image vs in-box classifier.
- History replay + PDF export; client consent gate exists. **Known gaps:** consent purposes share one client key, and Stop & Save can race an in-flight verify.

### ML production baseline

- **Run 004** — ~96.94% test accuracy, 10 triage classes; `run004.weights.h5`.
- **Localisation** — **YOLO** (`runs/detect/train_tight/weights/best.pt`, Grad-CAM pseudo-label tight train). **U-Net segmentation cancelled** (replaced by YOLO boxes + Grad-CAM overlays).

---

## YOLO retrain experiment (Jul 2026)

**Location:** `backend/training_scripts/yolo_retrain_test/`

| Run | Epochs | Train images | Lesions test detection | Healthy FP (AR-DermX, conf 0.10) |
|-----|--------|--------------|------------------------|-------------------------------------|
| Pilot | 20 | ~3k (partial) | 86.7% | ~97.5% |
| Full | 40 | 3,722 (partial) | **88.7%**, mAP50 **0.87** | **12.5%** (10/80) |

**Weights:** `runs/detect/full/weights/best.pt` (gitignored; copy from HPC to Mac for trial).

**Dataset gap:** Source `backend/dataset/lesions/` is **partial** on Mac and HPC:

- train: 3,722 images / 8,800 labels
- val: 0 images / 1,100 labels
- test: 1,100 / 1,100 OK

Complete retrain needs full zip (~8,800 train + ~1,100 val images) before next HPC run.

**Device trial env** (`backend/.env`, local):

```env
YOLO_WEIGHTS_PATH=../runs/detect/full/weights/best.pt
YOLO_CONFIDENCE_THRESHOLD=0.15
```

Rollback: comment those lines and restart API → restores `train_tight` default.

---

## Open / next steps

**During freeze:** do not implement the items below unless the owner lifts the freeze in [`development-freeze.md`](development-freeze.md). Prefer report writing and private demos from commit `d42700f`.

| Priority | Task |
|----------|------|
| Freeze | Feature/application development frozen 17 Jul 2026 at `d42700f` — private/local only |
| Deferred (P0) | Persist live-session results from server-issued proof |
| Constraint | Bootstrap sysadmin password `123` intentionally retained; keep the frozen build private/local |
| Deferred (P1) | Auth rate limits, production reset delivery, decoded-pixel caps, rollback-safe media persistence |
| Deferred (P1) | Separate legal/scan consent; replace release HTTP/LAN/token-storage defaults |
| Deferred (P1) | Repair Swift-only XcodeGen scheme; cancel in-flight live verify before save |
| Deferred (P2) | Expand CI to real app startup/MySQL, web lint/tests, type checks, and native builds |
| Deferred (P2) | Run 005 Optuna for class 07 (Psoriasis) recall |
| Deferred (P2) | Shared (Redis) rate limiter before multi-worker / multi-instance API deploy |
| Postponed | Complete-dataset YOLO retraining and further detector phone tuning |
| Cancelled | U-Net lesion segmentation — replaced by YOLO localisation + Grad-CAM |
| Deferred | Find Doctor (FR-07); 3D inspection (FR-09) |

---

## Key paths

| Item | Path |
|------|------|
| Root Compose env example | `.env.example` |
| Backend env example | `backend/.env.example` |
| Scan body-limit middleware | `backend/app/core/request_body_limit.py` |
| Bounded upload reader | `backend/app/services/bounded_upload_reader.py` |
| Sliding-window rate limiter | `backend/app/services/request_rate_limiter.py` |
| YOLO retrain pipeline | `backend/training_scripts/yolo_retrain_test/` |
| Full weights (local trial) | `runs/detect/full/weights/best.pt` |
| Production YOLO | `runs/detect/train_tight/weights/best.pt` |
| Classifier weights | `backend/models/run004.weights.h5` |
| Live AR Unity doc | `mobile-ios/UnityProject/Assets/AR-DermX/LIVE_SCAN.md` |
| API contract | `docs/api-contract.md` |
| Development freeze notice | `docs/development-freeze.md` |
| Cross-stack review | `docs/cross-stack-review-2026-07-16.md` |
| Backend contract tests | `backend/tests/test_auth_contract.py`, `backend/tests/test_scan_contract.py`, `backend/tests/test_admin_contract.py`, `backend/tests/test_error_logger.py` |
| Backend contract CI | `.github/workflows/backend-contract-tests.yml` |
| Proposal report draft | `docs/report.md` |

---

## HPC quick reference

```bash
cd ~/AR-DermX && source .venv-hpc/bin/activate
cd backend/training_scripts/yolo_retrain_test

# After complete lesions.zip upload:
export LESIONS_ZIP=~/uploads/lesions.zip
python unpack_lesions_zip.py --zip "$LESIONS_ZIP"
python check_lesions_dataset.py
./run_full.sh
```

---

## Git / commit note

Uncommitted local config: root `.env` and `backend/.env` (gitignored). Do not commit weights or populated `.env` files. Copy from `.env.example` / `backend/.env.example` and fill secrets before Compose or Uvicorn.

**Frozen application baseline:** `d42700f` (17 Jul 2026). See [`development-freeze.md`](development-freeze.md).

---

*Last updated: 21 Jul 2026 (U-Net cancelled → YOLO localisation recorded)*
