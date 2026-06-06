# AR-DermX

AR-DermX is a machine learning-driven skin screening application enhanced with augmented reality capture workflows. It is intended as a public-facing triage and education tool that helps users capture skin images, receive preliminary model output, and review non-diagnostic screening results.

The application combines a FastAPI backend, MySQL persistence, an EfficientNet-B0 image classifier, Grad-CAM explainability, a React web portal, and a Unity AR Foundation iOS client.

## What The Application Does

- Guides users through AR-assisted skin image capture.
- Sends captured images to the backend for ML-based screening.
- Classifies images across **10 triage-aligned condition labels** (Run 004 layout; see `backend/app/ml/classifier_constants.py`).
- Returns prediction confidence and explainability metadata for review.
- Stores authenticated user scan history when persistence is enabled.
- Gives sysadmins visibility into aggregate scan and disease statistics.
- Provides web and mobile surfaces for account access, results, and operational review.

AR-DermX is not a clinical diagnosis system. Its outputs should be presented as screening information and should encourage users to seek qualified medical advice when appropriate.

## Diagnostic Scope

Run 004 uses **10 triage classes** (one DermNet raw folder per class). User-facing labels include Healthy, Atopic Dermatitis, Acne and Rosacea, Fungal Ringworm, Bacterial Cellulitis, Herpes/HPV/STDs, Psoriasis/Lichen group, Scabies/Lyme/infestations, Urticaria (Hives), and Melanoma/skin cancer/nevi/moles. These cover the original product areas:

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
- `frontend-web`: React/Vite web portal for public marketing pages, animated themed landing/auth shells, JWT sign-in and registration (email or username), password reset, user scan history and disease info (`/disease-info`), shared footer with screening disclaimer, LAN-friendly API host resolution and CORS options for mobile testing, and the sysadmin dashboard (including a user directory backed by `/api/v1/admin/users`). Implementation detail: [`frontend-web/README.md`](frontend-web/README.md), design tokens: [`frontend-web/DESIGN.md`](frontend-web/DESIGN.md).
- `mobile-ios/NativeApp`: Native Swift / SwiftUI host app. Owns lifecycle, authentication (JWT), dashboard, scan history, disease info, settings, and REST networking. Unity AR embeds as a library for capture; see [`docs/mobile-ios-unity-integration.md`](docs/mobile-ios-unity-integration.md).
- `mobile-ios/UnityProject`: Unity AR Foundation project. In the hybrid architecture, Unity is embedded as a library inside the native Swift app and only activated on demand for the AR skin-scan capture step. Networking remains in Swift.
- `docs`: product, setup, testing, Docker, training, and roadmap documentation.
- `assets`: sample scan assets used for local validation.
- `postman`: API request collections for manual and smoke testing.

## Application Flow

1. A user registers or signs in (native Swift on iOS, React on web).
2. Inside the iOS app, the user opens the Scan tab; the native Swift host hands control to the embedded Unity AR module only at this point.
3. The Unity AR module renders distance, lighting, and flashlight guidance, then captures the image and returns it to Swift.
4. Swift posts the captured image to `POST /api/v1/scans/verify` using a JWT bearer token.
5. The backend preprocesses the image to 224x224 and runs EfficientNet-B0 inference (`run004.weights.h5` by default).
6. The service returns a predicted condition, confidence, model readiness, and Grad-CAM metadata.
7. Persisted scan results are available through the user account (web + mobile history) and admin views.

## Documentation

Start here for project planning and implementation context:

- Application TODO and roadmap: `docs/TODO-list.md` (includes a short **recent implementation progress** log)
- Supervisor progress report: `docs/supervisor-progress-report.md`
- Full documentation index: `docs/README.md`
- Backend setup and local API work: `backend/README.md`
- Docker local stack: `docs/docker-instruction.md`
- API and scan verification testing: `docs/testing-instruction.md`
