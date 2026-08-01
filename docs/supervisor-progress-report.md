# AR-DermX Supervisor Progress Report

Weekly logbook for supervisors and stakeholders. Reporting period: **22 Apr – 2 Aug 2026** (Weeks 1–18). Week 1 includes all foundation work completed before 4 May 2026.

Related documents: `[TODO-list.md](TODO-list.md)` · `[README.md](README.md)`

---

## Week 1 — 4 May to 10 May 2026

*Includes all work completed before 4 May 2026 (22 Apr – 3 May).*

### Objectives for the week

1. Establish the full AR-DermX application skeleton: FastAPI backend, MySQL database, React web portal, Unity AR project, and ML training pipeline.
2. Set up development and testing infrastructure (Docker, Postman, documentation, WSL2 GPU environment).
3. Deliver the first end-to-end scan verification path: upload an image via API and receive an EfficientNet-B0 prediction.
4. Define the web design system and build the core authentication product flow (register, login, password reset, user account).

### Activities completed

**Foundation (22 Apr – 3 May 2026)**

- Initialized the monorepo with backend, `frontend-web`, `mobile-ios`, `docs`, `assets`, and Postman collections.
- Built the FastAPI backend with strict layer separation: routers, Pydantic schemas, SQLAlchemy ORM models (users, diseases, scans, visualizations), JWT security, Alembic scaffolding, and Docker Compose.
- Added ML training scaffold under `backend/training_scripts/` (`config.py`, `dataset_manager.py`, `training_runner.py`) and sample scan assets.
- Wrote testing documentation (`docs/testing-instruction.md`, `docs/connectivity-testing.md`) and a Postman API collection; added `connectivity_check.py` for scripted health checks.
- Connected the React/Vite web portal to the backend; implemented auth endpoints and smoke tests (`auth_smoke_test.py`, `bootstrap_smoke_test.py`).
- Configured the Unity AR Foundation project for iOS 15+ and created `docs/figma_instructions/figma-instructions.md`.
- Set up Windows WSL2 with GPU support for machine-learning training; updated `.gitignore` for Unity caches and model weights.

**Week 1 deliverables (4–10 May 2026)**

- Integrated Optuna hyperparameter tuning into the training pipeline.
- Trained a new EfficientNet-B0 model iteration; produced `Evaluation_Report_b0(2).pdf`.
- Implemented `POST /api/v1/scans/verify` with `ScanVerificationService` (224×224 preprocessing, EfficientNet inference, structured error logging).
- Wrote `docs/image-verification-instruction.md` for Postman-based image testing.
- Authored `frontend-web/DESIGN.md` (60-30-10 colour system, typography, clinical tone).
- Built auth pages: Home, Login, Register, Forgot Password, Reset Password, User Account; added admin route protection and `/me` endpoints.
- Embedded the EfficientNet-B0 evaluation report PDF in the admin dashboard; updated Tailwind and dashboard UI.
- Stopped tracking runtime error logs; expanded `.gitignore` for Unity and ML artefacts.

### Challenges encountered

1. **Split development environments** — ML training requires GPU access unavailable on macOS; application development (backend, web, mobile) runs on macOS.
2. **No inference path at project start** — Backend, database, and training scripts existed, but no API endpoint connected uploaded images to the model.
3. **Unity repository bloat** — Unity generates large cache folders (`Library/`, `Temp/`) that must not be committed.
4. **Runtime errors during first scan tests** — Early image verification attempts produced error logs that were accidentally tracked in git.
5. **Design consistency** — Web UI had no documented colour, typography, or component standards before product pages were built.

### Solution / Actions taken

1. **Dual-environment workflow** — macOS for backend/frontend/mobile development; Windows WSL2 with CUDA for GPU training. Documented in `docs/install-instruction.md` and `docs/training-runs/training-instructions.md`.
2. **Scan verification service** — Built `ScanVerificationService`, scan router, Pydantic schemas, and Postman testing guide to close the upload-to-prediction gap.
3. **Gitignore for Unity** — Added explicit ignore rules for Unity generated folders under `mobile-ios/UnityProject/`.
4. **Error logging cleanup** — Introduced `error_logger.py` for structured logs; removed tracked error log files and updated `.gitignore`.
5. **Design system document** — Created `frontend-web/DESIGN.md` and applied Tailwind tokens, Google Fonts, and component guidelines across auth pages.

### Progress reflection

Week 1 established a working full-stack foundation. A developer can now register, log in, upload a skin image through Postman, and receive a model prediction. The training pipeline produces weights and evaluation reports. The web portal has a documented design identity and complete auth flow. The main gap at week end is that scan results are not yet persisted to the database, and Grad-CAM explainability is not implemented.

### Plans for next week

1. Refactor inference into a production-shaped `SkinInferenceService` with shared class label constants between training and inference.
2. Add a held-out test-set evaluation script (`evaluate_test_split.py`) with per-class metrics.
3. Expand user accounts (username, register/login timestamps) and build the sysadmin user directory.
4. Add user-facing product features: disease encyclopedia, shared navigation, screening disclaimers, and admin dashboard expansion.
5. Document the Docker Compose workflow for local development.

---

## Week 2 — 11 May to 17 May 2026

### Objectives for the week

1. Move scan inference from a prototype endpoint to a production-shaped service loaded once at startup.
2. Add independent test-set evaluation and standardise the scan verify API response contract.
3. Expand backend user account metadata and admin visibility (user roster, login timestamps).
4. Improve the web portal with disease education content, shared navigation, and a richer admin dashboard.
5. Improve documentation and project process (README clarity, TODO backlog, commit conventions).

### Activities completed

**Backend — inference and evaluation**

- Refactored scan verification into `SkinInferenceService` loading `best_weights_b0.weights.h5` at startup with shared labels from `backend/app/ml/classifier_constants.py`.
- Added `model_ready` flag so clients degrade gracefully when weights are absent.
- Created `evaluate_test_split.py` for held-out test accuracy, per-class precision/recall, and confidence statistics.
- Standardised scan verify response: confidence returned as percentage (0–100) under JSON key `confidence (%)`.
- Fixed Pyright/TensorFlow import compatibility in evaluation scripts.
- Wrote `docs/docker-instruction.md` for the full Compose workflow.

**Backend — user accounts and admin**

- Extended registration to store chosen username, `register_date`, and `last_login_date`.
- Added LAN-friendly CORS configuration for cross-device mobile QA.
- Built `GET /api/v1/admin/users` sysadmin user directory with login metadata.
- Normalised naive MySQL `DATETIME` values to explicit UTC in admin JSON responses.

**Frontend web portal**

- Added `DiseaseEncyclopedia` component and authenticated `/disease-info` route.
- Introduced `AppFooter` (screening/legal disclaimer) and `UserHeader` navigation.
- Expanded admin dashboard: user roster table, scan records section, richer console layout.
- Restyled Login and Register pages.

**Documentation and process**

- Updated root and backend README files with clearer application overview.
- Renamed roadmap to `docs/TODO-list.md`.
- Created `docs/git-commit-messages.md` for commit message conventions.

### Challenges encountered

1. **Training/inference label mismatch risk** — Multi-class skin classifiers fail silently if Keras class order differs between training and inference.
2. **IDE type-checking with TensorFlow** — Pyright reported missing imports for Keras and `ImageDataGenerator`, blocking clean static analysis.
3. **Confidence scale inconsistency** — Scan verify returns 0–100 percentage, but account history UI expects 0–1; no single contract was defined yet.
4. **MySQL datetime ambiguity** — `DATETIME` columns returned naive values from the driver, causing incorrect display on the admin dashboard.
5. **Mobile QA blocked by CORS** — Testing from a phone on the same Wi-Fi network was rejected by default localhost-only CORS settings.

### Solution / Actions taken

1. **Shared classifier constants** — Created `backend/app/ml/classifier_constants.py` as the single source of truth for class directory names and user-facing labels; both training and inference import from it.
2. **Pyright suppressions and import alignment** — Added targeted `# type: ignore` comments and aligned Keras imports with `dataset_manager.py`; ignored eval JSON output in `.gitignore`.
3. **Documented contract drift** — Logged the confidence scale mismatch as a P0 item in `docs/TODO-list.md` for resolution in a future week.
4. **UTC normalisation** — Admin endpoint converts naive MySQL datetimes to explicit UTC ISO strings before JSON serialisation.
5. **LAN CORS regex** — Extended `CORSMiddleware` in `backend/main.py` to accept typical private-network IP ranges for local device testing.

### Progress reflection

Week 2 shifted the project from "prototype works locally" toward "production-shaped contracts." Inference is startup-loaded, evaluation is scriptable, and sysadmins can inspect registered users from the web portal. User-facing education content (disease encyclopedia, disclaimers) supports the screening mission. The confidence scale mismatch and missing scan persistence remain the highest-priority backend gaps.

### Plans for next week

1. Align the training data pipeline with DermNet's raw folder structure using a 10-class merge map and many-to-one filtering.
2. Cap merged classes at a fixed image count with stratified, deterministic sampling before train/val/test split.
3. Apply the full branded theme (gradients, glass panels) to the web portal and localise admin timestamps to Asia/Hong_Kong.
4. Scaffold the native SwiftUI iOS app with hybrid Unity architecture and begin local backend connectivity testing on physical devices.
5. Fix backend startup blocking when model weights are missing.

---

## Week 3 — 18 May to 24 May 2026

### Objectives for the week

1. Refine the ML data pipeline to handle DermNet's many raw folders and map them into the project's 10-class screening layout.
2. Apply the full brand identity to the web portal and improve admin timestamp display.
3. Scaffold the native iOS app (SwiftUI host) with a documented hybrid Unity architecture.
4. Harden backend and training stability (non-blocking startup, corrupt image handling, config tuning).
5. Prepare Unity for AR capture (`SkinScanScene`, app icons).

### Activities completed

**Machine learning and data pipeline**

- Replaced single-folder mapping with `CLASS_RAW_FOLDERS` many-to-one merge map in `config.py` and `DatasetManager`.
- Synced classifier labels, evaluation order checks, and weak-class weights across training and inference via `classifier_constants.py`.
- Capped merged classes at 6,500 images with stratified, deterministic sampling (`SAMPLING_SEED = 1337`) before 70/20/10 split.
- Produced `Evaluation_Report_b0(3).pdf`; iterated on `config.py` (learning rates, sampling parameters).
- Added PIL-based corrupt image detection and pruning before training.

**Frontend web — branding**

- Applied branded theme: animated marketing/auth gradients, translucent glass panels, feature cards.
- Updated `DESIGN.md`, Tailwind tokens, and `index.css` with the full 60-30-10 colour system.
- Formatted admin register/login timestamps in Asia/Hong_Kong (GMT+8) on the dashboard.
- Added `sample_scan_06(AD).png` for Atopic Dermatitis verification testing.

**Mobile iOS — native Swift host**

- Adopted hybrid architecture: Swift/SwiftUI owns lifecycle, auth, networking, and UI; Unity embedded only for scan capture.
- Scaffolded `mobile-ios/NativeApp/`: `AppEnvironment`, `APIClient`, `KeychainStore`, `AuthService`, `AuthSession`, and full SwiftUI screen set.
- Defined `UnityBridge` protocol with `NoOpUnityBridge` placeholder for pre-Unity development.
- Added XcodeGen `project.yml` workflow; documented in `mobile-ios/NativeApp/README.md`.
- Hardened local connectivity: normalised API base URLs, improved error parsing, displayed resolved API URL on login screen.
- Fixed iOS 15 SwiftUI compatibility; added app icons for Unity and native Xcode targets.
- Set `SkinScanScene` as the default Unity build target.

**Backend — stability fixes**

- Implemented non-blocking model preload so the API starts without weights.
- Added hot-reload when weights become available on disk.
- Fixed Starlette import for `Request` and `JSONResponse`.

### Challenges encountered

1. **DermNet folder granularity** — Raw dataset has dozens of fine-grained folders (e.g. separate Cellulitis, Impetigo, Ringworm folders) that must map into broader screening categories.
2. **Severe class imbalance** — Some merged classes contain tens of thousands of images; others have far fewer, causing long epochs and biased training.
3. **Xcode project merge conflicts** — Committing `.xcodeproj`/`pbxproj` files leads to frequent git conflicts and is impractical for a solo or small team.
4. **iOS cannot reach `localhost`** — Physical iPhone testing requires the Mac's LAN IP; default API URL configuration pointed to `localhost`.
5. **API blocked on missing weights** — Backend refused to start or hung when `best_weights_b0.weights.h5` was absent (fresh clone, CI, new developer setup).
6. **Corrupt images in DermNet** — Undecodable PNG/JPG files caused TensorFlow data pipeline crashes during training.

### Solution / Actions taken

1. **Many-to-one merge map** — Defined `CLASS_RAW_FOLDERS` mapping raw DermNet folders to 10 prefixed merged classes (`01_Healthy` … `10_Pigmentation_Disorders`); numeric prefixes ensure stable Keras sort order matching inference constants.
2. **Stratified sampling cap** — Sample up to 6,500 images per class, distributing quota proportionally across raw source folders with a fixed seed for reproducibility.
3. **XcodeGen workflow** — Replaced committed `pbxproj` with `project.yml`; developers run `xcodegen generate` locally; generated project files are gitignored.
4. **API URL normalisation** — `APIConfig` always includes `/api/v1`; endpoints built with `appendingPathComponent`; login screen shows resolved URL for debugging on simulator vs physical device.
5. **Non-blocking preload + hot-reload** — Model loads asynchronously at startup; API serves immediately with `model_ready: false`; weights picked up automatically when added to `models/` without restart.
6. **PIL validation pass** — `_is_valid_image()` in `DatasetManager` skips corrupt files before they enter the TensorFlow pipeline.

### Progress reflection

Week 3 addressed the two largest ML risks (folder mapping and class imbalance) and opened the mobile development track with a well-documented hybrid architecture. The web portal now has a cohesive clinical brand identity. The Swift app can be tested end-to-end against the real backend without Unity embedded yet. Grad-CAM explainability, scan persistence to MySQL, and Unity AR capture scripts remain the critical path items for the next phase.

### Plans for next week

1. Implement real Grad-CAM heatmap generation in the inference pipeline (currently a zero placeholder).
2. Persist successful scan verifications to `scan_records` and store image/heatmap file paths on disk.
3. Resolve the confidence scale contract drift between scan verify (0–100) and account history (0–1).
4. Build Unity AR capture scripts: distance guidance, torch toggle, lighting score, and image handoff to Swift via `UnityBridge`.
5. Export Unity iOS build, embed via CocoaPods, and replace `NoOpUnityBridge` with the real Unity framework integration.
6. Continue model training iterations with the refined 10-class pipeline and evaluate per-class performance on clinically sensitive categories (e.g. Malignant).

---

## Week 4 — 25 May to 31 May 2026

### Objectives for the week

1. Execute and document multiple EfficientNet-B0 training runs on HPC (Lumiere L4 GPU) to improve validation and test accuracy beyond the Week 3 baseline.
2. Fix inference architecture mismatches so deployed scan verification loads the same model graph as training.
3. Establish a reproducible, logged training experiment workflow (run logs, seeds, hyperparameter files, evaluation reports).
4. Advance iOS Unity integration from scaffold to real embedded capture bridge.
5. Prepare Run 004: pivot to 10 triage-aligned raw DermNet folders (one folder = one class) with all valid images and seeded Optuna search.

### Activities completed

**Machine learning — training runs 002 and 003 (HPC)**

- Completed **Run 002** with hand-tuned hyperparameters (`hparams/run_002_hparams.json`): focal loss on, MixUp α=0.3, rotation ±60°, weak-class multiplier 1.25×. Achieved **81.52% val accuracy** and **77.12% test accuracy** — best model to date; weights promoted to `best_weights_b0.weights.h5`.
- Completed **Run 003** (polish attempt): lower MixUp, fewer epochs, adjusted focal gamma. **Regressed** to 78.15% val / 74.03% test — discarded; Run 002 retained as production weights.
- Updated `mixup_generator.py` for Keras directory-flow training batches.
- Edited `training_hyperparameters` and removed worker count from config to simplify HPC execution.

**Machine learning — reproducibility and experiment logging**

- Created `**docs/training-runs/**` folder with run log template, index (`README.md`), and per-run markdown files (Runs 001–004).
- Added `**seed_manager.py**` (`TrainingSeedManager`) to set Python, NumPy, and TensorFlow seeds consistently (`TRAINING_SEED = 1337`).
- Added reproducible test-set evaluation reports via `visualize.py` and `evaluate_test_split.py` updates.
- Introduced `**active_training_hparams.json**` written after each successful training run; inference reads this file so the deployed model graph matches training architecture (dropout, dense units, L2).
- Authored `**docs/training-runs/meeting.md**` — ML expert meeting brief with run history, hyperparameter tables, and open questions.
- Planned **Run 004**: 120-trial seeded Optuna on 10 triage-aligned raw folders, all valid images (no 6,500 cap), documented in `run-004-seeded-optuna-all-images.md`.

**Machine learning — data pipeline (Run 004 prep)**

- Refactored `config.py` to `**RAW_CLASS_FOLDERS**` tuple (10 WHO/triage-aligned DermNet folders, one folder = one class).
- Updated `dataset_manager.py`: removed `os.link` usage (cross-filesystem failures on Mac/HPC), switched to `shutil.copy2`, added `--skip-prune-invalid-images` flag to `start_process.py`.
- Iterated `tune_optuna.py` for Run 004 Optuna study configuration (120 trials, batch sizes 32/64, TPE sampler seed).

**Backend — inference fix**

- Fixed image verification model loading in `SkinInferenceService` and `ScanVerificationService` to read `active_training_hparams.json` for architecture parity with Run 002 weights.
- Added Postman `**scan-verify.request.yaml**` and corrected auth login request fixtures.

**Mobile iOS — Unity integration**

- Replaced `NoOpUnityBridge`-only workflow with real Unity bridge components:
  - `UnityFrameworkBridge`, `UnityRuntimeController`, `UnityCaptureCallback`
  - `UnityCaptureNotificationBridge` for native-plugin capture/cancel/lighting-failure events
  - `UnityScanCapture`, `UnityCaptureGuidance` for distance and lighting payload
- Aligned iOS Unity integration with the hybrid architecture documented in Week 3.

**Housekeeping**

- Removed accidental `pypdf` temp install from repo; added to `.gitignore`.
- Added evaluation report `Evaluation_Report_b0(7).pdf` (Run 003).

### Challenges encountered

1. **Optuna did not beat hand-tuning** — Run 001 (120-trial Optuna) scored 76.12% val, worse than the 76.82% baseline; automated search alone was insufficient.
2. **Architecture mismatch at inference** — Scan verify failed or returned wrong results when inference built a different EfficientNet head layout than the weights file (Optuna vs hand-tuned hparams).
3. **Run 003 regression** — Attempting to improve test accuracy by lowering MixUp and shortening fine-tune epochs reduced both val and test metrics; no free improvement from minor hparam tweaks alone.
4. **Cross-platform dataset prep** — `os.link` hardlinks failed when raw data and processed output lived on different filesystems (Mac local vs HPC upload).
5. **Class layout pivot** — Week 3's many-to-one merged 10-class layout did not map cleanly to triage-aligned single-folder classes; Run 004 required a config and `classifier_constants.py` realignment.
6. **Unity-to-Swift handoff complexity** — Captured frames must cross the Unity native plugin boundary with cancel, failure, and lighting events handled asynchronously in Swift.

### Solution / Actions taken

1. **Hand-tuned Run 002 recipe** — Enabled focal loss, stronger MixUp (0.3), milder augmentation (60° rotation, no vertical flip), and targeted weak-class weighting; documented in `run-002-focal-mixup-mild-aug.md`.
2. `**active_training_hparams.json**` — Training runner now persists the hparams used for each successful run; `SkinInferenceService` reads this file first (fallback: `optuna_best_hparams.json`) to rebuild the identical Keras graph before loading weights.
3. **Discarded Run 003 weights** — Kept Run 002 as production; logged regression analysis in `run-003-polish.md` to avoid repeating the same changes.
4. `**shutil.copy2` in DatasetManager** — Replaced hardlinks with file copies for reliable Mac → HPC dataset upload workflow.
5. **Run 004 class layout** — Defined 10 triage-aligned raw folders in `RAW_CLASS_FOLDERS`; auto-generates prefixed directory names; syncs with `classifier_constants.py` for inference.
6. **Unity bridge protocol** — Implemented notification-based capture callback (`UnityCaptureNotificationBridge`) so Swift resumes scan flow on capture, cancel, or lighting failure without blocking the main thread.

### Progress reflection

Week 4 was dominated by disciplined ML experimentation. The project now has a best production model (Run 002: 81.52% val / 77.12% test), a documented experiment log, and inference that matches training architecture. Run 003 confirmed that not every tuning hypothesis improves metrics — the regression is captured and the production artifact is unchanged. Run 004 preparation represents a strategic pivot to triage-aligned single-folder classes with full dataset usage. iOS moved from scaffold to real Unity bridge wiring, though end-to-end device capture still needs validation. Grad-CAM and scan persistence remain open from Week 3 plans.

### Plans for next week

1. Execute **Run 004** on Lumiere: 120-trial seeded Optuna, 10 triage classes, all valid images, evaluate against Run 002 baseline.
2. Implement real **Grad-CAM** heatmap generation (currently a zero placeholder in `GradCamGenerator`).
3. **Persist scan verifications** to `scan_records` and store image/heatmap paths on disk.
4. Resolve **confidence scale** contract drift (scan verify 0–100 vs account history 0–1).
5. Complete **Unity AR capture scripts** (distance guidance, torch, lighting score) and validate Swift handoff on a physical iPhone.
6. Align deployed `**classifier_constants.py**` with Run 004 class layout if Run 004 becomes the new production model.

---

## Week 5 — 1 Jun to 7 Jun 2026

### Objectives for the week

1. Execute **Run 004** on HPC: 10 triage-aligned raw-folder classes, uncapped data, fixed Run 002-style hyperparameters, seed 1337.
2. Promote Run 004 weights and align inference (`classifier_constants.py`, `training_run_manifest.json`) with the new class layout.
3. Harden the training pipeline with run-scoped artifacts, resume support, and manifest-based weight loading.
4. Build Unity AR capture scripts and complete the Unity ↔ Xcode ↔ backend integration path.
5. Apply a shared fluid marketing backdrop (WebGL on web, Metal on iOS) across auth and landing surfaces.
6. Plan **Run 005** to improve class 07 (Psoriasis/Lichen) recall without regressing melanoma performance.

### Activities completed

**Machine learning — Run 004 completed (HPC)**

- Trained **Run 004** on Lumiere (`gpu-24c-l4-4g`) with `run_004_triage10_hparams.json`: 10 triage raw-folder classes, all valid images (53,251 train / 15,211 val / 7,618 test), no per-class cap, seed 1337, no Optuna.
- Achieved **96.77% validation accuracy** and **~96.94% test accuracy** (~96.70% macro F1). Weights saved as `run004.weights.h5`; evaluation report `Evaluation_Report_b0(8).pdf`.
- Weakest class: **07 Psoriasis/Lichen** at 82.95% test recall; melanoma (10) at 99.35% recall.
- Added **resume training** support in `training_runner.py` for OOM recovery between Phase 2 and Phase 3.
- Created `**run_artifacts.py**`, `**run_manifest.py**`, and `**training_job.py**` for run-scoped weights, history, and manifest metadata (`training_run_manifest.json`).
- Updated inference to load weights from manifest when present; aligned `classifier_constants.py` with Run 004 directory names and labels.
- Added `**report_labels.py**` for consistent evaluation report class labels.
- Planned **Run 005** (focused 20-trial Optuna to lift class 07 recall) in `run-005-optuna-class07-focus.md`.

**Frontend web — fluid marketing backdrop**

- Added **WebGL fluid background** with film grain overlay on Home, Login, Register, Forgot Password, and Reset Password pages.
- New components: `FluidBackground.jsx`, `FilmGrainOverlay.jsx`, `MarketingShell.jsx`, `FluidBackgroundRenderer.js`.
- Updated `frontend-web/README.md` with design implementation notes.

**Mobile iOS — fluid backdrop and Unity AR capture**

- Mirrored web marketing aesthetic on iOS: **Metal fluid background**, film grain texture, liquid glass panels (`FluidBackgroundView.swift`, `FilmGrainOverlay.swift`, `MarketingBackground.swift`, `LiquidGlass.swift`).
- Added `mobile-ios/NativeApp/DESIGN.md` for native design tokens.
- Built AR-DermX Unity scripts under `Assets/AR-DermX/`:
  - `SkinCaptureController`, `ScanSceneBootstrap`, `NativeCaptureBridge`, `SwiftBridgeHost`
  - `CameraTorchController`, `ArCaptureEnvironmentPreparer`, `CaptureGuidancePayload`
  - `ScanCaptureUiStyler`, `ScanUiSpriteFactory`
  - Native plugin `ARDermXNativeBridge.mm`
- Configured **Unity ↔ Xcode ↔ backend** connection: `project.unity.yml`, build scripts (`build-unity-framework.sh`, `prepare-unity-integration.sh`, `repair-unity-arkit-linking.sh`), bridging header, `UnitySwiftBridge.mm`.
- Fixed Unity errors, Xcode build errors, and **AR Mobile black screen** issue on device.
- Added `GalleryImagePickerCoordinator` for fallback image selection; updated `ScanCoordinator` and `ScanLauncherView`.

**Housekeeping**

- Updated `docs/training-runs/training-instructions.md`, `docs/training-runs/README.md`, and Run 004 documentation with final metrics and deployment notes.
- Iterated Optuna batch size and training hyperparameter files for Run 004/005 prep.

### Challenges encountered

1. **HPC OOM during Run 004** — Uncapped 10-class dataset (~76k images) exceeded memory on smaller nodes; Phase 2/3 training required a 192 GB RAM node and resume support.
2. **Non-comparable metrics across runs** — Run 002 (merged 10-class, 6,500 cap) and Run 004 (raw-folder triage layout, uncapped) use different class definitions; val/test numbers cannot be compared directly.
3. **Class 07 weak recall** — Psoriasis/Lichen merged folder remains the main error source at 82.95% test recall despite 96%+ overall accuracy.
4. **Unity/Xcode integration complexity** — Multiple build failures across UnityFramework embedding, ARKit linking, bridging headers, and duplicate xcodeproj iterations before a stable build.
5. **AR black screen on device** — Unity AR session rendered a black camera feed until scene bootstrap, environment prep, and Info.plist camera permissions were corrected.
6. **Xcode project proliferation** — Repeated Xcode project copies (`ARDermX 2.xcodeproj` … `12.xcodeproj`) during integration debugging created repo noise.

### Solution / Actions taken

1. **Resume training + larger node** — Added warm-start resume in `training_runner.py`; documented OOM recovery steps in Run 004 log; used `gpu-24c-l4-4g` with batch size 32 and MixUp disabled.
2. **Run-scoped manifest** — `training_run_manifest.json` records `run_id`, seed, weights path, and hparams so inference loads the correct artifact without manual config edits.
3. **Run 005 plan** — Focused 20-trial Optuna targeting class 07 weak-class multiplier, focal gamma, and augmentation — not a full 120-trial sweep.
4. **Integration scripts** — Shell scripts automate UnityFramework build, ARKit linking repair, and data membership fixes; `project.unity.yml` separates Unity-enabled Xcode target from native-only target.
5. **Scene bootstrap + environment prep** — `ScanSceneBootstrap` and `ArCaptureEnvironmentPreparer` initialise AR session and camera before capture UI renders; fixed black screen on physical device.
6. **AR-DermX asset layout** — Documented owned vs template assets in `Assets/AR-DermX/README.md`; SkinScanScene remains sole iOS build scene.

### Progress reflection

Week 5 delivered the strongest model to date (Run 004: ~97% test accuracy) on the correct triage-aligned class layout, and moved mobile from bridge scaffolding to working Unity AR capture with device fixes. The web and iOS apps now share a fluid marketing visual language. Training infrastructure is mature enough for reproducible, resumable HPC runs with manifest-based deployment. Class 07 recall and Grad-CAM/scan persistence remain the main open items. Run 004 is ready for production deployment; Run 005 is optional refinement.

### Plans for next week

1. Deploy `**run004.weights.h5**` as the production inference artifact and verify scan verify responses against the new 10-class labels.
2. Execute **Run 005** (optional): focused Optuna to improve class 07 recall while holding melanoma recall ≥ 98%.
3. Implement real **Grad-CAM** heatmap generation in the inference pipeline.
4. **Persist scan verifications** to `scan_records` with on-disk image and heatmap paths.
5. End-to-end **device validation**: Swift login → Unity AR capture → backend verify → result display on physical iPhone.
6. Resolve **confidence scale** contract drift between scan verify and account history UI.

---

## Week 6 — 8 Jun to 25 Jun 2026

### Objectives for the week

1. Reduce anatomically implausible scan results (notably **Fungal Ringworm** over-prediction on inappropriate body sites) without retraining Run 004.
2. Implement **Grad-CAM explainability** end-to-end (backend generation, API payload, iOS result display).
3. Ship **body-part-aware triage** on iOS with post-capture zone selection and backend Bayesian prior filtering.
4. Align disease education content with the **10 Run 004 classifier labels** and WHO/NIH references.
5. Harden the **Unity ↔ Xcode ↔ Swift** integration path and fix **AR distance guidance** on physical devices.
6. Add **scan history detail** navigation so authenticated users can review past screening results from the History tab.

### Activities completed

**Anatomical prior filtering (flagship triage feature — Approach 1)**

- Added `backend/app/ml/anatomical_priors.py`: six user-selectable zones (`face`, `scalp`, `trunk`, `arms_hands`, `legs_feet`, `groin`) plus `unspecified`.
- Applied soft Bayesian multipliers to raw softmax: `posterior ∝ likelihood × prior`, renormalised. **Melanoma (class 10) never suppressed.**
- Extended `POST /api/v1/scans/verify` with optional `body_part` form field; response includes `raw_predicted_label`, `anatomical_prior_applied`, `top_predictions` (top-3), `low_confidence` (threshold 45%).
- Persisted `body_part` on `scan_records`; startup column migration in `init_db.py`.
- Authored `[anatomical-prior-filtering.md](anatomical-prior-filtering.md)` as the canonical technical reference.

**Grad-CAM explainability**

- Replaced zero-placeholder `GradCamGenerator` with real saliency maps targeting EfficientNet-B0 spatial output (`top_activation`, 7×7×1280).
- Fixed gradient wiring: shared backbone forward pass + **pre-softmax logits** (softmax gradients vanish; nested Keras layer outputs fail to connect).
- API returns `gradcam_image_base64` (JPEG overlay) and non-zero `heatmap_summary`; Grad-CAM class index follows **adjusted** top prediction.

**Mobile iOS scan flow**

- `BodyPartSelectionView`: post-capture anatomical zone picker (“Where on the body is this?”).
- `ScanCoordinator` state machine: capture → body-part selection → upload with `body_part` multipart field.
- `ScanResultView`: original scan, Grad-CAM explainability image, top-3 “Other possibilities”, low-confidence professional-review banner.
- Fixed Swift JSON decoding: `gradcamImageBase64` must use implicit `CodingKeys` with `convertFromSnakeCase`.

**Web and content**

- Disease encyclopedia aligned to 10 Run 004 labels with WHO/NIH source links (`frontend-web/src/data/diseaseEncyclopedia.js`).
- iOS disease info merged into `DiseaseInfoView.swift` (Xcode target membership fix).
- Safari WebGL fluid background crash fix (`FluidBackgroundRenderer` — removed `loseContext()` on StrictMode remount).

**Unity ↔ Xcode integration and AR distance guidance (9–11 Jun 2026)**

- Hardened `**build-unity-framework.sh**`: stale-export warning when Unity C# scripts are newer than the last iOS export; codesign recovery via clean staging copy; IL2CPP archive verification before linking.
- Fixed Unity ↔ Swift connection reliability in `**prepare-unity-integration.sh**` (integration path and export repair ordering).
- Introduced `**SkinDistanceEstimator**`: environment depth via `AROcclusionManager` when available, with throttled AR raycast fallback at the targeting-frame centre; plausible range clamped to **3–80 cm**.
- Added `**ArScreenCoordinateMapper**` for UI-to-raycast coordinate conversion; refactored `**SkinCaptureController**` distance loop and `**ScanTargetingFrame**` sampling point.
- Fixed bogus distance readings (e.g. **40297 cm**) caused by stale Unity exports and incorrect screen-to-raycast mapping; documented re-export requirement in `[mobile-ios-unity-integration.md](mobile-ios-unity-integration.md)`.

**Mobile iOS scan history (11 Jun 2026)**

- Extended `**ScanHistoryView**`: list rows navigate to `**UserScanDetailView**` with disease name, confidence percentage, scan ID, disease code, and screening disclaimer.
- Detail view notes that original images and Grad-CAM overlays remain available only immediately post-capture until the backend exposes saved scan media paths.

**Live AR Scan — continuous raw-model inference (15–25 Jun 2026)**

- **Supervisor-driven feature** — Demonstrate Run 004 classifier strength **without** body-part priors: continuous inference every **2 s** from the AR camera feed, separate from static photo capture + anatomical adjustment.
- **Unity mode menu** — `ARModeSelector` at scene entry: **AR Live Scan** vs **AR Capturing** (existing static flow). Runtime UI built by `LiveScanSceneBootstrap` (no manual scene YAML edits).
- **Shared capture UI** — Live mode reuses `**ScanGuidanceUI`**: targeting frame, distance/lighting labels, torch, cancel; centre button becomes red **Stop & Save**; gallery hidden in live mode. Static capture unchanged (gallery + body-part upload in Swift).
- **Unity networking (live only)** — `LiveNetworkManager` posts JPEG frames to `POST /api/v1/scans/verify` (no `body_part`); parses `raw_predicted_label` / `raw confidence (%)`. **Stop & Save** calls `POST /api/v1/scans/live-session` with session best result.
- **Swift JWT handoff** — `UnityScanHostConfig` + `ConfigureLiveScanNetwork` pass API base URL and bearer token before `BeginScanScene`. `ApplyStoredLiveScanNetworkConfig()` re-applies config after scene load (fixes early message arriving before managers exist).
- **Backend persistence** — `scan_mode` column on `scan_records` (`live_ar` | `static_capture`); live sessions stored without image blob (`original_image_path = "(live-ar-session)"`).
- **iOS history labels** — History rows distinguish **Live AR Scan** vs **Photo Capture** via `scan_mode`.
- **Integration fixes (device QA)** — `LiveModeOverlayGate` + `ScanSceneUiLookup` restore static-capture button input blocked by overlay canvas; gallery picker presents from Unity root view controller; bootstrap ensures `SkinCaptureController` wires before mode menu hides UI.

### Challenges encountered

1. **Ringworm bias in live captures** — Run 004 test metrics show 100% ringworm F1 on DermNet; field bias is **domain shift** (phone/AR) plus **missing anatomical context**, not a training failure.
2. **Grad-CAM initially empty** — Nested `top_activation.output` disconnected from model input; softmax produced `None` gradients.
3. **iOS Grad-CAM not visible despite API success** — Explicit `CodingKeys = "gradcam_image_base64"` conflicted with `convertFromSnakeCase`, decoding field as `nil`.
4. **Unity `il2cpp.a` linker error** — Building `UnityFramework` inside ARDermX workspace DerivedData instead of using prebuilt framework from `build-unity-framework.sh`.
5. **Bogus AR distance readings** — Stale Unity iOS exports and incorrect UI-to-raycast mapping produced implausible values (e.g. 40297 cm), blocking capture gating even when the user held the phone at a sensible distance.
6. **History lacks explainability replay** — `/me/scans` returns metadata only; Grad-CAM and original images are not yet served from disk for past scans.
7. **Live AR network config timing** — Swift sent JWT/API URL before `SkinScanScene` loaded; Unity kept bootstrap `localhost` default and live verify failed on device.
8. **Static capture buttons unresponsive after mode menu** — Overlay canvas and bootstrap race (`GameObject.Find` on inactive UI) left capture controls unwired.
9. **Gallery in live mode / picker not opening** — UI styler recreated gallery after wiring; photo picker needed Unity's embedded view controller as presenter.

### Solution / Actions taken

1. **Approach 1 (not retrain)** — Application-layer priors tunable without HPC; raw and adjusted labels both returned for calibration.
2. **Grad-CAM architecture fix** — `efficientnetb0(inputs)` spatial map + Lambda logits head; clip heatmap to [0,1] after resize.
3. **Swift decode fix** — Implicit camelCase key for `gradcamImageBase64`.
4. **Unity build workflow** — Documented: `./scripts/build-unity-framework.sh` then scheme **ARDermX-Unity** only; do not rebuild UnityFramework from workspace.
5. **Dedicated distance estimator** — `SkinDistanceEstimator` prefers LiDAR/environment depth, falls back to throttled centre raycast, and clamps to 3–80 cm; build script warns when C# changes outdate the export.
6. **History detail navigation** — `UserScanDetailView` gives users a dedicated result screen from the History tab; media replay deferred until `visualization_records` paths are exposed by the API.
7. **Deferred live-network apply** — `SwiftBridgeHost.ApplyStoredLiveScanNetworkConfig()` on scene ready and live-scan start; JSON parser reads raw model fields; first poll after 0.5 s warm-up.
8. **Input and wiring fixes** — `ScanSceneUiLookup` finds inactive UI; `LiveModeOverlayGate` disables overlay during static capture; `ScanCaptureUiStyler` respects `ScanGuidanceUiMode` for gallery visibility.
9. **Gallery picker presenter** — `GalleryImagePickerCoordinator` presents PHPicker from `UnityRuntimeController.embeddedPresentationViewController`.

### Progress reflection

Week 6 delivered the project's most clinically meaningful triage enhancement since Run 004 deployment: users now tag body location, the backend favours anatomically plausible conditions, and Grad-CAM provides visual explainability on device. The feature preserves frozen Run 004 weights (dissertation-friendly separation: CNN likelihood + Bayesian anatomical prior). By 14 Jun, the mobile stack also has a more reliable Unity build pipeline, credible AR distance guidance on device, and scan history drill-down for authenticated users.

By **25 Jun**, **Live AR Scan** completes the supervisor's request for a raw-model demonstration path: same AR guidance chrome as static capture, continuous verify polling, and authenticated session save — without body-part priors. Remaining work: calibrate prior multipliers from production logs, persist Grad-CAM files to `visualization_records` (and surface them in history), add matching UX on the web portal, and optional field calibration of live-scan UX (e.g. show rolling top-3, throttle on poor distance/lighting).

### Plans for next week

1. **Calibrate** `_ZONE_PRIOR_OVERRIDES` from logged `raw_predicted_label` vs adjusted outcomes per `body_part`.
2. **Persist** Grad-CAM JPEGs to disk and `visualization_records` table paths; expose saved media in `/me/scans` for history replay.
3. Execute **Run 005** (optional) for class 07 psoriasis/lichen recall.
4. Add **frontend-web** scan upload + explainability display (parity with iOS).
5. Resolve **confidence scale** contract drift (verify 0–100 vs history 0–1).
6. **Mobile capture fine-tuning** dataset planning to address domain shift.
7. Add a persistent **non-diagnostic disclaimer** on the Unity capture screen.
8. **Live AR polish** — optional gating of verify posts when distance/lighting poor; expose live-session Grad-CAM summary in history if persisted.

---

## Week 9 — 29 Jun to 5 Jul 2026

### Objectives for the week

1. Stabilise **Live AR Scan** verify polling on physical iOS devices (transport, timeouts, persistence semantics).
2. Add **server-side YOLO detection overlay** on live AR frames so users see bounding boxes and disease labels with confidence on the AR view.
3. Build a **Grad-CAM → YOLO pseudo-label** training path and deploy a tighter detector for field use.
4. Extend iOS with **batch gallery upload** and a **clinical card UI** aligned with Figma mobile designs.
5. Continue **Run 005** Optuna tuning for class 07 recall; automate weekly documentation sync.

### Activities completed

**Live AR transport and reliability**

- Added `**POST /api/v1/scans/verify-raw**` — raw JPEG body (no multipart) for high-frequency live polls.
- Native iOS **URLSession** bridge (`UnityLiveVerifyService`, `NativeLiveVerifyBridge`) bypasses UnityWebRequest stalls on device.
- Verify **watchdog timeout** (30 s) with forced abort on hung requests; `X-Live-Scan-Poll: 1` skips DB persistence on live polls.
- Switched live verify from multipart to raw endpoint; fast poll path after 0.5 s warm-up.

**YOLO detection overlay (live AR)**

- Backend `**YoloDetectionService**` (Ultralytics) returns normalised `detections[]` on live verify when enabled.
- Unity `**LiveDetectionOverlay**` renders server boxes and disease labels on the AR camera feed.
- Oversized pseudo-label boxes **clamped for display** (65% max side, 42% max area) instead of hidden.
- **Grad-CAM → YOLO pseudo-label pipeline** — `gradcam_bbox.py`, `pseudo_label_yolo.py`; HPC training runs (`yolo_pseudo`, `train_tight`).
- Deployed **tight pseudo-label weights** at `runs/detect/train_tight/weights/best.pt` as production default; added `**yolo_live_smoke_test.py`** for direct inference and HTTP verification.

**Mobile iOS — batch upload and UI**

- **Gallery batch upload** — select up to **100 images** from photo library; concurrent uploads with `BatchUploadProgressView` + `BatchScanResultsView`; body-part priors per image.
- **Clinical card UI** — removed Metal fluid backdrop; layered `**ClinicalCard`** surfaces aligned with Figma mobile designs (`DESIGN.md`).

**Machine learning**

- **Run 005 Optuna** — local GPU tuning (batch 32) targeting class **07** Psoriasis/Lichen recall.

**Documentation and automation**

- Authored weekly docs automation guide; scheduled Sunday logbook sync.
- Merged automation branch docs onto `main`; fixed automation to push directly to `main` (`workOnCurrentBranch`).
- Updated Figma canonical file reference (`AR-DermX Web UI Prototype`, MCP file key `j7UsoTFS7GbEXI0r7H8bLO`).

### Challenges encountered

1. **UnityWebRequest hangs on iOS** — Live verify POST never completed on device despite backend receiving requests in some runs.
2. **YOLO pseudo-label box scale** — Grad-CAM-derived training boxes often covered most of the frame, producing unreadable overlays until display clamping.
3. **Automation pushed to `cursor/` branch** — Cloud agent default created feature branches instead of committing to `main`.
4. **Logbook gap** — First automation run updated READMEs/TODO but skipped `supervisor-progress-report.md`.

### Solution / Actions taken

1. **Native URLSession bridge** — Swift performs live verify HTTP; Unity receives JSON via P/Invoke callback; Editor retains UnityWebRequest fallback.
2. **Display clamp in overlay** — `LiveDetectionOverlay` caps box dimensions for legibility while preserving classifier labels from the weights.
3. **Automation git config** — Set `workOnCurrentBranch: true`, `autoCreatePR: false`, explicit `git push origin main` in prompt.
4. **Manual merge + Week 9 logbook** — Recovered orphaned docs commits; this entry closes the supervisor logbook gap.

### Progress reflection

Week 9 completes the supervisor's live AR demonstration path with visible detection overlays and reliable device transport. The tight YOLO model is trained, deployed, and smoke-tested alongside Run 004 classification. iOS now supports high-volume gallery screening and a calmer clinical visual language. **Week 10** refactored live overlay labels to **YOLO localize + EfficientNet crop classify** (see Week 10 entry). Remaining work: persist Grad-CAM/detection metadata for history replay, and calibrate prior multipliers from production logs.

### Plans for next week

1. **Live overlay UX** — ~~flag all plausible diseases on one screen~~ → **done (Jul 7):** dual readout (full image + in-box classifier on YOLO crop); field QA on box clamp remains.
2. **Persist** Grad-CAM and detection metadata to `visualization_records`; expose in `/me/scans` history replay.
3. **Calibrate** anatomical prior multipliers from logged `raw_predicted_label` vs adjusted outcomes.
4. ~~**Web portal** — scan upload flow~~ **done (Jul 7):** `/scan` route; Grad-CAM replay on history pending `visualization_records`.
5. Resolve **confidence scale** contract drift (verify 0–100 vs history 0–1).

---

## Week 10 — 6 to 7 Jul 2026

### Objectives for the week

1. Produce **final-report diagram set** (draw.io) grounded in the implemented codebase.
2. Align **live AR detection UX** with the intended product behaviour: YOLO finds regions; **EfficientNet classifies what is inside the box**.
3. Document **P1 execution order** (Grad-CAM persistence, `disease_info`, lifespan preload) with P0 contract work deferred.

### Activities completed

**Final-report diagrams**

- Added version-controlled draw.io sources under `[diagrams/](diagrams/)`: use case, component, deployment, ERD, backend/mobile class, static + live AR sequence, activity, state machine, ML pipeline.
- Word export guide and suggested figure captions in `[diagrams/README.md](diagrams/README.md)`.

**Live AR two-stage pipeline**

- Refactored `ScanVerificationService._run_live_detections`: YOLO supplies normalized box coordinates; each crop is resized to 224×224 and classified by **EfficientNet-B0** (raw softmax, no anatomical prior on live path).
- Updated `DetectionItem` schema/docs: `label` and `confidence (%)` on `detections[]` are classifier outputs on the crop, not YOLO class-head labels.
- Unity `**LiveDetectionOverlay**` / `**SkinCaptureController**`: status line `Full image: …`; box label `In box: …`; confidence displayed as percent.

**Documentation sync**

- Updated `[TODO-list.md](TODO-list.md)`, `[README.md](README.md)`, `[LIVE_SCAN.md](../mobile-ios/UnityProject/Assets/AR-DermX/LIVE_SCAN.md)`, `[backend/README.md](../backend/README.md)`, `[anatomical-prior-filtering.md](anatomical-prior-filtering.md)`, `[image-verification-instruction.md](image-verification-instruction.md)`, and live AR sequence diagram notes.

**Web scan upload**

- Added protected `**/scan**` route in `frontend-web` with `api.verifyScan()` (multipart `FormData`), Grad-CAM display, top-3 alternatives, and low-confidence warning (raw model; no body-part picker on web).

### Challenges encountered

1. **Classifier vs YOLO label mismatch on device** — Full-frame EfficientNet often read **Healthy** while YOLO class head flagged a disease at low confidence (~27%), confusing supervisors during live demos.
2. **Overlay confidence format** — Box labels showed `0.27` (fraction) while the status line showed `73%`, making disagreement look worse than it was.

### Solution / Actions taken

1. **Crop-and-classify** — Box labels now come from the same EfficientNet model applied to the YOLO region; YOLO is localization-only in the live response.
2. **Dual readout UX** — Explicit **Full image** vs **In box** labels so users understand two scopes of the same classifier family.
3. **Percent formatting** — Overlay uses `F0%` consistently.

### Progress reflection

Week 10 closes the conceptual gap between detection and classification in live AR and adds **web scan upload** (raw model + Grad-CAM). The dissertation diagram set is export-ready from draw.io. Remaining **P1** work: persist Grad-CAM JPEGs to `visualization_records`, seed `disease_info` for all 10 Run 004 classes, FastAPI lifespan preload, and iOS history replay of saved explainability artifacts.

### Plans for next week

1. **Persist** Grad-CAM JPEGs to disk + `visualization_records`; expose paths on `/me/scans` for history replay.
2. **Seed** `disease_info` for all 10 Run 004 triage classes with clinical advice text.
3. **Lifespan** model/YOLO preload in FastAPI startup; add model-readiness health fields.
4. **Field QA** — tune YOLO display clamp from device sessions; evaluate whether multiple boxes should surface on live overlay.
5. Continue **Run 005** / class **07** recall evaluation.
6. **Web history UX** — show Grad-CAM replay on `/account` when `visualization_records` API lands.

---

## Week 10 (continued) — 8 to 9 Jul 2026

### Objectives for the period

1. Close **dissertation UAT gaps** for profile management (FR-13) and encyclopedia search (FR-12).
2. Simplify **web and iOS screening** to raw Run 004 model for supervisor demos (anatomical prior UI disabled by default).
3. Add a **public home demo** so visitors can try sample scans without registering.

### Activities completed

**Web portal**

- `**HomeScanDemo**` on `/` (`#try-scan`) — four sample images from `public/samples/`; raw verify without login.
- `**/scan**` — protected upload uses raw model only (no body-part picker); Grad-CAM + top-3 + low-confidence UI via `ScanResultDisplay`.
- **Profile** — `/account` form for display name, age, sex, phone, city; `api.updateProfile()` → `PATCH /me/profile`.
- **Encyclopedia search** — `filterEncyclopediaEntries()` + search input on `/disease-info`.

**iOS native app**

- `**ScanFeatureFlags.isBodyPartSelectionEnabled = false**` — skips `BodyPartSelectionView`; uploads omit `body_part` (source retained for re-enable).
- **Settings profile editor** — display name, age, sex picker, phone, city; keyboard dismiss on save.
- **Encyclopedia search** — `.searchable` on `DiseaseInfoView` (offline bundled data).
- **Home greeting** — uses `displayName` when set.

**Backend**

- Extended `users` with `display_name`, `age`, `sex`, `phone`, `city`; startup column ensure in `init_db.py`.
- `PATCH /api/v1/me/profile`; `MeResponse` includes all profile fields.

**Deferred**

- **Find Doctor** (FR-07) — Phase 3 held pending product instruction.

### Progress reflection

The app now satisfies technical test items **#4** (profile update) and **#7** (encyclopedia search) from the proposal test plan, with Find Doctor still outstanding. Raw-model-only uploads on web and iOS align live demos with Run 004 classifier behaviour without anatomical prior confusion.

### Plans for next week

1. **Find Doctor** (when approved) — medical alert + maps deep link on high-risk results.
2. **Persist** Grad-CAM JPEGs to `visualization_records`; expose on `/me/scans` for history replay.
3. **Seed** `disease_info` for all 10 Run 004 classes.
4. **P0 contract** — confidence scale (`0–100` vs `0–1`) and auth API documentation alignment.

---

## Week 11 — 6 to 12 Jul 2026

### Objectives for the week

1. Close the **P1 history-replay gap** — persist Grad-CAM JPEGs to disk and expose saved scan media on `/me/scans`.
2. Deliver **proposal compliance** items: consent gate (FR-02), capture quality gates (FR-04), and triage advice (FR-06).
3. Add **scan report export** on web and iOS so users can save or share screening summaries with explainability images.
4. Polish the **public home demo** after the first `/scan` and profile sprint.

### Activities completed

**Scan media persistence and history replay (10 Jul 2026)**

- `**ScanPersistenceService**` now writes original JPEGs under `backend/uploads/scans/` and Grad-CAM overlays to `visualization_records.heatmap_path` on authenticated static verify.
- `**ScanMediaService**` resolves owned scans and serves binary media via `GET /api/v1/me/scans/{id}/original` and `GET /api/v1/me/scans/{id}/gradcam`.
- `**/me/scans` list** includes `has_original_image` and `has_gradcam` flags; detail route returns `body_part` when stored.
- **Web** — `UserScanDetailPanel` fetches and displays saved original + Grad-CAM; `ScanResultExportActions` + `scanReportExport.js` build PDF/PNG exports from live or history results.
- **iOS** — `ScanHistoryView` detail loads media from API; `ScanReportExporter` + `ScanResultExportBar` share PDF reports via `ShareSheet`.

**Consent, quality gates, and triage (10 Jul 2026)**

- **FR-02 Consent** — `/terms` and `/privacy` legal pages; register checkbox; iOS `ConsentView` + `ConsentStore` before first AR/gallery scan; web `ScanConsentGate` before `/scan` upload.
- **FR-04 Pre-processing** — Unity capture disabled until lighting and distance gates pass; Laplacian focus check in `CaptureImageQualityAssessor` before JPEG handoff; backend `ImageQualityService` rejects blurry or under-exposed web uploads (HTTP 422).
- **FR-06 Triage** — `TriageService` maps disease codes to `red` / `orange` / `green` with `clinical_advice` from `disease_seed.py`; fields on `ScanVerifyResponse`; iOS `TriageStatusBadge` shows the tier and advice. The web presentation implemented in this sprint was removed by product decision on 16 Jul 2026.
- **FR-07 / FR-09** — Find Doctor and 3D inspection cancelled by product decision.

**Web home demo polish (10 Jul 2026)**

- Refined `**HomeScanDemo**` sample-scan layout and result presentation on `/` (`#try-scan`) after the Jul 9 profile and encyclopedia sprint.

**Web Figma theme, Unity live-save, and mobile UI alignment (12 Jul 2026)**

- **Web theme** — `frontend-web` tokens updated to Figma clinical palette: primary `#4274D9`, navy `#0A2947`, light backgrounds, white cards (`tailwind.config.js`, `index.css`).
- **Home demo** — Equal-height sample cards; library updated to `sample_scan_11(P).png`, `sample_scan_03(AC).png`, `sample_scan_11(FR).jpg` (fungal ringworm), `sample_scan_12(AT).png`.
- **Figma mobile AR** — M08 mode menu (vertical pills), M09 live scan, M10 static capture; white torch/gallery icons from shared design assets.
- **Unity UX** — M08 pill mode menu; live disclaimer footer; Stop & Save label/tap target; torch/cancel spacing for wide Stop & Save pill.
- **Native live-session save** — `POST /scans/live-session` routed through iOS URLSession (same bridge pattern as live verify); 30 s watchdog prevents indefinite "Saving best result..." hang on device.

### Challenges encountered

1. **History replay blocked on metadata-only API** — `/me/scans` previously returned disease name and confidence but no paths or media endpoints, so Grad-CAM could not be reviewed after leaving the result screen.
2. **Quality variance on web uploads** — Browser-selected photos often failed distance/lighting gates that Unity enforces in AR; backend needed an independent blur/brightness check.
3. **Triage without seeded `disease_info`** — Clinical advice text had to ship from `disease_seed.py` until the full `disease_info` table seed lands.

### Solution / Actions taken

1. **Disk persistence + media routes** — Store originals and Grad-CAM JPEGs at verify time; expose download routes guarded by JWT ownership checks.
2. **Dual quality gate** — Unity pre-capture assessor for mobile; `ImageQualityService` for web multipart uploads.
3. **Inline clinical advice seed** — `clinical_advice_for_code()` supplies FR-06 copy per disease code without waiting on admin seed tooling.
4. **Export helpers** — Shared report layout on web (`ScanReportExporter` class) and iOS (`ScanReportExporter` + share sheet) using the same triage and explainability fields.

### Progress reflection

Week 11 closes the highest-priority P1 gap from Weeks 9–10: authenticated users can now replay saved originals and Grad-CAM overlays from history and export a screening summary. Consent, quality, and triage fields align the product with the dissertation functional requirements (FR-02, FR-04, FR-06) on both web and iOS. Remaining P1 work: seed the full `disease_info` table, FastAPI lifespan model preload, and P0 confidence-scale contract alignment.

### Plans for next week

1. **Seed** `disease_info` for all 10 Run 004 classes with editable admin copy.
2. **Lifespan** model and YOLO preload in FastAPI startup; add model-readiness health fields.
3. **P0 contract** — align confidence scale (`0–100` vs `0–1`) across verify response and history UI.
4. **Calibrate** anatomical prior multipliers from production logs when body-part selection is re-enabled.
5. Continue **Run 005** / class **07** recall evaluation.

---

## Week 12 (6–13 Jul 2026)

### Work completed

1. **Confidence scale contract** — History and admin APIs expose `confidence_score` as **0–100** (DB remains 0–1); web and iOS history UIs aligned.
2. `**disease_info` upsert** — Startup seed refreshes all 10 Run 004 rows; admin can edit copy via `GET/PATCH /admin/diseases`.
3. **Admin console** — Overview stats, user directory, and disease editor wired to backend; **privacy:** users show `scan_count` only (no per-user scan diagnoses or media paths).
4. **Clinical disclaimers** — Screening banners on web history detail, home demo intro, and iOS result view.
5. **API contract docs** — `[api-contract.md](api-contract.md)`; auth login (`email` or `user_id`) and verify persistence matrix documented.
6. **Home demo** — Trimmed to three sample cards (psoriasis, acne, fungal ringworm).

### Plans for next week

1. **Lifespan** model and YOLO preload polish; model-readiness health fields.
2. **Figma** web screens and shared component library.
3. **Tests / CI** for auth and scan contracts.
4. Replace **dev defaults** before any shared deployment.
5. **Calibrate** anatomical priors when body-part selection is re-enabled; continue Run 005.

---

## Week 13 — 14 to 16 Jul 2026

### Objectives for the week

1. Complete **HPC YOLO full retrain** on lesions single-class data and evaluate domain shift on AR-DermX images.
2. Wire **experimental full weights** for Live AR **device trial** without changing production code defaults.
3. Close **backend model lifecycle** (lifespan preload + readiness health).
4. Fix **Unity disclaimer** persistence on static and live AR capture.
5. Align **web landing** with product needs — retain **Try Scan** on `/`; treat **implemented web UI as source of truth** for Figma.
6. Harden **local secrets** and **scan abuse protection** (upload size + per-route rate limits) with contract CI coverage.
7. Record the proposal deviation: **cancel U-Net segmentation** and treat **YOLO + Grad-CAM** as the localisation/explainability path.

### Activities completed

**YOLO full retrain on HPC (14–15 Jul 2026)**

- **Proposal change:** Planned **U-Net lesion segmentation was cancelled** and **replaced by YOLO** bounding-box localisation (with Grad-CAM retained for static-verify explainability). No U-Net model, mask dataset, or segmentation API was implemented; Live AR localisation is YOLO-only going forward.
- Prepared single-class lesions dataset from partial upload (3,722 train + 1,100 test; 10% train holdout for val).
- Trained YOLOv8n **40 epochs** (`runs/detect/full/weights/best.pt`).
- **Lesions test eval** (conf 0.15): detection rate **88.7%**, mAP50 **0.87**, precision **0.93**, recall **0.81**.
- **AR-DermX healthy eval** (conf 0.10, 80 images): false positive rate **12.5%** vs pilot **~97.5%** — major improvement for Live AR.
- Documented complete-dataset retrain path when full `lesions.zip` (~8,800 train images) is uploaded.

**Live AR device trial configuration (15 Jul 2026)**

- Local `backend/.env` override: `YOLO_WEIGHTS_PATH=../runs/detect/full/weights/best.pt`, `YOLO_CONFIDENCE_THRESHOLD=0.15`.
- Production default in code remains `train_tight/best.pt`; rollback by removing env override.

**Backend model lifecycle (15 Jul 2026)**

- `**ModelLifecycleService**` — FastAPI lifespan-owned shared preload for classifier and YOLO.
- `**GET /api/v1/health/ready**` — `classifier_ready`, `yolo_ready`, weight basenames only (path-safe).
- Classifier missing → HTTP 503; YOLO optional failure → degraded 200.

**Unity capture disclaimer (15 Jul 2026)**

- Persistent screening disclaimer above safe area on **static capture** and **Live AR**; non-blocking raycasts.
- Updated `LIVE_SCAN.md` and `mobile-ios-unity-integration.md`; Unity iOS re-export and device QA completed.

**Web landing and documentation (15 Jul 2026)**

- Restored `**HomeScanDemo**` (`#try-scan`) on `/` after Figma-only trim removed it; removed separate `/try` route.
- Added `**docs/handoff.md**` (session handoff), `**docs/report.md**` (report Section 1: tech stack + progress for proposal comparison).
- Updated logbook, TODO changelog, Figma handoff note: **web UI leads, Figma follows**.
- Reorganized docs layout (`figma_instructions/`, `training-runs/training-instructions.md`) and aligned `.gitignore` for export indexes.

**Backend contract CI and Unity gallery fix (15 Jul 2026)**

- Model-free FastAPI contract tests for auth and scan routes; GitHub Actions workflow with in-memory SQLite and lightweight `requirements-ci.txt`.
- Static AR gallery button aligned to torch / safe-area row in Unity.

**Secret hardening and scan abuse protection (15–16 Jul 2026)**

- Removed committed JWT/MySQL password fallbacks. Root `.env.example` + Compose now require `SECRET_KEY`, `MYSQL_*`, and `DATABASE_URL` from an ignored `.env`. Bootstrap sysadmin password `123` retained by project-owner instruction for local workflow only.
- **Upload cap** — streaming `BoundedUploadReader` + `ScanRequestProtectionMiddleware`; default **10 MiB** (`MAX_SCAN_UPLOAD_BYTES`); oversized requests return **413** before inference.
- **Per-IP rolling limits** (default window **60 s**): static verify **10**, Live AR poll **60**, live-session save **10**. Exceeding returns **429** with `Retry-After`. Limiter is process-local (Redis recommended before multi-worker scale-out).
- Contract tests cover 413/429 behaviour; Compose and both `.env.example` files document the knobs. `[api-contract.md](api-contract.md)` documents the matrix.

**Cross-stack code review and documentation correction (16 Jul 2026)**

- Reviewed backend security, auth, persistence, ML lifecycle, React web, SwiftUI, Unity live scanning, Docker, CI, and build structure. Full findings: `[cross-stack-review-2026-07-16.md](cross-stack-review-2026-07-16.md)`.
- Verification baseline: backend **26/26 tests passed**; Vite production build passed with a large-chunk warning; web lint failed because ESLint is missing; the current generic Swift-only build incorrectly pulled Unity and failed on `il2cpp.a`.
- Highest-priority findings at review time: `/admin/users` exposes bcrypt hashes; validation logs may capture sensitive rejected input; `/scans/live-session` trusts client-asserted diagnoses; signed-in home-demo requests could persist sample scans. The demo-history issue was resolved later on 16 Jul 2026.
- Corrected roadmap/report status: password reset delivery, consent separation, admin privacy, live-session integrity, decoded-image limits, Swift-only project generation, and full-stack CI are incomplete rather than complete.
- This activity was read-only. No production code was changed; remediation is scheduled as P0/P1 work.

**Web triage feature removal (16 Jul 2026)**

- Removed the dedicated React `/triage` patient queue and all supporting mock data/components.
- Removed triage level badges and clinical advice from web scan results, disease encyclopedia cards, and the admin disease editor; the web now presents labels, confidence, alternatives, Grad-CAM, and disclaimers only.
- Synchronized Figma by deleting `15 Triage`, removing the badge from `12 Scan / Result`, and updating the landing eyebrow; removed the W15 export/catalogue entry.
- Updated the project README, web design guide, TODO, handoff, report, final-report source, and Figma handoff documentation. Backend/mobile FR-06 behaviour remains outside this web-only removal.

**Home demo non-persistence hardening (16 Jul 2026)**

- Replaced the home demo's session-aware `api.verifyScan(...)` call with dedicated `api.verifyDemoScan(file)`, which accepts no token and cannot send an `Authorization` header.
- Preserved authenticated `/scan` uploads and their expected history persistence through the existing token-aware API method.
- Added two dependency-free Node regression tests: demo requests remain anonymous and authenticated uploads retain Bearer auth.
- Verification: `npm test` **2/2 passed** and the Vite production build passed; the existing large-chunk warning remains.

**P0 admin privacy and error-log redaction (16 Jul 2026)**

- Removed `encrypted_password` from `AdminUserDetail` and `/admin/users`; the API now returns account metadata plus `scan_count` without exposing bcrypt hashes.
- Added an admin API regression proving password field names and stored hash values never appear in the serialized response.
- Added recursive structured-log redaction for Pydantic `input`, passwords, tokens, authorization/cookie data, API keys, and secrets, plus Bearer/unstructured secret filtering.
- Added two error-logger regressions proving safe diagnostics remain while submitted validation input and credentials are absent.
- Full backend verification: **29/29 tests passed**.
- Recorded the freeze limitation: `/scans/live-session` saves client-asserted prototype data and is not suitable for trusted clinical records until server-issued or signed proof is implemented.
- Project-owner decision: retain bootstrap sysadmin password `123` for the frozen private/local workflow; do not expose this build to shared or public access.

### Challenges encountered

1. **Partial lesions dataset** — Mac and HPC archives share the same gap (3,722 train images, no `images/val/`); full retrain quality limited until complete upload.
2. **Oversized YOLO boxes** — improved metrics but ~31% of lesion-test detections still >50% frame area; display clamp remains important for Live AR.
3. **Figma vs product scope** — trimming landing to match Figma frame 01 removed the public Try Scan demo; reversed per product requirement.
4. **Public scan endpoints** — anonymous verify/demo must remain usable while resisting oversized payloads and burst traffic; Live AR polling needs a higher allowance than static uploads.
5. **Completion-label drift** — several documents described prototype flows as production-complete even though reset delivery, consent records, admin responses, and CI still have material gaps.
6. **Cross-client integrity** — the server cannot currently distinguish a real live inference result from a fabricated client payload. The web demo non-persistence issue identified during review was resolved later on 16 Jul 2026.

### Solution / Actions taken

1. **Proceed with partial-data full run** for device trial; documented complete-dataset retrain in `run_full.sh` and `handoff.md`.
2. **Threshold and eval scripts** — `run_eval_ardermx.sh`, `compare_yolo_thresholds.py` for healthy FP tuning.
3. **Restore Try Scan on `/`** — keep `HomeScanDemo` on landing; Figma updates should reflect implemented UI, not replace it.
4. **Separate rate scopes** — static / live-poll / live-session buckets so Unity’s ~2 s poll cadence is not starved by static scan quotas; keep transport and application-layer size checks so chunked bodies cannot bypass `Content-Length`.
5. **Create one audit source of truth** — added `cross-stack-review-2026-07-16.md` and linked the TODO, handoff, report, API, testing, backend, web, and mobile documentation to it.
6. **Re-prioritize remediation** — security/integrity findings now precede report polish and postponed detector training.
7. **Force home demos anonymous** — introduced a tokenless client method plus request-header regression tests so signed-in sessions cannot persist bundled samples.

### Progress reflection

Week 13 delivers a **credible path to better Live AR boxes**, plus useful **production-shaped backend controls**: model readiness, required secrets, contract CI, and scan abuse protection. Formally, **U-Net segmentation is out of scope** — localisation is **YOLO**, explainability on static scans remains **Grad-CAM**. The cross-stack audit also establishes an important boundary: AR-DermX is an integrated screening prototype, not yet safe for external production use. Security, privacy, result integrity, build separation, and full-stack CI now take precedence over optional model work.

### Plans for next week

1. **Development freeze** — lock the application baseline and shift to report writing (declared 17 Jul 2026).
2. Remaining hardening (live-session integrity, auth limits, CI expansion) deferred until unfreeze.
3. **Postponed** — complete-dataset YOLO retrain and further detector phone tuning until further notice; Run 005 resumes only when capacity allows.

---

## Week 14 — 17 Jul 2026

### Objectives for the week

1. Formally freeze feature and application development for dissertation/report writing.
2. Document freeze constraints (private/local only, live-session prototype limitation, deferred backlog).

### Activities completed

**Development freeze declared (17 Jul 2026)**

- Owner decision: stop feature/application development at git commit `**d42700f**` on `main`.
- Added canonical freeze notice `[development-freeze.md](development-freeze.md)` and linked from handoff, TODO, docs index, root README, report, and cross-stack review.
- Allowed work during freeze: report/dissertation writing, non-behavioural documentation fixes, private supervisor demos.
- Retained constraints: bootstrap sysadmin `123` for private/local only; `/scans/live-session` remains client-asserted prototype data unsuitable for trusted clinical records.
- Open P0/P1/P2 remediations remain on the backlog but are deferred until an explicit unfreeze.

### Challenges encountered

1. **Incomplete production hardening** — live-session integrity and several P1 controls remain open; freeze accepts this for private dissertation use only.

### Solution / Actions taken

1. **Freeze with explicit scope** — document what is allowed vs what requires unfreeze so report writing can proceed without silent feature creep.

### Progress reflection

Week 14 closes active product development for the current dissertation cycle. The repository is a coherent private screening prototype with documented limitations, not a production deployment.

### Plans for next week

1. Continue Final Report / `report.md` writing against the frozen baseline.
2. Use private demos from `d42700f` for supervisor evidence as needed.
3. Do not implement deferred review items unless the freeze is lifted.

---

## Week 15 — 18 to 19 Jul 2026

### Objectives for the week

1. Maintain documentation accuracy during the development freeze without changing application behaviour.
2. Run the scheduled weekly logbook sync from repository state on `main`.
3. Continue Final Report / `report.md` writing against the frozen baseline.

### Activities completed

**Weekly documentation sync (19 Jul 2026)**

- Reviewed `git log --since="7 days ago"` on `main`: no application commits after the **17 Jul freeze** (`d42700f` / docs commit `a696e04`).
- Refreshed supervisor logbook cumulative status, TODO rolling progress, and docs index dates through **19 Jul 2026**.
- Confirmed frozen baseline unchanged: backend **29/29** tests, web demo auth-boundary **2/2**, private/local constraints per `[development-freeze.md](development-freeze.md)`.

### Challenges encountered

1. **No new implementation progress** — Expected under freeze; report writing and doc hygiene are the only active workstreams.

### Solution / Actions taken

1. **Document-only weekly sync** — Updated logbook footer and indexes; no code or README behaviour changes required.

### Progress reflection

Week 15 confirms the repository remains stable at the frozen dissertation baseline. Supervisors can rely on `d42700f` for private demos; deferred P0/P1 items (notably live-session integrity) stay on the backlog until unfreeze.

### Plans for next week

1. Continue Final Report / `report.md` writing and figure export from frozen diagrams.
2. Repeat weekly logbook sync on schedule; skip application commits unless the owner lifts the freeze.
3. Do not deploy or share the build beyond the private local workflow.

---

## Week 16 — 20 to 21 Jul 2026

### Objectives for the week

1. Improve static AR capture usability under the freeze via an **owner-authorized UX hotfix** (no hard lighting/distance locks).
2. Keep docs, diagrams, and Figma aligned with the new capture reminder behaviour.
3. Confirm lesions dataset completeness for YOLO work; keep **U-Net cancelled / YOLO localisation** recorded (proposal change first noted in Week 13).
4. Align Final Report direction with supervisor feedback (structure, results emphasis, title).

### Activities completed

**Owner-authorized Unity capture UX hotfix (20 Jul 2026)**

- Replaced static Capture hard-gates for lighting/distance with a non-blocking **Continue / Cancel** reminder popup (`CaptureConditionReminderPopup`).
- Disabled the Unity Laplacian focus reject before JPEG handoff; backend web quality checks remain.
- Restored Capture shutter icon when returning from Live AR **Stop & Save** (`ScanCaptureUiStyler`).
- Recorded the hotfix exception in [`development-freeze.md`](development-freeze.md). Commit: `ad63b36`.

**Documentation, diagrams, and Figma sync (20 Jul 2026)**

- Updated mobile integration / Live Scan docs, report capability status, and behavioural diagrams (activity, state, sequence, mobile class) for soft reminders.
- Added Figma state frame **M13b AR / Static Capture — Reminder popup** beside frozen M13. Commit: `4bd07ac`.

**YOLO dataset check and proposal documentation (21 Jul 2026)**

- Re-unpacked local `backend/dataset/lesions.zip`; health check confirms the archive itself is **partial** (3,722 train images, 0 val images, test OK) — not a larger hidden complete set.
- Decision: **stick with YOLO**; do not implement U-Net. Handoff and Week 13 logbook entries record **U-Net cancelled → YOLO localisation + Grad-CAM**.
- Confirmed tuning on this partial set can yield modest Live AR gains (especially confidence threshold), not large leaps without more data.

**Supervisor meeting — Final Report direction (21 Jul 2026)**

- Reorganized the **Final Report** structure per supervisor guidance.
- Agreed writing focus: prioritise **Results & Discussion** over further feature implementation.
- Renamed project/report title from  
  *AR-DermX: A Machine Learning-Driven Medical Diagnosis enhanced by 3D Augmented Reality*  
  to  
  **AR-DermX: An Augmented Reality-Based Skin Condition Screening System Using Machine Learning**  
  (screening, not medical diagnosis; AR-first framing).

### Challenges encountered

1. **Freeze vs usability** — Hard capture gates blocked demos; required an explicit owner exception rather than a silent feature change.
2. **Lesions “complete” set unavailable** — Labels exceed images; `images/val` missing in zip; complete retrain remains postponed.
3. **Capture chrome regression** — Live AR Stop & Save hid `CaptureIcon`; static mode needed explicit restore.
4. **Report framing** — Former title overstated clinical diagnosis and underplayed AR; supervisor required screening-oriented wording and a results-led structure.

### Solution / Actions taken

1. **Authorized hotfix only** — Soft reminder popup + focus gate off; freeze otherwise remains in force.
2. **Treat partial lesions as working dataset** for YOLO iteration; re-unpack for consistency; holdout-val for prepare/train.
3. **Doc/design sync** — Diagrams + Figma M13b so report artefacts match the device UX.
4. **Report rewrite plan** — Adopt new title; reorganize Final Report chapters; concentrate effort on Results & Discussion against the frozen system baseline.

### Progress reflection

Week 16 keeps the dissertation freeze intact while making static capture demo-friendly. Localisation strategy stays **YOLO (not U-Net)**; Grad-CAM remains the static explainability path. Supervisor feedback locks the dissertation narrative: **screening (not diagnosis)**, AR-based system title, and **results-first** report writing rather than new ML features.

### Plans for next week

1. Apply the reorganized Final Report structure and new title in `docs/report.md` / Final Report materials.
2. Draft and expand **Results & Discussion** using frozen baseline evidence (Run 004, YOLO trial, capture UX, web/iOS).
3. Private supervisor demos with capture reminder UX after Unity → iOS re-export if needed.
4. No U-Net work; optional YOLO confidence / phone tuning only if the owner authorises further freeze exceptions.
5. Do not share or publicly deploy the build.

---

## Week 17 — 22 to 26 Jul 2026

### Objectives for the week

1. Freeze and export the **Final Report diagram set** (draw.io sources + PNG/SVG) aligned with the frozen codebase.
2. Compile **Run 000–004 evaluation evidence** for Results & Discussion, including legacy merged-split baselines.
3. Fix a silent **inference graph mismatch** so deployed scan verify matches Run 004 training metrics.
4. Continue Final Report writing under the development freeze without new product features.

### Activities completed

**Training evaluation archive (21–22 Jul 2026)**

- Added per-run JSON reports under `backend/logs/` (`eval_test_report_run000.json` through `run004.json`); renamed the generic Run 002 artifact to `eval_test_report_run002.json`.
- Authored `backend/scripts/evaluate_legacy_merged_runs.py` — rebuilds the capped merged 10-class split (6,500/class, seed 1337) for Run 000/001 weights without touching the Run 004 triage `final_split`.
- Logged local re-evaluation output in `eval_legacy_merged_runs.log` and `eval_run004.log`; updated training-run markdown to reference renamed evaluation PDFs.

**Final Report diagram freeze and exports (23 Jul 2026)**

- Aligned all eleven `.drawio` sources (`01`–`11`) with the frozen implementation: capture reminder popup on static AR, web triage removal, YOLO localisation (U-Net cancelled), deployment topology without HPC.
- Published report-ready **PNG (2×, 20 px border)** and **SVG** under `docs/diagrams/Exports/`; added [`diagrams/FROZEN.md`](diagrams/FROZEN.md) and refreshed [`diagrams/README.md`](diagrams/README.md) with Word insertion captions.
- Normalized use-case export filenames (`01-use-case.png` / `.svg`); linked diagram freeze in [`development-freeze.md`](development-freeze.md).

**Owner-authorized ML inference fix (25 Jul 2026)**

- Fixed `SkinInferenceService` to build EfficientNet-B0 with `weights="imagenet"` (ImageNet stem Rescaling layer), matching `training_scripts.model_builder.ModelBuilder`.
- Previous `weights=None` construction loaded Run 004 checkpoints but altered the forward graph, silently dropping test accuracy from **~96.94% to ~93.36%**.
- Added nested-layer count warning (expected ≥ 238) and refused a `weights=None` fallback when ImageNet init fails. Commit: `76d5367`.

**Weekly documentation sync (26 Jul 2026)**

- Refreshed supervisor logbook Week 17, cumulative status, TODO rolling progress, and docs index through **26 Jul 2026**.

### Challenges encountered

1. **Non-comparable run splits** — Run 004 triage `final_split` cannot evaluate Run 000/001 merged weights; required a separate rebuild script and clear labelling in report tables.
2. **Silent inference regression** — Weights loaded successfully while the stem graph differed from training; API responses looked valid but no longer matched published Run 004 metrics.
3. **Freeze vs correctness** — The inference fix changes backend behaviour; treated as an owner-authorized dissertation-evidence correction, not a new feature.

### Solution / Actions taken

1. **Legacy evaluator script** — Isolated merged-split rebuild under `dataset/merged_run_eval/` with documented CLI flags.
2. **Stem parity enforcement** — Match training's ImageNet stem; log layer counts; fail closed rather than fall back to a mismatched graph.
3. **Diagram freeze** — Single canonical export set for Word; deployment figure omits HPC and shows runtime topology only (Mac, Compose, iPhone LAN).

### Progress reflection

Week 17 completes the **report figure pipeline** and strengthens **Results & Discussion** evidence with reproducible Run 000–004 evaluation artifacts. The inference stem fix restores parity between deployed scan verify and the Run 004 training baseline — critical for honest dissertation metrics. Product development remains frozen; active work is Final Report writing and documentation hygiene.

### Plans for next week

1. Continue **Results & Discussion** drafting using frozen diagrams and evaluation JSON/PDF evidence.
2. Insert exported figures from `docs/diagrams/Exports/` into the Final Report Word draft.
3. Repeat weekly logbook sync on schedule; no application commits unless the owner authorises further freeze exceptions.
4. Do not share or publicly deploy the build.

---

## Week 18 — 27 Jul to 2 Aug 2026

### Objectives for the week

1. Add **HPC training infrastructure** for optional **Run 005** (focused Optuna on class 07 recall) without changing production inference.
2. Continue **Final Report / Results & Discussion** writing against the frozen application baseline.
3. Keep repository hygiene for dissertation artifacts (gitignore, README accuracy, evaluation evidence).

### Activities completed

**Run 005 parallel Optuna launcher (30 Jul 2026)**

- Added `backend/training_scripts/optuna_parallel_runner.py` — spawns one worker per GPU on Lumiere **4× L40S** nodes (`gpu-24c-l40s-4g`), each with isolated `CUDA_VISIBLE_DEVICES`, sharing one SQLite Optuna study (`run005_class07_focus`).
- Extended `tune_optuna.py` for worker-mode execution and post-study `optuna_best_hparams.json` export.
- Commits: `f63ad27` (launcher), `30b7353` (startup hardening).

**Parallel Optuna startup hardening (30 Jul 2026)**

- Normalised Optuna SQLite storage to **absolute paths** so multi-process workers resolve the same DB file.
- **Bootstrap the shared study** in the launcher before worker subprocesses start, avoiding race failures on first trial.
- Surface worker crash exit codes in launcher logs for HPC debugging.

**Evaluation and report evidence (28–29 Jul 2026)**

- Archived Run 004 test-set **ROC/PR metrics** as `backend/logs/run004_test_roc_pr_metrics.json` (macro ROC-AUC ~0.998, per-class curves) for Results & Discussion tables.
- Expanded `.gitignore` for local UAT tooling, Chapter 4 report generators, parallel Optuna worker logs, and other dissertation-only paths (commits `8136511` through `f70518b`).

**Documentation accuracy (1 Aug 2026)**

- Root `README.md`: clarified post-freeze commit scope; aligned disease labels with `classifier_constants.py`; corrected Live AR endpoint to `POST /scans/verify-raw` via native URLSession; converted doc links to markdown form.
- Removed obsolete `docs/diagrams/sample-erd.drawio` (canonical ERD remains `04-erd.drawio` in the frozen diagram set).

### Challenges encountered

1. **Run 005 credits gap** — Run 005 was previously marked canceled (15 Jul) for lack of HPC credits; parallel launcher reduces wall-clock when credits return but does not remove credit cost.
2. **Multi-GPU Optuna SQLite races** — First parallel launch failed when workers created competing study handles; required launcher-side bootstrap and absolute DB paths.
3. **Freeze vs training tooling** — New scripts change the HPC workflow only; API inference and deployed weights remain Run 004.

### Solution / Actions taken

1. **Parallel worker launcher** — Documented CLI in `optuna_parallel_runner.py` module docstring; workers split 20 trials across 4 GPUs.
2. **Deterministic study init** — Launcher creates/loads the study once, then forks workers with pre-assigned trial counts.
3. **Scope boundary** — Treat Run 005 tooling as owner-authorized **training infrastructure** during freeze; no production weight swap until Run 005 meets deploy criteria in `run-005-optuna-class07-focus.md`.

### Progress reflection

Week 18 prepares optional class-07 refinement on HPC while the dissertation-facing application stays frozen at Run 004. Parallel Optuna should cut Run 005 search time on 4-GPU nodes when credits are available. Active workstreams remain Final Report writing (Results & Discussion, ROC/PR evidence) and scheduled documentation hygiene — not new product features.

### Plans for next week

1. Continue **Results & Discussion** drafting; insert frozen diagram exports and Run 000–004 / ROC–PR JSON evidence.
2. Execute **Run 005** on Lumiere when credits allow (`optuna_parallel_runner.py` + full train); keep Run 004 as production unless deploy criteria pass.
3. Repeat weekly logbook sync on schedule; no application commits unless the owner authorises further freeze exceptions.
4. Do not share or publicly deploy the build.

---

## Cumulative status (as of 2 Aug 2026)

| Component | Status |
|-----------|--------|
| Development | **Frozen** at `d42700f` (17 Jul 2026); private/local only — owner-authorized hotfixes: Unity capture UX `ad63b36` (20 Jul), inference stem `76d5367` (25 Jul); Run 005 HPC tooling `f63ad27`/`30b7353` (30 Jul, training-only) — [`development-freeze.md`](development-freeze.md) |
| FastAPI backend + MySQL | Integrated prototype; auth/profile/admin/scan/Grad-CAM/live/media routes work. Hash exposure and log leakage fixed with 29/29 tests; live-session trust deferred |
| EfficientNet-B0 ML | **Run 004 production** (~96.94% test when ImageNet stem matches training); anatomical prior layer; **Run 005** parallel Optuna launcher ready — execution pending HPC credits |
| Localisation | **YOLO** (U-Net segmentation **cancelled**); **train_tight** production default; **full** experimental weights under device trial; complete lesions retrain postponed (zip partial) |
| Explainability | Grad-CAM + disk persistence; history replay and export |
| React web portal | **Try Scan on `/`** tokenless; `/scan`, admin/history/theme; web triage UI removed |
| Unity AR project | Live AR + static capture; soft lighting/distance reminder popup; focus gate disabled; shutter icon restore |
| Native iOS (SwiftUI) | Profile, encyclopedia, history/export work; release API config deferred |
| Final Report | Structure reorganized; **diagram set frozen** with PNG/SVG exports (23 Jul); focus on **Results & Discussion**; screening/AR title (supervisor meeting 21 Jul) |
| CI / docs | Backend contract CI passes; Run 000–004 eval JSON + Run 004 ROC/PR metrics archived; freeze + diagrams + logbook current through **2 Aug** |

For the full task backlog, see [`TODO-list.md`](TODO-list.md). For session resume, see [`handoff.md`](handoff.md). For training experiment details, see [`training-runs/README.md`](training-runs/README.md).

---

*Last updated: 2 Aug 2026 — Week 18 weekly sync (Run 005 parallel Optuna tooling, ROC/PR metrics archive, README accuracy)*