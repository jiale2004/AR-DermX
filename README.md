# AR-DermX

AR-DermX is a machine learning-driven skin screening application enhanced with augmented reality capture workflows. It is intended as a public-facing screening and education tool that helps users capture skin images, receive preliminary model output, and review non-diagnostic screening results.

The application combines a FastAPI backend, MySQL persistence, an EfficientNet-B0 image classifier, Grad-CAM explainability, a React web portal, and a Unity AR Foundation iOS client.

## What The Application Does

- Guides users through AR-assisted skin image capture (**static photo**, **Live AR Scan** with YOLO detection overlay, or **batch gallery upload** on iOS).
- Sends captured images to the backend for ML-based screening.
- Classifies images across **10 triage-aligned condition labels** (Run 004 layout; see `backend/app/ml/classifier_constants.py`).
- Applies **anatomical prior filtering** when the user tags the body zone (face, trunk, legs, etc.) — favours clinically plausible conditions without retraining the model.
- Returns prediction confidence, **top-3 alternatives**, low-confidence flags, **Grad-CAM** explainability overlays, and (live AR) **YOLO bounding-box detections** when enabled. Backend/mobile triage fields remain available for FR-06, but the web client does not display a triage interface.
- Enforces **capture quality gates** (lighting, distance, focus on mobile; blur/brightness on web) before accepting uploads (FR-04).
- Presents client-side **consent gates** before first scan on web and iOS; versioned, server-side consent records remain pending (FR-02 hardening).
- Stores authenticated user scan history with **saved original images and Grad-CAM overlays**; iOS and web support **history replay and PDF export**.
- Gives sysadmins visibility into aggregate scan and disease statistics.
- Provides web and mobile surfaces for account access, results, and operational review.

AR-DermX is not a clinical diagnosis system. Its outputs should be presented as screening information and should encourage users to seek qualified medical advice when appropriate.

**Development status (17 Jul 2026):** Feature and application development is **frozen** at commit `d42700f` for private/local use and dissertation writing. Later commits on `main` are limited to documentation, tooling, and owner-authorized fixes (see [`docs/development-freeze.md`](docs/development-freeze.md)).

## Diagnostic Scope

Run 004 uses **10 triage classes** (one DermNet raw folder per class). User-facing labels match `SKIN_CLASS_LABELS` in `classifier_constants.py`: Healthy; Atopic Dermatitis; Acne and Rosacea; Fungal Ringworm; Bacterial Cellulitis; Herpes, HPV, and Other STDs; Psoriasis, Lichen Planus, and Related Diseases; Scabies, Lyme Disease, and Other Infestations and Bites; Urticaria (Hives); Melanoma, Skin Cancer, Nevi, and Moles. These cover the original product areas:

- Acne
- Eczema / Atopic Dermatitis
- Bacterial Infections
- Fungal Infections
- Human Papillomavirus
- Psoriasis
- Melanoma

Training and evaluation details: `docs/training-runs/run-004-seeded-optuna-all-images.md`.

## Major Components

- `backend`: FastAPI API, JWT authentication, SQLAlchemy/MySQL models, scan verification, EfficientNet-B0 inference, and ML training scripts.
- `frontend-web`: React/Vite web portal for public marketing pages, **Figma clinical theme** (`#4274D9` / `#0A2947`), JWT sign-in and registration (email or username), password reset, **terms/privacy consent**, **user profile** (display name, age, sex, phone, city), scan history with **media replay and export**, **searchable** disease encyclopedia (`/disease-info`), **home sample scan demo** (`#try-scan`, always anonymous/non-persistent), protected **`/scan`** upload (consent gate, quality check, raw model + Grad-CAM), shared footer with screening disclaimer, LAN-friendly API host resolution and CORS options for mobile testing, and the sysadmin dashboard (including a user directory backed by `/api/v1/admin/users`). The retired `/triage` route, badges, clinical-advice panels, and patient queue are not part of the web product. Implementation detail: [`frontend-web/README.md`](frontend-web/README.md), design tokens: [`frontend-web/DESIGN.md`](frontend-web/DESIGN.md).
- `mobile-ios/NativeApp`: Native Swift / SwiftUI host app. Owns lifecycle, authentication (JWT), **consent gate**, dashboard, **profile settings**, scan history with **media replay and PDF export**, **searchable** disease info, settings, and REST networking. Unity AR embeds as a library for capture and **Live AR verify polling**; anatomical prior picker disabled by default via `ScanFeatureFlags`. See [`docs/mobile-ios-unity-integration.md`](docs/mobile-ios-unity-integration.md).
- `mobile-ios/UnityProject`: Unity AR Foundation project. Mode menu (**Live AR Scan** vs **AR Capturing**), shared guidance UI, static JPEG handoff to Swift; live path polls `POST /scans/verify-raw` from Unity (via native iOS URLSession) using JWT passed from Swift. See [`mobile-ios/UnityProject/Assets/AR-DermX/LIVE_SCAN.md`](mobile-ios/UnityProject/Assets/AR-DermX/LIVE_SCAN.md).
- `docs`: product, setup, testing, Docker, training, and roadmap documentation.
- `assets`: sample scan assets used for local validation.
- `postman`: API request collections for manual and smoke testing.

## Application Flow

1. A user registers or signs in (native Swift on iOS, React on web).
2. Inside the iOS app, the user opens the Scan tab; Swift loads the embedded Unity AR module and shows a **mode menu**.
3. **AR Capturing (static):** Unity renders distance, lighting, and torch guidance, captures a photo (or gallery pick), and returns JPEG to Swift → optional body-part picker (disabled by default) → Swift `POST /api/v1/scans/verify` + Grad-CAM result UI.
4. **AR Live Scan:** Unity uses the same guidance UI, polls `/scans/verify-raw` every ~2 s via native iOS URLSession (**without** `body_part`; raw model + optional YOLO detections), then **Stop & Save** persists the client-selected best result via `POST /api/v1/scans/live-session`. These client-asserted rows are prototype/demo data, not trusted clinical records.
5. **Gallery batch (iOS):** User selects up to 100 photos; Swift uploads each (raw model when body-part flag is off) and shows aggregated results.
6. **Web:** Home page **sample scan demo** (always tokenless/non-persistent, even when signed in) or authenticated **`/scan`** upload — consent gate, quality check, raw model inference, confidence/top alternatives, and Grad-CAM. No web triage status or advice is rendered.
7. The backend preprocesses to 224×224 and runs EfficientNet-B0 inference (`run004.weights.h5`); static paths may apply **anatomical Bayesian priors** when `body_part` is sent, while live polls optionally run YOLO detection. Backend/mobile contracts still include FR-06 triage fields for non-web consumers.
8. Persisted scan results (`scan_mode`: `static_capture` or `live_ar`) store originals and Grad-CAM JPEGs when authenticated; history exposes **`/me/scans/{id}/original`** and **`/gradcam`** for replay and export. Users may update **profile** fields via `PATCH /me/profile`.

## Documentation

Start here for project planning and implementation context:

- **Development freeze (17 Jul 2026):** [`docs/development-freeze.md`](docs/development-freeze.md) — feature work frozen at `d42700f`; private/local only; later commits are docs, tooling, or owner-authorized fixes
- Application TODO and roadmap: [`docs/TODO-list.md`](docs/TODO-list.md) (includes a short **recent implementation progress** log; open items deferred until unfreeze)
- Cross-stack code review and production-hardening findings: [`docs/cross-stack-review-2026-07-16.md`](docs/cross-stack-review-2026-07-16.md)
- **Anatomical prior filtering + Grad-CAM:** [`docs/anatomical-prior-filtering.md`](docs/anatomical-prior-filtering.md)
- **Live AR Scan (Unity):** [`mobile-ios/UnityProject/Assets/AR-DermX/LIVE_SCAN.md`](mobile-ios/UnityProject/Assets/AR-DermX/LIVE_SCAN.md)
- Full documentation index: [`docs/README.md`](docs/README.md)
- Backend setup and local API work: [`backend/README.md`](backend/README.md)
- Docker local stack: [`docs/docker-instruction.md`](docs/docker-instruction.md)
- API and scan verification testing: [`docs/testing-instruction.md`](docs/testing-instruction.md)
