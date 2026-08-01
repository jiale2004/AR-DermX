# AR-DermX Backend

This directory contains the FastAPI backend, SQLAlchemy/MySQL persistence layer, authentication routes, scan verification service, EfficientNet-B0 inference code, and ML training utilities.

Use this README for backend setup and local API work. The root `README.md` explains the application at a product level.

## Runtime Scope

- Python 3.12 is recommended for local development.
- FastAPI serves the API from `main.py`.
- MySQL is the application database.
- SQLAlchemy ORM owns database access.
- JWT bearer tokens protect authenticated and sysadmin routes.
- TensorFlow `2.21.0` is the baseline ML runtime.
- **Production weights:** `backend/models/run004.weights.h5` (Run 004, 10 classes). Override via `H5_WEIGHTS_FILE` in `.env` or `backend/models/training_run_manifest.json` (local, gitignored). Weights are not committed; copy from the training host or use `download_weights.sh` when `WEIGHTS_URL` is set.

## Clients

The React SPA in [`frontend-web/`](../frontend-web/README.md) calls this API (`/api/v1`, JWT bearer). Development CORS accepts localhost and typical LAN origins via `CORSMiddleware` regex in `backend/main.py`; when testing phones on your network, bind Uvicorn to `0.0.0.0` per `docs/connectivity-testing.md`.

**User timestamps:** Registration and login times are stored as UTC-aware instants (`register_date`, `last_login_date`). MySQL ``DATETIME`` columns may surface as naive UTC from the driver; the admin user list endpoint normalizes them to explicit UTC before JSON so clients interpret the instant correctly. The admin dashboard formats those fields in **`Asia/Hong_Kong`** (GMT+8).

## Local Backend Setup

From the repository root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
pip install -r backend/requirements.txt
```

Copy the environment example and update secrets or database settings as needed:

```bash
cp backend/.env.example backend/.env
```

For local Docker-based MySQL and API startup, prefer the repository-level Compose file:

```bash
docker compose up -d --build
```

Detailed Docker instructions are in `docs/docker-instruction.md`.

## Run The API Without Docker

Start MySQL first, then run the API from this directory so imports and `.env` resolution stay simple:

```bash
cd backend
uvicorn main:app --reload
```

Default local API base URL:

```text
http://localhost:8000/api/v1
```

## Verify The Backend

From the repository root:

```bash
python backend/scripts/connectivity_check.py --base-url http://localhost:8000
python backend/scripts/bootstrap_smoke_test.py --base-url http://localhost:8000
python backend/scripts/auth_smoke_test.py --base-url http://localhost:8000
```

Useful health endpoints:

```bash
curl http://localhost:8000/api/v1/health
curl http://localhost:8000/api/v1/health/ready
curl http://localhost:8000/api/v1/health/db
```

`/health` is process liveness and always remains lightweight. `/health/ready`
reports the shared classifier and optional YOLO state. It returns HTTP **200**
when the required classifier is ready (including a `degraded` payload when only
enabled YOLO is unavailable), or HTTP **503** when the classifier is unavailable.
Model fields contain artifact basenames only; local filesystem directories are
never returned. YOLO is optional, so `YOLO_DETECTION_ENABLED=false` does not
reduce basic API readiness.

FastAPI lifespan owns one `ModelLifecycleService` and one shared
`ScanVerificationService`. Configured startup preload runs there before the app
accepts traffic. Weight or model-load failures after service construction are
logged without stopping auth or liveness routes, and a later scan request retries
classifier loading. Required runtime packages are still imported during real app
startup; the lightweight CI suite does not yet boot `main.app`, so startup coverage
remains pending.

### Automated contract tests

Authentication, scan-upload, live-poll, persistence, and response-schema
contracts run without MySQL or model weights. Tests use an isolated in-memory
SQLite database and inject a deterministic scan service; production continues
to use MySQL and the configured EfficientNet/YOLO services.

From the repository root:

```bash
python -m pip install -r backend/requirements-ci.txt
cd backend
python -m unittest discover -s tests -v
```

GitHub Actions runs the same command for backend changes using
`.github/workflows/backend-contract-tests.yml`. The lightweight CI dependency
set intentionally excludes TensorFlow, OpenCV, and Ultralytics.

### Scan request limits

The scan routes enforce a 10 MiB image limit by default. Multipart and raw
payloads are bounded before inference, and oversized requests return HTTP 413.
Per-IP rolling limits default to 10 static scans, 60 live polls, and 10
live-session saves per 60 seconds. HTTP 429 responses include `Retry-After`.

Configure these values with `MAX_SCAN_UPLOAD_BYTES`,
`SCAN_RATE_LIMIT_WINDOW_SECONDS`, `SCAN_STATIC_RATE_LIMIT_REQUESTS`,
`SCAN_LIVE_RATE_LIMIT_REQUESTS`, and
`SCAN_LIVE_SESSION_RATE_LIMIT_REQUESTS`. The limiter is process-local; use a
shared Redis-backed implementation before scaling to multiple API workers.

### Security review status

The 16 Jul 2026 cross-stack review initially identified admin password-hash
exposure and sensitive validation-log input; both are now fixed and covered by
the **29-test** backend suite. Client-asserted live-session results, missing
auth-route rate limits/reset delivery, decoded-pixel limits, and rollback-safe
media persistence remain production blockers and are **deferred under the
17 Jul 2026 development freeze** (baseline `d42700f`). Live-session rows are
prototype data and are not suitable for trusted clinical records. Treat this
backend as an integrated private prototype until the remaining findings in
[`docs/cross-stack-review-2026-07-16.md`](../docs/cross-stack-review-2026-07-16.md)
are closed after an explicit unfreeze — see
[`docs/development-freeze.md`](../docs/development-freeze.md).

## User profile

Authenticated users can read and update optional profile fields.

**Read** (included in `GET /api/v1/auth/me`):

- `display_name`, `age`, `sex`, `phone`, `city` (all optional; may be `null`)

**Update** (`PATCH /api/v1/me/profile`, bearer JWT):

```bash
curl -X PATCH "http://localhost:8000/api/v1/me/profile" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"display_name":"Ada","age":30,"sex":"female","phone":"+85212345678","city":"Hong Kong"}'
```

- Send `null` for a field to clear it.
- `sex` must be one of: `female`, `male`, `other`, `prefer_not_to_say`.
- Username (`id`) and email are not editable on this route.

Startup `init_db.py` adds profile columns to existing local `users` tables when missing.

## Scan history media

Authenticated users can list past scans and download stored media when persistence ran at verify time.

**List** (`GET /api/v1/me/scans`, bearer JWT):

- Returns `has_original_image` and `has_gradcam` per row (live AR sessions typically have neither).

**Detail** (`GET /api/v1/me/scans/{scan_id}`):

- Includes `body_part` when stored on static captures.

**Download** (bearer JWT, ownership enforced):

```bash
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/me/scans/42/original" -o scan-42-original.jpg

curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/me/scans/42/gradcam" -o scan-42-gradcam.jpg
```

Original JPEGs live under `backend/uploads/scans/`; Grad-CAM paths are stored in `visualization_records.heatmap_path`. Live AR session rows use the `(live-ar-session)` marker and have no image file.

## Scan Verification

The scan verification endpoint accepts multipart image uploads and optional **body-part metadata** for anatomical prior filtering (Approach 1 — no model retrain).

**Auth and persistence:** the endpoint is **public**. JWT is optional.

| Scenario | Inference | Persist |
| -------- | --------- | ------- |
| No JWT | Yes | No |
| Valid JWT, no `X-Live-Scan-Poll` | Yes | Yes (`scan_mode=static_capture`) |
| Valid JWT + `X-Live-Scan-Poll: 1` | Yes (live mode) | No |
| No JWT + live poll | Yes (live mode) | No |

Route catalog: [`docs/api-contract.md`](../docs/api-contract.md).

```bash
curl -X POST "http://localhost:8000/api/v1/scans/verify" \
  -F "image=@../assets/sample_scans/sample_scan_02(P).png" \
  -F "body_part=trunk"
```

Ensure `backend/models/run004.weights.h5` exists locally and `H5_WEIGHTS_FILE=run004.weights.h5` in `.env`. A successful response includes:

- `"model_ready": true`
- `predicted_label` (after prior) and `raw_predicted_label` (before prior)
- `confidence (%)` (adjusted) and `raw confidence (%)` (raw softmax; identical when `body_part` omitted)
- `top_predictions` (top-3), `low_confidence`, `anatomical_prior_applied`
- `triage_level` (`red` / `orange` / `green`) and `clinical_advice` (FR-06)
- `gradcam_image_base64` when Grad-CAM generation succeeds

**Web upload quality gate:** blurry or under-exposed images are rejected with HTTP **422** before inference (`ImageQualityService`).

Authenticated verify also **persists** the original image and Grad-CAM JPEG to disk (see Scan history media above). Live polls with `X-Live-Scan-Poll: 1` skip persistence.

**Live AR session save** (Unity Stop & Save): JWT is required to persist (`saved: true`). Unauthenticated calls return HTTP 200 with `saved: false`.

```bash
curl -X POST "http://localhost:8000/api/v1/scans/live-session" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"predicted_label":"Acne and Rosacea","confidence_percent":88.5,"mode":"live_ar","session_frame_count":8}'
```

Persists `scan_mode=live_ar` on `scan_records` (no image file; marker path `(live-ar-session)`). Static authenticated verify saves use `scan_mode=static_capture`.

Key modules: `app/ml/anatomical_priors.py`, `app/ml/gradcam.py`, `app/services/scan_verification_service.py`.

### Live AR YOLO overlay (default model)

Live scan polls (`X-Live-Scan-Poll: 1` on `POST /api/v1/scans/verify-raw`) skip Grad-CAM and return `detections[]` using a **two-stage** pipeline:

1. **YOLO** localizes a region (box coordinates on the 224×224 frame).
2. **EfficientNet-B0** classifies each YOLO crop; `detections[].label` and `confidence (%)` are from the classifier, not YOLO's class head.

The response still includes a **full-frame** `raw_predicted_label` / `raw confidence (%)` for the status line. **The active default YOLO weights are the in-repo tight pseudo-label model:**

```text
runs/detect/train_tight/weights/best.pt
```

Smoke test (direct inference + live verify + optional HTTP):

```bash
python backend/scripts/yolo_live_smoke_test.py
python backend/scripts/yolo_live_smoke_test.py --base-url http://localhost:8000
```

**Trying Roboflow or other pretrained YOLO later:** export as Ultralytics YOLOv8 `.pt`, copy into `backend/models/`, set `YOLO_WEIGHTS_PATH` in `.env`, and restart the API. Box geometry comes from YOLO; overlay labels always come from EfficientNet on the crop.

More detailed instructions:

- `docs/anatomical-prior-filtering.md` — full feature reference
- `docs/image-verification-instruction.md` — Postman / cURL
- `docs/testing-instruction.md`
- `docs/connectivity-testing.md`

## ML Training Environment

Use Windows + WSL2 Ubuntu for final EfficientNet-B0 training, Optuna tuning, evaluation report generation, and final weights export.

For WSL2 GPU setup:

```bash
python3.12 -m venv .venv-wsl
source .venv-wsl/bin/activate
pip install -r backend/requirements-wsl-gpu.txt
```

If TensorFlow cannot find CUDA libraries in a conda environment, use the activation hook:

```bash
source backend/wsl-gpu/conda-activate.d-cuda_tf.sh
```

Training workflow details are in `docs/training-runs/training-instructions.md`.

**Run 005 parallel Optuna (4-GPU Lumiere):** from `backend/training_scripts`, use `optuna_parallel_runner.py` to split trials across GPUs on `gpu-24c-l40s-4g` nodes (shared SQLite study). See module docstring and [`docs/training-runs/run-005-optuna-class07-focus.md`](../docs/training-runs/run-005-optuna-class07-focus.md). Worker logs and Optuna DB remain gitignored until results are promoted.

## Important Development Notes

- Keep routers, schemas, models, core helpers, and services separated.
- Do not store uploaded image binaries in MySQL. Store paths to files or object storage.
- Keep classification on EfficientNet-B0 and resize inference inputs to 224x224.
- **Inference stem parity:** `SkinInferenceService` must build EfficientNet-B0 with `weights="imagenet"` (ImageNet stem Rescaling layer) to match `ModelBuilder` training graph. Using `weights=None` loads Run 004 checkpoints but silently degrades accuracy (~96.94% → ~93.36% test). Ensure `~/.keras/models/` ImageNet cache is available or fix network before startup.
- Grad-CAM targets EfficientNet-B0 `top_activation` via pre-softmax logits (`GRADCAM_LAYER_NAME` in `classifier_constants.py`). See `docs/anatomical-prior-filtering.md`.
- Anatomical priors are applied in `anatomical_priors.py`; tune `_ZONE_PRIOR_OVERRIDES` from production logs.
- Replace default secrets and default sysadmin credentials before shared or production deployment.
