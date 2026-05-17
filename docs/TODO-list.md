# AR-DermX Application TODO

This TODO list treats AR-DermX as a full application, not only an ML experiment. It is based on the current repository state: FastAPI + MySQL backend, React/Vite web portal, Unity AR Foundation iOS project, EfficientNet-B0 classifier pipeline, Docker Compose, Postman docs, and project rules.

## Recent implementation progress

Rolling changelog for planners and supervisors. Maintain the longer supervisor narrative separately in [`supervisor-progress-report.md`](supervisor-progress-report.md).

### Frontend web (`frontend-web`)

- Tailwind semantic palette plus layered marketing/auth gradients (`home-flow-gradient`, `home-hero-panel`).
- Landing page: centered hero (`max-w-13xl` marketing shell), `min-h-dvh` flex footer placement, translucent section cards on Home (`home-feature-card` where applicable).
- Auth shells: `/login` and `/register` share gradient + translucent sign-in/register panels.
- Product flows: reusable `AppFooter` with screening/legal disclaimer language; authenticated disease encyclopedia at `/disease-info`; API host follows browser hostname when not on localhost (LAN QA).
- Admin dashboard: richer console surface including sysadmin-visible user roster via `/api/v1/admin/users` (iterate further alongside backend).

### Backend (recent)

- Registration stores **chosen username**, **register_date**, and **last_login_date** updates on successful authentication.
- CORS middleware supports LAN-friendly regex allowances for local QA (`CORSMiddleware` plus settings-derived pattern).

## Current Requirements Snapshot

- Public-facing triage and screening app for skin disease detection, with clear non-diagnostic messaging.
- Diagnostic scope is fixed to: Acne, Eczema, Atopic Dermatitis, Bacterial Infections, Fungal Infections, Human Papillomavirus, Psoriasis, and Melanoma.
- Backend must keep strict separation between routers, schemas, models, core, and services.
- Authentication must use stateless JWTs, bcrypt password hashing, and role checks for sysadmin access.
- Database access must use SQLAlchemy ORM with MySQL. Large images and generated heatmaps must be stored as file paths, not binary database blobs.
- Classification must use EfficientNet-B0 with 224x224 preprocessing and `best_weights_b0.weights.h5`.
- Inference must load the model once at application startup and return Grad-CAM output.
- Segmentation should use U-Net where lesion masking is required.
- Unity client must use AR Foundation / ARKit, UnityWebRequest, JSON serialization, and depth or distance logic for camera-to-skin guidance.
- Diagrams and Figma files should be treated as maintained application artifacts, not one-off visuals.

## P0: Stabilize App Contracts

- [ ] Decide the canonical scan response confidence scale. `ScanVerifyResponse` currently serializes `confidence (%)` as 0-100, while account history UI formats `confidence_score` as 0-1.
- [ ] Align `docs/image-verification-instruction.md` with the live scan endpoint. Current code uses EfficientNet `preprocess_input` and returns `confidence (%)`, while the doc example still says normalized `[0,1]` and `confidence`.
- [ ] Align `docs/connectivity-testing.md` with the live auth API. The document says email login was removed, but `POST /auth/login` still supports either `email` or `user_id`.
- [ ] Decide whether `POST /api/v1/scans/verify` is public or authenticated. If authenticated, require JWT and persist the result for `/me/scans`; if public, document that it does not create history.
- [ ] Add one source of truth for API contracts because Swagger and ReDoc are disabled in `backend/main.py`.
- [ ] Replace development defaults before any shared deployment: `SECRET_KEY=change-me`, default sysadmin password `123`, and Compose database passwords are not production-safe.

## P1: Backend Application Work

- [ ] Persist successful scan verification results into `scan_records` and generated visualizations into `visualization_records`.
- [ ] Store uploaded images and heatmap artifacts on disk or object storage, then save only paths in MySQL.
- [ ] Seed `disease_info` with all eight supported disease categories and user-facing clinical advice.
- [ ] Replace `Base.metadata.create_all()` startup schema creation with Alembic migrations for application environments.
- [ ] Move scan service initialization into the FastAPI lifespan so model loading is explicit and testable.
- [ ] Add API endpoints for admin scan records, users, and disease metadata, or remove placeholder sections from the admin dashboard until implemented.
- [ ] Add rate limiting and upload limits for image verification.
- [ ] Add structured audit fields to scan records: `created_at`, model version, preprocessing version, and client source.
- [ ] Add consistent error response schemas for auth, validation, scan upload, and ML failures.

## P1: ML Inference And Explainability

- [ ] Wire real Grad-CAM generation in `GradCamGenerator`; it currently returns an all-zero placeholder.
- [ ] Confirm the final convolutional or feature layer used for Grad-CAM and document it beside the EfficientNet-B0 architecture.
- [ ] Verify that inference architecture exactly matches training architecture, including Optuna hyperparameters and layer names.
- [ ] Add a startup health indicator for model readiness and weights path, without exposing sensitive filesystem details in production.
- [ ] Add automated evaluation output checks for `evaluate_test_split.py`, including class order validation and JSON report generation.
- [ ] Define minimum acceptance metrics by class, especially for clinically sensitive categories such as Melanoma.
- [ ] Add U-Net segmentation planning and implementation if lesion localization is required before Grad-CAM overlays.
- [ ] Version model artifacts: weights, Optuna hyperparameters, training data split, and evaluation report.

## P1: Frontend Web Portal

- [ ] Add a scan upload flow or explicitly make the web portal account-only. Currently the web API client has no `scans/verify` upload method.
- [ ] Update account history to match the backend confidence contract.
- [ ] Complete admin dashboard sections for scan records, users, and disease info; current navigation includes placeholders.
- [ ] Add user-facing clinical disclaimers around screening results and confidence values.
- [ ] Improve auth token storage strategy. Current localStorage use is simple but raises XSS exposure risk.
- [ ] Add frontend tests for protected routes, admin route gating, login/register/reset flows, and API error handling.
- [ ] Confirm the embedded model evaluation PDF filename is stable or replace it with a backend-served model report endpoint.

## P1: Unity iOS / AR Client

- [ ] Build AR-DermX-specific Unity scripts instead of relying on starter sample assets only.
- [ ] Implement a `NetworkManager` singleton using UnityWebRequest for login, scan upload, and result retrieval.
- [ ] Implement an `ARStateManager` singleton for capture flow state, guidance, and result display.
- [ ] Add ARKit depth or raycast-based camera-to-skin distance guidance before capture.
- [ ] Add image capture, local preprocessing checks, and multipart upload to `POST /api/v1/scans/verify`.
- [ ] Add JWT storage and authenticated request handling if scan history is tied to users.
- [ ] Show prediction, confidence, Grad-CAM or overlay results, and non-diagnostic warning in the mobile UI.
- [ ] Avoid expensive `GetComponent` or object lookup calls inside `Update()` loops.
- [ ] Create an iOS device testing checklist for camera permissions, network failures, AR session reset, and poor lighting.

## P1: Diagrams And Figma

- [ ] Create a system architecture diagram showing React web, Unity iOS, FastAPI, MySQL, model artifacts, file storage, and external deployment boundaries.
- [ ] Create an API request-flow diagram for registration, login, scan upload, inference, Grad-CAM generation, scan persistence, and history retrieval.
- [ ] Create a database ERD for users, password reset tokens, disease info, scan records, and visualization records.
- [ ] Create an ML pipeline diagram showing raw dataset, filtering, train/validation/test split, EfficientNet-B0 training, Optuna tuning, evaluation, weights export, and inference loading.
- [ ] Create a Unity AR capture flow diagram showing permissions, AR session startup, distance guidance, capture, upload, loading state, and result overlay.
- [ ] Create or update Figma screens for public landing, registration, login, password reset, user account/history, scan upload/result, admin dashboard, and mobile AR result state.
- [ ] Create Figma components for shared buttons, cards, form fields, alerts, navigation, metric cards, chart containers, and result/confidence displays.
- [ ] Define Figma design tokens for colors, typography, spacing, radius, and clinical warning states, then map them to `frontend-web` Tailwind tokens and Unity UI styling.
- [ ] Add Figma handoff notes for responsive web breakpoints, iOS safe areas, accessibility states, empty states, error states, and loading states.
- [ ] Keep diagrams in version-controlled docs format where practical, and link to Figma source files from the relevant docs.

## P2: Security, Privacy, And Compliance

- [ ] Enforce HTTPS/TLS 1.3 at deployment and document local vs production transport expectations.
- [ ] Move all secrets into environment variables or a secret manager. Do not ship default credentials.
- [ ] Add password reset email delivery for production; only expose debug reset tokens in local development.
- [ ] Add image retention policy and user data deletion workflow.
- [ ] Add input validation for file size, file type, image dimensions, and malformed uploads.
- [ ] Add CORS configuration for production domains only.
- [ ] Review logs so uploaded image paths, user identifiers, and medical-adjacent content are not overexposed.
- [ ] Add privacy copy explaining that AR-DermX is a screening aid, not a diagnosis.

## P2: Testing And CI

- [ ] Add Python unit tests for auth schemas, JWT helpers, password reset tokens, scan preprocessing, and DB services.
- [ ] Add FastAPI integration tests for health, auth, admin stats, scan upload, and `/me/scans`.
- [ ] Add test database setup using MySQL or a clearly documented compatible test strategy.
- [ ] Add frontend lint/build/test CI for `frontend-web`.
- [ ] Add backend lint/test CI for `backend`.
- [ ] Add Docker Compose smoke CI for health and auth scripts.
- [ ] Add model-free tests that assert graceful `model_ready=false` behavior when weights are missing.
- [ ] Add model-present tests in the WSL/GPU training workflow or a separate manual validation checklist.

## P2: Deployment And Operations

- [ ] Split Docker configuration into local development and production targets. Current Compose bind-mounts backend and runs Uvicorn reload.
- [ ] Add production process guidance, such as Gunicorn/Uvicorn workers, health checks, and restart policy.
- [ ] Add persistent storage configuration for uploaded images and generated Grad-CAM files.
- [ ] Add database migration commands to deployment docs.
- [ ] Add backup and restore instructions for MySQL and artifact storage.
- [ ] Add application logging strategy with request IDs and severity levels.
- [ ] Add monitoring checks for API availability, DB availability, model readiness, and upload failures.

## P3: Documentation Cleanup

- [ ] Update `docs/README.md` to include this TODO file, Docker instructions, connectivity testing, and image verification.
- [ ] Consolidate overlapping setup instructions between `README.md`, `docs/README.md`, `docs/install-instruction.md`, and `docs/docker-instruction.md`.
- [ ] Add an architecture overview showing web, mobile, backend, MySQL, model artifacts, and storage.
- [ ] Add an API contract document since public OpenAPI UIs are disabled.
- [ ] Add a database schema document for users, diseases, scans, password reset tokens, and visualizations.
- [ ] Add a product workflow document for registration, scan capture, inference, history, admin review, and model retraining.
- [ ] Add a design handoff document linking Figma files, diagrams, product flows, and implementation ownership.
- [ ] Add a release checklist covering secrets, migrations, tests, model artifacts, and mobile device validation.

## Suggested Execution Order

1. Fix API and documentation contract drift for auth, confidence, preprocessing, and scan persistence behavior.
2. Implement real scan persistence and Grad-CAM output so user history and admin stats have meaningful data.
3. Produce architecture, API, database, ML, and AR flow diagrams before expanding implementation scope.
4. Create or update Figma screens and components so web and mobile UI work from the same design source.
5. Add tests and CI around the stabilized backend contracts.
6. Complete the web upload or account-history experience.
7. Build the Unity AR client integration against the stabilized API.
8. Harden security, privacy, deployment, and operational processes before any external users test the app.
