# AR-DermX

AR-DermX is a machine learning-driven skin screening application enhanced with augmented reality capture workflows. It is intended as a public-facing triage and education tool that helps users capture skin images, receive preliminary model output, and review non-diagnostic screening results.

The application combines a FastAPI backend, MySQL persistence, an EfficientNet-B0 image classifier, Grad-CAM explainability, a React web portal, and a Unity AR Foundation iOS client.

## What The Application Does

- Guides users through AR-assisted skin image capture.
- Sends captured images to the backend for ML-based screening.
- Classifies images across the supported skin condition categories.
- Returns prediction confidence and explainability metadata for review.
- Stores authenticated user scan history when persistence is enabled.
- Gives sysadmins visibility into aggregate scan and disease statistics.
- Provides web and mobile surfaces for account access, results, and operational review.

AR-DermX is not a clinical diagnosis system. Its outputs should be presented as screening information and should encourage users to seek qualified medical advice when appropriate.

## Diagnostic Scope

The current diagnostic scope is:

- Acne
- Eczema
- Atopic Dermatitis
- Bacterial Infections
- Fungal Infections
- Human Papillomavirus
- Psoriasis
- Melanoma

## Major Components

- `backend`: FastAPI API, JWT authentication, SQLAlchemy/MySQL models, scan verification, EfficientNet-B0 inference, and ML training scripts.
- `frontend-web`: React/Vite web portal for public marketing pages, animated themed landing/auth shells, JWT sign-in and registration (email or username), password reset, user scan history and disease info (`/disease-info`), shared footer with screening disclaimer, LAN-friendly API host resolution and CORS options for mobile testing, and the sysadmin dashboard (including a user directory backed by `/api/v1/admin/users`). Implementation detail: [`frontend-web/README.md`](frontend-web/README.md), design tokens: [`frontend-web/DESIGN.md`](frontend-web/DESIGN.md).
- `mobile-ios/UnityProject`: Unity AR Foundation project for the iOS AR capture experience.
- `docs`: product, setup, testing, Docker, training, and roadmap documentation.
- `assets`: sample scan assets used for local validation.
- `postman`: API request collections for manual and smoke testing.

## Application Flow

1. A user registers or signs in.
2. The mobile AR client guides capture quality and camera distance.
3. The image is uploaded to the backend scan verification endpoint.
4. The backend preprocesses the image to 224x224 and runs EfficientNet-B0 inference.
5. The service returns a predicted condition, confidence, model readiness, and Grad-CAM metadata.
6. Persisted scan results are available through the user account and admin views.

## Documentation

Start here for project planning and implementation context:

- Application TODO and roadmap: `docs/TODO-list.md` (includes a short **recent implementation progress** log)
- Supervisor progress report: `docs/supervisor-progress-report.md`
- Full documentation index: `docs/README.md`
- Backend setup and local API work: `backend/README.md`
- Docker local stack: `docs/docker-instruction.md`
- API and scan verification testing: `docs/testing-instruction.md`
