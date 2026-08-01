# AR-DermX Application TODO

This TODO list treats AR-DermX as a full application, not only an ML experiment. It is based on the current repository state: FastAPI + MySQL backend, React/Vite web portal, Unity AR Foundation iOS project, EfficientNet-B0 classifier pipeline, Docker Compose, Postman docs, and project rules.

**Development freeze (17 Jul 2026):** Feature and application development is frozen at commit `d42700f`. Open checklist items below remain valid backlog but are **deferred until unfreeze**. Canonical freeze notice: [`development-freeze.md`](development-freeze.md). Owner-authorized hotfixes during freeze: static AR reminder popup (20 Jul); inference EfficientNet stem alignment (25 Jul).

## Recent implementation progress

Rolling changelog for planners and supervisors. Maintain the longer supervisor narrative separately in [`supervisor-progress-report.md`](supervisor-progress-report.md).

### Weekly logbook sync — Week 18 (2 Aug 2026)

- **Repository state** — `main` at **`f70518b`**; post-freeze work limited to HPC training tooling, report evidence, gitignore hygiene, and documentation accuracy.
- **Week 18 highlights** — Run 005 4-GPU parallel Optuna launcher + startup hardening (30 Jul); Run 004 ROC/PR metrics JSON archived (29 Jul); root README accuracy + obsolete sample ERD removed (1 Aug).
- **Active workstream** — Final Report / Results & Discussion writing; Run 005 HPC execution pending credits; no new product features under freeze.

### Run 005 parallel Optuna launcher (30 Jul 2026)

- **Owner-authorized during freeze (training-only)** — `optuna_parallel_runner.py` splits 20 Optuna trials across 4 GPUs on Lumiere L40S nodes; shared SQLite study `run005_class07_focus`.
- **Startup hardening** — Absolute SQLite paths; launcher bootstraps study before worker spawn; worker crash exit codes logged.
- **Production unchanged** — API still deploys Run 004 weights until Run 005 meets deploy criteria in [`run-005-optuna-class07-focus.md`](training-runs/run-005-optuna-class07-focus.md).

### Run 004 ROC/PR metrics archive (29 Jul 2026)

- **Test-set curves** — `backend/logs/run004_test_roc_pr_metrics.json`: macro ROC-AUC ~0.998, macro AP ~0.990, per-class ROC/AP for Results & Discussion tables.

### Repository gitignore hygiene (28 Jul – 1 Aug 2026)

- **Local-only paths** — UAT tooling, Chapter 4 report generators, parallel Optuna worker logs, and other dissertation artifacts excluded from Git.

### Root README accuracy (1 Aug 2026)

- **Freeze scope** — Later `main` commits limited to docs, tooling, and owner-authorized fixes.
- **Live AR endpoint** — Corrected to `POST /scans/verify-raw` via native iOS URLSession.
- **Labels** — Aligned with `SKIN_CLASS_LABELS` in `classifier_constants.py`; removed obsolete `sample-erd.drawio`.

### Weekly logbook sync — Week 17 (26 Jul 2026)

- **Repository state** — `main` at **`76d5367`**; post-freeze work limited to report artifacts and owner-authorized fixes (capture UX, inference stem).
- **Week 17 highlights** — Final Report diagram freeze + PNG/SVG exports (23 Jul); Run 000–004 eval JSON archive + legacy merged evaluator (21 Jul); inference stem fix restores Run 004 metric parity (25 Jul).
- **Active workstream** — Final Report / Results & Discussion writing; no new product features under freeze.

### Inference EfficientNet stem alignment (25 Jul 2026)

- **Owner-authorized during freeze** — `SkinInferenceService` now builds EfficientNet-B0 with `weights="imagenet"` to match the training graph (ImageNet stem Rescaling layer).
- **Bug impact** — Prior `weights=None` construction loaded Run 004 weights but silently dropped test accuracy (~96.94% → ~93.36%).
- **Safety** — Refuses `weights=None` fallback; logs nested layer count warning when stem may be incomplete.

### Final Report diagram freeze and exports (23 Jul 2026)

- **Frozen set** — `docs/diagrams/01`–`11` `.drawio` sources aligned with frozen codebase; see [`diagrams/FROZEN.md`](diagrams/FROZEN.md).
- **Exports** — PNG (2×) and SVG under `docs/diagrams/Exports/` for Word insertion; deployment figure omits HPC.
- **Documentation** — [`diagrams/README.md`](diagrams/README.md) updated with caption table and re-export commands.

### Run 000–004 evaluation archive (21 Jul 2026)

- **Per-run JSON** — `backend/logs/eval_test_report_run000.json` through `run004.json`; Run 002 artifact renamed from generic `eval_test_report.json`.
- **Legacy evaluator** — `backend/scripts/evaluate_legacy_merged_runs.py` rebuilds capped merged split for Run 000/001 without using Run 004 triage `final_split`.
- **Training docs** — Run markdown files updated to reference renamed evaluation PDFs.

### Static capture lighting/distance reminder UX (20 Jul 2026)

- **Owner-authorized during freeze** — Hard lighting/distance Capture locks removed from Unity static AR capture for usability.
- **Reminder popup** — `CaptureConditionReminderPopup` shows Continue/Cancel when Capture is pressed under suboptimal lighting or distance; capture proceeds on Continue.
- **Focus gate disabled** — Laplacian focus reject before JPEG handoff removed; `CaptureImageQualityAssessor` kept in tree for optional re-enable.
- **Status labels** — Distance/lighting HUD text remains as soft tips only (non-blocking).
- **Requires** Unity iOS re-export before device verification.

### Weekly logbook sync — no post-freeze code changes (19 Jul 2026)

- **Repository state** — `main` unchanged since development freeze at **`d42700f`** (17 Jul); latest docs commit **`a696e04`** records the freeze notice only.
- **Weekly automation** — Refreshed supervisor logbook Week 15 (18–19 Jul), cumulative status, and docs index dates; no application README or behaviour updates required.
- **Active workstream** — Final Report / `report.md` writing continues under freeze scope; deferred backlog items remain until unfreeze.
- **Later note (20 Jul)** — Owner-authorized Unity capture UX hotfix landed after this sync; see entry above.

### Development freeze declared (17 Jul 2026)

- **Freeze point** — Application baseline locked at git commit **`d42700f`** on `main`.
- **Allowed** — Dissertation/report writing, documentation accuracy fixes that do not change code behaviour, private supervisor demos.
- **Not allowed without unfreeze** — New features, ML production swaps, architecture changes, shared/public deployment.
- **Constraints retained** — Sysadmin `123` for private/local only; live-session saves remain client-asserted prototype data.
- **Backlog** — Remaining cross-stack review items stay open but deferred; see [`development-freeze.md`](development-freeze.md).

### P0 admin privacy and log redaction (16 Jul 2026)

- **Admin response privacy** — Removed `encrypted_password` from `AdminUserDetail` and `/admin/users`; an API regression test proves neither schema field nor bcrypt value is serialized.
- **Secret-safe error logs** — `DailyErrorLogger` now recursively redacts Pydantic `input`, password/token/authorization/cookie/secret fields, Bearer credentials, and common unstructured secret formats while preserving safe diagnostics.
- **Live-session freeze limitation** — The client-asserted `/scans/live-session` record is explicitly documented as a prototype/demo record that is unsuitable for trusted clinical records until server-issued proof is implemented.
- **Accepted local-only constraint** — The project owner cancelled sysadmin password rotation and retained `123`; the frozen build must not be exposed to other users or a shared/public deployment with that password.
- **Verification** — Backend suite **29/29 passed**, including the new admin-response and log-redaction regressions.

### Home demo non-persistence hardening (16 Jul 2026)

- **Anonymous boundary** — `HomeScanDemo` now calls `api.verifyDemoScan(file)`, a dedicated method that accepts no token and cannot add an `Authorization` header, even when a user is signed in.
- **Authenticated flow preserved** — user-owned uploads on `/scan` still use `api.verifyScan(token, file)` and retain normal history persistence.
- **Regression coverage** — `npm test` runs two Node tests proving the demo request is tokenless and authenticated uploads still send Bearer auth.
- **Verification** — web tests **2/2 passed** and the Vite production build passed; the existing large JavaScript chunk warning remains.

### Web triage feature removal (16 Jul 2026)

- **Product decision** — Removed the web-only medical triage feature rather than leaving it hidden or partially available.
- **React** — Deleted `/triage`, mock patient data, patient queue/layout components, result triage badges/advice, encyclopedia triage notes, and the admin clinical-advice editor; removed triage-only styles and response mapping.
- **Figma** — Deleted frame `15 Triage` (`165:2`), removed the status badge from `12 Scan / Result`, and replaced the landing “Screening & triage” eyebrow with “AI skin screening.”
- **Scope boundary** — Backend response fields and the iOS/Unity FR-06 presentation remain unchanged; this decision removes the web interface only.

### Cross-stack code review and backlog correction (16 Jul 2026)

- **Review scope** — Backend/security/persistence/ML, React web, SwiftUI, Unity live scan, Docker, CI, and deployment structure reviewed. Canonical findings: [`cross-stack-review-2026-07-16.md`](cross-stack-review-2026-07-16.md).
- **Verification** — Backend **26/26 tests passed**; web production build passed with a large-chunk warning; web lint failed because ESLint is not installed; current Swift-only generic iOS build pulled Unity and failed on `il2cpp.a`.
- **P0 findings** — Remove password hashes from `/admin/users`; redact validation logs; stop trusting client-asserted live-session diagnoses; prevent authenticated home-demo samples from entering history. Hash exposure, log leakage, and demo history were resolved later on 16 Jul 2026; live-session trust remains open.
- **Status corrections** — Password reset delivery, consent separation, live-session integrity, decoded-image safety, and full-stack CI remain incomplete. Admin response privacy and error-log redaction were closed later on 16 Jul 2026.
- **No code fix in this entry** — The review itself was read-only; subsequent remediation status is tracked below.

### Scan abuse protection and secret hardening (16 Jul 2026)

- **Upload cap** — `BoundedUploadReader` + `ScanRequestProtectionMiddleware`; default **10 MiB** (`MAX_SCAN_UPLOAD_BYTES`); oversized multipart/raw → **413** before inference.
- **Rate limits** — process-local sliding window (default **60 s**): static verify **10**, Live AR poll **60**, live-session **10** per client IP; **429** + `Retry-After`.
- **Config** — knobs in root `.env.example`, `backend/.env.example`, and Compose `api` environment; documented in [`api-contract.md`](api-contract.md) and `backend/README.md`.
- **Tests** — contract + unit coverage for 413/429 (`test_scan_contract.py`, `test_request_body_limit.py`, `test_request_rate_limiter.py`).
- **Secrets** — required `SECRET_KEY` / `DATABASE_URL` / Compose MySQL passwords (no committed defaults); bootstrap sysadmin `123` retained for local workflow only.
- **Backlog** — rate-limiting / upload-limits checklist item marked done; Redis-backed limiter still needed before multi-worker deploy.

### Backend contract CI and Unity device QA (15 Jul 2026)

- **Unity device QA** — Re-export after the persistent disclaimer fix completed and verified on device.
- **Backend API contracts** — Added model-free FastAPI tests for registration, login, JWT-protected `/auth/me`, multipart/raw scan verification, live-poll persistence rules, response aliases, and live-session validation.
- **CI** — Added `.github/workflows/backend-contract-tests.yml` with an in-memory SQLite contract-test database and lightweight `backend/requirements-ci.txt` dependency set.
- **Secret hardening** — Removed committed JWT and MySQL password fallbacks; backend and Compose now require ignored environment values. Bootstrap sysadmin password `123` intentionally retained for the current local workflow.
- **YOLO scheduling** — Complete-dataset retraining and further detector phone tuning postponed until further notice.
- **Gallery alignment** — Static AR gallery button shares torch row / safe-area layout.

### YOLO full retrain, device trial, handoff docs, and Try Scan restore (15 Jul 2026)

- **HPC full retrain** — YOLOv8n 40 ep on partial lesions data (`runs/detect/full/weights/best.pt`); lesions test **88.7%** detection, mAP50 **0.87**; AR-DermX healthy FP **12.5%** @ conf 0.10 (vs pilot ~97.5%).
- **Device trial** — `backend/.env` override points Live AR at `full/best.pt` @ conf **0.15**; production code default remains `train_tight`.
- **Complete dataset retrain** — documented in `run_full.sh` + [`handoff.md`](handoff.md); current lesions zip partial (~3,722 train images).
- **Model lifecycle** — `ModelLifecycleService` + `GET /api/v1/health/ready` (classifier + YOLO readiness).
- **Unity disclaimer** — persistent above safe area on static + Live AR; re-export and device QA completed.
- **Web landing** — **Try Scan** (`HomeScanDemo` / `#try-scan`) restored on `/`; web UI is source of truth over Figma-only trims.
- **Docs** — [`handoff.md`](handoff.md), [`report.md`](report.md) Section 1 (tech stack + progress for proposal comparison); logbook Week 13.

### Mobile Figma freeze (15 Jul 2026)

- **Frozen** — `03 Mobile iOS UI (FROZEN)` (`98:13`): M01–M13 editable rebuild + prototype links; all layers locked.
- **Removed** — Retired Figma pages `01 Mobile draft`, `02 screenshot source`, `04 QA side-by-side` after sign-off.
- **Docs** — [`figma_instructions/figma-instructions.md`](figma_instructions/figma-instructions.md), [`figma_instructions/figma-mobile-ui-plan.md`](figma_instructions/figma-mobile-ui-plan.md), [`figma_instructions/figma-mobile-qa.md`](figma_instructions/figma-mobile-qa.md), [`figma_instructions/figma-handoff.md`](figma_instructions/figma-handoff.md) updated.

### Admin privacy, home demo trim, and P0 contract closure (13 Jul 2026)

- **`disease_info` seed** — `seed_disease_info` upserts all 10 Run 004 rows (insert missing; refresh name/description/clinical_advice).
- **Admin Disease Info** — `GET/PATCH /admin/diseases`; dashboard edits DB-backed rows.
- **Admin Users privacy** — `/admin/users` returns `scan_count` only (no per-user diagnoses, confidence, image paths, or password hashes). The hash exposure found during the 16 Jul review was subsequently removed and regression tested.
- **Clinical disclaimers** — history detail panel, home sample demo intro, iOS `ScanResultView` banner above diagnosis.
- **P0 docs** — [`api-contract.md`](api-contract.md); `connectivity-testing.md` corrected for email/`user_id` login; verify public + optional persist documented.
- **Home demo** — three sample cards (`sample_scan_10(P).png`, `sample_scan_03(AC).png`, `sample_scan_13(FR).png`); atopic sample removed.

### P1 Design System in Figma (13 Jul 2026)

- **Tokens** — Figma collection `AR-DermX / Clinical` (colors, spacing, radius) mapped to Tailwind in [`figma_instructions/figma-handoff.md`](figma_instructions/figma-handoff.md).
- **Components** — page `01 Design System`: Primary/Secondary buttons, Input, Screening + Low-confidence alerts, Panel, Metric, Confidence result.
- **Web screens** — added `10 Reset password`, `11 Scan / Upload`, `12 Scan / Result`; cover route map updated.
- **Handoff** — breakpoints, iOS safe areas, empty/loading/error states, accessibility notes.

### Web Figma theme, home demo samples, Unity live-save, and mobile UI polish (12 Jul 2026)

- **Web clinical theme** — `frontend-web` aligned to Figma palette: primary `#4274D9`, deep navy `#0A2947`, light clinical backgrounds, white cards; tokens in `tailwind.config.js` + `index.css`.
- **Home demo samples** — `HomeScanDemo` equal-height cards; three bundled samples: psoriasis `sample_scan_10(P).png`, acne `sample_scan_03(AC).png`, fungal ringworm `sample_scan_13(FR).png` under `public/samples/`.
- **Shared scan icons** — White `flashlight.png` and `gallery.png` in `frontend-web/src/design/` and Unity `Resources/`; Figma M09/M10 torch and M10 gallery buttons updated.
- **Unity M08 mode menu** — Vertical pill layout (Figma M08): AR Live Scan primary, AR Capturing secondary, Cancel below.
- **Stop & Save reliability** — `POST /scans/live-session` routed through native iOS URLSession (mirrors verify bridge); 30 s watchdog; save status surfaced before returning to mode menu.
- **Live scan disclaimer** — Same screening disclaimer footer as static capture on live AR guidance UI.
- **Live scan button layout** — Torch/cancel spread for M09; Stop & Save pill label and tap target fixed.

### Scan media persistence, history replay, and export (10 Jul 2026)

- **Grad-CAM disk persistence** — `ScanPersistenceService` stores original JPEGs and Grad-CAM overlays on authenticated static verify; paths linked via `scan_records` + `visualization_records`.
- **Media API** — `GET /api/v1/me/scans/{id}/original` and `/gradcam` (JWT, ownership check); list/detail include `has_original_image` and `has_gradcam`.
- **Web history replay** — `UserScanDetailPanel` loads saved media; `ScanResultExportActions` + `scanReportExport.js` export PDF/PNG reports.
- **iOS history replay + export** — `ScanHistoryView` detail fetches media; `ScanReportExporter` + `ScanResultExportBar` share PDF via `ShareSheet`.
- **Home demo polish** — `HomeScanDemo.jsx` layout refinements on `/` (`#try-scan`).

### Consent, quality gate, and triage (10 Jul 2026)

- **FR-02 Consent** — Terms/Privacy pages (`/terms`, `/privacy`); register checkbox; iOS `ConsentView` + `ConsentStore` before first AR/gallery scan; web `ScanConsentGate` before `/scan` upload.
- **FR-04 Pre-processing** — Unity static Capture stays enabled; suboptimal lighting/distance shows a Continue/Cancel reminder popup (20 Jul 2026); Unity Laplacian focus gate disabled; backend `ImageQualityService` still rejects blurry/dark web uploads (422).
- **FR-06 Triage** — `TriageService` maps disease codes to red/orange/green + `clinical_advice`; fields on `ScanVerifyResponse`; iOS displays `TriageStatusBadge` and advice. The web presentation was removed by product decision on 16 Jul 2026.
- **FR-07 / FR-09** — cancelled by product decision (Find Doctor, 3D inspection).

### Profile + encyclopedia search (9 Jul 2026)

- **Profile (FR-13)** — `users.display_name` / `age` / `sex` / `phone` / `city`; `PATCH /api/v1/me/profile`; `MeResponse` extended; iOS Settings editor (keyboard dismiss on save, Done toolbar) + Home greeting; web account Profile form.
- **Encyclopedia search (FR-12)** — client-side filter on web (`filterEncyclopediaEntries`) and iOS (`.searchable` on `DiseaseInfoView`); offline on iOS.
- **Find Doctor (FR-07)** — deferred pending instruction (Phase 3).

### Web home demo, raw-model uploads, iOS prior flag (8 Jul 2026)

- **Home sample demo** — `HomeScanDemo` on `/` (`#try-scan`): three bundled sample images, no login; originally used `api.verifyScan()` without `body_part`, and now uses tokenless `api.verifyDemoScan()` so signed-in sessions also remain non-persistent.
- **Web `/scan`** — protected upload uses **raw model only** (no body-part picker); inference without history persistence unless backend contract extended.
- **iOS anatomical prior** — `ScanFeatureFlags.isBodyPartSelectionEnabled = false`; `BodyPartSelectionView` retained for re-enable.

### Live AR two-stage pipeline and UX clarity (7 Jul 2026)

- **YOLO localizes, EfficientNet classifies** — Live verify (`live_poll=true`) now uses YOLO only for box geometry; `detections[].label` and `confidence (%)` come from **EfficientNet-B0 on each YOLO crop** (`ScanVerificationService._run_live_detections`). Status line shows **full-frame** raw classifier; overlay shows **in-box** classifier.
- **Unity live AR labels** — Status: `Full image: {label} {n}%`; box: `In box: {label} {n}%`; confidence shown as percent (not 0–1 fraction).
- **Web scan upload** — Protected route `/scan` in `frontend-web`: multipart `POST /scans/verify`, Grad-CAM display, top-3 alternatives, low-confidence warning; `api.verifyScan()` + `ScanUploadPage.jsx`.
- **P1 execution focus** — Contract drift (P0) deferred; next sprint targets Grad-CAM/`visualization_records` persistence, `disease_info` seed (10 classes), lifespan model preload, and iOS history replay.

### Final-report diagrams (6 Jul 2026)

- Added draw.io sources under [`diagrams/`](diagrams/) for dissertation: use case, component, deployment, ERD, backend/mobile class, static + live AR sequence, activity, state machine, ML pipeline.
- Word export guide and suggested figure captions in [`diagrams/README.md`](diagrams/README.md).

### YOLO tight model deployed, logbook Week 9, and Figma doc refresh (5 Jul 2026)

- **YOLO production weights** — Default live-detection model is `runs/detect/train_tight/weights/best.pt` (Grad-CAM pseudo-label tight train on HPC); override via `YOLO_WEIGHTS_PATH` for Roboflow or other Ultralytics exports.
- **Smoke test** — `backend/scripts/yolo_live_smoke_test.py` validates direct YOLO inference and optional live verify HTTP path.
- **Supervisor logbook** — Week 9 (29 Jun–5 Jul) added to [`supervisor-progress-report.md`](supervisor-progress-report.md); cumulative status through 5 Jul.
- **Figma canonical file** — [`figma_instructions/figma-instructions.md`](figma_instructions/figma-instructions.md) points to AR-DermX Web UI Prototype (`j7UsoTFS7GbEXI0r7H8bLO`); web-first screen map for routes `/` through `/admin`.

### Live AR YOLO overlay, native verify bridge, batch gallery upload, and iOS UI refresh (29 Jun–4 Jul 2026)

- **Live AR reliability** — `POST /api/v1/scans/verify-raw` accepts raw JPEG body; native iOS **URLSession** bridge (`UnityLiveVerifyService`, `NativeLiveVerifyBridge`) replaces UnityWebRequest for live polls; verify watchdog timeout and forced abort on hung requests; `X-Live-Scan-Poll` header skips persistence on live polls.
- **YOLO detection overlay** — Backend `YoloDetectionService` (Ultralytics) returns normalized `detections[]` on live verify when enabled; default weights `runs/detect/train_tight/weights/best.pt`; Unity **`LiveDetectionOverlay`** renders server boxes/labels; oversized pseudo-label boxes clamped for display (65% max side, 42% max area).
- **Grad-CAM → YOLO pseudo-label pipeline** — `gradcam_bbox.py` + `pseudo_label_yolo.py` for detection training data; HPC runs (`yolo_pseudo`, `train_tight`); production weights committed under `runs/detect/train_tight/weights/best.pt`.
- **iOS batch gallery upload** — Select up to **100 images** from photo library; concurrent uploads with `BatchUploadProgressView` + `BatchScanResultsView`; body-part priors apply per image.
- **iOS clinical card UI** — Removed Metal fluid backdrop; layered **`ClinicalCard`** surfaces aligned with Figma mobile designs (`DESIGN.md`).
- **Run 005 Optuna** — Local GPU tuning (batch 32) for class **07** recall focus.
- **Docs automation** — [`automation/weekly-docs-logbook-automation.md`](automation/weekly-docs-logbook-automation.md) for scheduled Sunday logbook sync.

### Unity integration, AR distance guidance, scan history, and Live AR Scan (9–25 Jun 2026)

- **Live AR Scan (Unity)** — Mode menu (`ARModeSelector`, Figma M08 pill layout); **shared `ScanGuidanceUI`** for live + static (distance, lighting, torch, gallery, targeting frame, disclaimer); 2 s raw-model polling (`ARLiveScanManager` + `LiveCpuImageEncoder`); centre **Stop & Save** with native **live-session** save bridge; gallery hidden in live mode. Runtime bootstrap: `LiveScanSceneBootstrap`, `LiveModeOverlayGate`, `ScanSceneUiLookup`. See [`mobile-ios/UnityProject/Assets/AR-DermX/LIVE_SCAN.md`](../mobile-ios/UnityProject/Assets/AR-DermX/LIVE_SCAN.md).
- **Swift ↔ Unity live networking** — `ConfigureLiveScanNetwork` + `ApplyStoredLiveScanNetworkConfig()` (JWT + LAN API URL applied after scene load). Static capture still returns JPEG to Swift for body-part upload.
- **Backend live session save** — `POST /api/v1/scans/live-session` persists best live frame with `scan_mode=live_ar`; static verify saves use `scan_mode=static_capture`.
- **Device QA fixes** — Static capture button input (overlay gate + inactive UI lookup); gallery picker presenter from Unity view controller; JSON parser uses `raw_predicted_label` / `raw confidence (%)`.

- **Unity build pipeline** — `build-unity-framework.sh` warns when C# scripts are newer than the last iOS export; codesign recovery and IL2CPP verification; `prepare-unity-integration.sh` connection fixes.
- **AR distance guidance** — New `SkinDistanceEstimator` (environment depth + throttled centre raycast fallback) and `ArScreenCoordinateMapper`; plausible range 3–80 cm; fixes bogus readings (e.g. 40297 cm) from stale exports or bad coordinate mapping.
- **iOS scan history detail** — `ScanHistoryView` rows open `UserScanDetailView` (disease name, confidence, scan ID, code, screening disclaimer). Saved scan media replay pending backend path exposure.

### Anatomical prior filtering + Grad-CAM explainability (June 2026 — flagship triage feature)

- **Anatomical prior filtering (Approach 1)** — Bayesian body-zone priors on Run 004 softmax **without retraining**. User selects body part after AR capture; backend applies soft multipliers in `anatomical_priors.py` and returns adjusted top label, raw label, top-3, and `low_confidence` flag (45% threshold). See [`anatomical-prior-filtering.md`](anatomical-prior-filtering.md).
- **Grad-CAM** — Real saliency maps from EfficientNet-B0 `top_activation` + pre-softmax logits; `gradcam_image_base64` JPEG overlay in API; iOS shows original + Grad-CAM in `ScanResultView`.
- **Scan verify API** — `body_part` form field; response fields: `anatomical_prior_applied`, `raw_predicted_label`, `top_predictions`, `low_confidence`, `gradcam_image_base64`.
- **Persistence** — `scan_records.body_part` column (nullable); startup column-ensure in `init_db.py`.
- **iOS** — `BodyPartSelectionView` post-capture grid; multipart `body_part` upload; result UI with top-3 “Other possibilities” and low-confidence warning; fixed `gradcam_image_base64` JSON decoding under `convertFromSnakeCase`.
- **Disease encyclopedia** — 10 Run 004 classes with WHO/NIH source links (web `diseaseEncyclopedia.js`; iOS merged into `DiseaseInfoView.swift`).

### ML training and inference (Run 004 — production)

- **Run 004 complete** (2026-06-06): 10 triage-aligned raw-folder classes, uncapped data, seed **1337**, fixed hparams (no Optuna). Val **96.77%** / test **~96.94%** macro F1 **~96.70%**. Weakest class: **07** Psoriasis/Lichen test recall **82.95%**. See [`training-runs/run-004-seeded-optuna-all-images.md`](training-runs/run-004-seeded-optuna-all-images.md).
- **Run 005 planned**: focused 20-trial Optuna to lift class **07** recall without regressing melanoma (10). See [`training-runs/run-005-optuna-class07-focus.md`](training-runs/run-005-optuna-class07-focus.md).
- **API default weights**: `run004.weights.h5` via `H5_WEIGHTS_FILE` / `Settings.h5_weights_file`; optional override from local `backend/models/training_run_manifest.json` (gitignored).
- **10-class layout** in `classifier_constants.py` matches Run 004 training folders (Healthy + nine condition groups).
- **Reproducibility**: `TrainingSeedManager`, `--seed`, `--deterministic-ops`, run-scoped artifacts (`--run-id`), `training_run_manifest.json` + `active_training_hparams.json` written after successful training (local only).
- **Repo hygiene**: `backend/models/*` and `backend/logs/*.pdf` gitignored; `backend/models/.gitkeep` tracked; duplicate XcodeGen `ARDermX N.xcodeproj` trees removed from Git.

### Frontend web (`frontend-web`)

- **Figma-aligned theme** — Primary `#4274D9`, navy `#0A2947`, light clinical page backgrounds, white cards; `tailwind.config.js` + `index.css` component classes (`btn-accent`, `site-header-dark`, `figma-panel`).
- **`MarketingShell`**: light clinical gradient backdrop (replaces prior WebGL fluid shell on marketing routes).
- Landing with **sample scan demo** (`HomeScanDemo`, `#try-scan`) — three equal-height sample cards; login, register, forgot/reset password, account (profile + history), disease encyclopedia with **search**, admin dashboard (sysadmin user roster, HK timestamps).
- **Scan upload (`/scan`)** — consent gate, multipart verify, quality check, raw model only, Grad-CAM overlay, top-3 list, low-confidence banner, PDF/PNG export. Web triage badges/advice were removed by product decision on 16 Jul 2026.
- **Account history** — `UserScanDetailPanel` replays saved original + Grad-CAM; export actions on result and history views.
- LAN-friendly API host resolution for mobile QA.

### Backend (recent)

- Registration stores **chosen username**, **register_date**, and **last_login_date** on auth.
- **Profile** — optional `display_name`, `age`, `sex`, `phone`, `city` on `users`; `GET /auth/me` and `PATCH /me/profile`.
- CORS + LAN regex for Vite / device testing; admin user list normalizes MySQL `DATETIME` to UTC; web admin displays **Asia/Hong_Kong**.
- Scan verify: EfficientNet-B0, 10-class softmax, anatomical prior filtering (optional), real Grad-CAM overlays, top-3 predictions, low-confidence triage flag.
- Live AR: two-stage `detections[]` (YOLO box + EfficientNet crop classify); session save via `POST /api/v1/scans/live-session` (JWT, `scan_mode=live_ar`).
- **Triage** — `TriageService` returns `triage_level` (`red`/`orange`/`green`) and `clinical_advice` on verify responses.
- **Image quality** — `ImageQualityService` rejects blurry or dark web uploads (422); Unity static Capture uses soft lighting/distance reminder popup only (`CaptureConditionReminderPopup`); Laplacian focus gate disabled.
- **Scan media** — `GET /me/scans/{id}/original|gradcam`; `has_original_image` / `has_gradcam` on list responses.

### Mobile iOS (`mobile-ios/NativeApp` + `UnityProject`)

- **Hybrid architecture live**: Swift/SwiftUI host; Unity embedded as library for AR capture only; Swift owns JWT + `POST /api/v1/scans/verify` (raw model when `ScanFeatureFlags.isBodyPartSelectionEnabled` is false).
- **Profile** — Settings editor for display name, age, sex, phone, city; keyboard dismiss on save.
- **Encyclopedia** — offline bundled `DiseaseInfoView` with search.
- **Scan result UX**: Grad-CAM explainability image, top-3 alternatives, low-confidence professional-review banner; body-part picker optional via feature flag.
- **Scan history**: list from `/me/scans` with drill-down **`UserScanDetailView`**; **`scan_mode`** label (Live AR Scan vs Photo Capture).
- **Unity bridge**: `UnityBridgeFactory`, `UnityFrameworkBridge`, `UnityRuntimeController`, `UnityScanHostConfig`, Obj-C/Swift native bridge; conditional **`UnityFramework`** Pod when `../Builds/iOS` exists.
- **Unity AR module**: `SkinCaptureController`, `ARModeSelector`, `ARLiveScanManager`, `LiveNetworkManager`, `NativeCaptureBridge`, `SkinScanScene`, iOS plugin `ARDermXNativeBridge.mm`; integration guide [`mobile-ios-unity-integration.md`](mobile-ios-unity-integration.md).
- **Xcode workflow**: `project.yml` / `project.unity.yml` + XcodeGen; **`prepare-unity-integration.sh`**; schemes **ARDermX** (Swift-only) and **ARDermX-Unity** (embedded Unity). Generated `.xcodeproj` not committed (duplicate numbered projects untracked).
- **Fixes**: Unity AR Mobile black-screen (extra standalone camera / XR Origin wiring); Xcode build and backend LAN URL configuration documented.

## Current Requirements Snapshot

- Public-facing triage and screening app for skin disease detection, with clear non-diagnostic messaging.
- **Classifier output (Run 004):** 10 triage labels — Healthy, Atopic Dermatitis, Acne and Rosacea, Fungal Ringworm, Bacterial Cellulitis, Herpes/HPV/STDs, Psoriasis/Lichen group, Scabies/Lyme/infestations, Urticaria (Hives), Melanoma/skin cancer/nevi/moles. Maps to the original product scope (acne, eczema/atopic, bacterial, fungal, HPV, psoriasis, melanoma, etc.) at triage granularity.
- Backend must keep strict separation between routers, schemas, models, core, and services.
- Authentication must use stateless JWTs, bcrypt password hashing, and role checks for sysadmin access.
- Database access must use SQLAlchemy ORM with MySQL. Large images and generated heatmaps must be stored as file paths, not binary database blobs.
- Classification must use EfficientNet-B0 with 224x224 preprocessing and **`run004.weights.h5`** (or manifest-selected checkpoint under `backend/models/`).
- Inference must load the model once at application startup and return Grad-CAM output.
- Segmentation should use U-Net where lesion masking is required.
- Unity client must use AR Foundation / ARKit, UnityWebRequest, JSON serialization, and depth or distance logic for camera-to-skin guidance.
- Diagrams and Figma files should be treated as maintained application artifacts, not one-off visuals.

## P0: Stabilize App Contracts

- [x] Decide the canonical scan response confidence scale. User-facing APIs use **0–100** (`confidence (%)` on verify; `confidence_score` on `/me/scans` and admin). DB `scan_records.confidence_score` remains **0–1** (÷100 on persist, ×100 on read).
- [x] Align `docs/image-verification-instruction.md` with the live scan endpoint (0–100 `confidence (%)`, Run 004 labels, local weights setup).
- [x] Align `docs/connectivity-testing.md` with the live auth API. Login accepts exactly one of `email` or `user_id`; see [`api-contract.md`](api-contract.md).
- [x] Document anatomical prior filtering and scan verify extended contract — [`anatomical-prior-filtering.md`](anatomical-prior-filtering.md), [`image-verification-instruction.md`](image-verification-instruction.md).
- [x] Decide whether `POST /api/v1/scans/verify` is public or authenticated. **Public** with optional JWT; persist only when JWT present and `X-Live-Scan-Poll` absent — documented in [`api-contract.md`](api-contract.md).
- [x] Add one source of truth for API contracts because Swagger and ReDoc are disabled in `backend/main.py` — [`api-contract.md`](api-contract.md).
- [x] Remove committed `SECRET_KEY` and Compose database password defaults; require strong ignored environment values.
- [ ] Replace the bootstrap sysadmin password `123` before any shared deployment. Rotation was cancelled and `123` intentionally retained for the frozen local workflow by project-owner instruction (16 Jul 2026); this build must remain private/local.
- [x] Remove `encrypted_password` / bcrypt hashes from the `/admin/users` response schema and add a regression test (16 Jul 2026).
- [x] Redact passwords, reset tokens, authorization data, cookies/secrets, and Pydantic `input` values from validation/error logs (16 Jul 2026).
- [ ] Replace client-asserted `/scans/live-session` label/confidence persistence with a server-issued or signed inference/session result. Until then, records are prototype/demo-only and unsuitable for trusted clinical records.
- [x] Ensure `HomeScanDemo` never sends an authenticated token or persists bundled samples to user history (`api.verifyDemoScan`, 16 Jul 2026).

## P1: Backend Application Work

- [x] Persist authenticated scan verifications into `scan_records` (image path, disease code, confidence, `body_part`).
- [x] Profile fields `display_name` / `age` / `sex` / `phone` / `city` on `users` + `PATCH /api/v1/me/profile` (FR-13).
- [x] Seed `disease_info` with all **10** Run 004 disease categories and user-facing clinical advice (upsert on startup in `disease_seed.py`).
- [ ] Replace `Base.metadata.create_all()` startup schema creation with Alembic migrations for application environments.
- [x] Move scan service initialization into the FastAPI lifespan so model loading is explicit and testable (`ModelLifecycleService` owns shared classifier/YOLO preload and router injection).
- [x] Add API endpoints for admin scan records, users, and disease metadata, or remove placeholder sections from the admin dashboard until implemented. (`GET/PATCH /admin/diseases`; users show `scan_count` only for privacy).
- [x] Add rate limiting and upload limits for image verification (configurable streaming cap; separate static/live/live-session per-IP windows; HTTP 413/429 + `Retry-After`).
- [x] Add `body_part` to scan records for anatomical-context audit.
- [ ] Add structured audit fields to scan records: `created_at`, model version, preprocessing version, raw vs adjusted labels, and client source.
- [x] Add YOLO detection to live verify response (`detections[]`) with optional Ultralytics weights preload.
- [ ] Add consistent error response schemas for auth, validation, scan upload, and ML failures.
- [ ] Make original/Grad-CAM file writes transactional with DB persistence and clean staged files on rollback.
- [ ] Treat an invalid supplied bearer token as HTTP 401 instead of silently downgrading optional auth to anonymous.
- [ ] Add pagination to `/me/scans` and `/admin/users` before data volume grows.

## P1: ML Inference And Explainability

- [x] Wire real Grad-CAM generation in `GradCamGenerator` (EfficientNet `top_activation`, pre-softmax logits, 224×224 resize).
- [x] Document Grad-CAM target layer beside EfficientNet-B0 — `GRADCAM_LAYER_NAME` in `classifier_constants.py`; see [`anatomical-prior-filtering.md`](anatomical-prior-filtering.md).
- [x] Implement anatomical prior filtering (Approach 1) — `anatomical_priors.py`, `body_part` on verify endpoint, no weight changes.
- [ ] Calibrate body-zone prior multipliers from production scan logs (`raw_predicted_label` vs adjusted).
- [x] Live AR two-stage detection — YOLO box geometry + EfficientNet crop classification in `detections[]` (Jul 2026).
- [ ] **Postponed until further notice:** Tune YOLO display clamp thresholds from field QA; optional multi-region overlay when multiple boxes are returned.
- [x] Persist Grad-CAM JPEG paths to `visualization_records` (disk paths only in MySQL).
- [ ] Verify that inference architecture exactly matches training architecture, including Optuna hyperparameters and layer names. Run 004 uses fixed hparams in `training_scripts/hparams/run_004_triage10_hparams.json`; copy to `backend/models/active_training_hparams.json` locally when deploying.
- [x] Add a startup health indicator for model readiness and weights path, without exposing sensitive filesystem details in production (`GET /health/ready` returns sanitized artifact basenames).
- [ ] Add automated evaluation output checks for `evaluate_test_split.py`, including class order validation and JSON report generation.
- [ ] Define minimum acceptance metrics by class, especially for clinically sensitive categories such as Melanoma. Run 004 test recall: class **10** 99.35%, class **07** 82.95% (priority for Run 005).
- [ ] Add U-Net segmentation planning and implementation if lesion localization is required before Grad-CAM overlays.
- [x] Version model artifacts: run-scoped weights (`run004.weights.h5`), hparams JSON, manifest, training data split docs under `docs/training-runs/`.

## P1: Frontend Web Portal

- [x] Add a scan upload flow or explicitly make the web portal account-only. Protected `/scan` route with multipart `api.verifyScan()`, raw model + Grad-CAM + top-3 result UI (`ScanUploadPage.jsx`).
- [x] Home page sample scan demo without login (`HomeScanDemo`, `#try-scan`; equal-height cards, updated sample library Jul 2026).
- [x] Profile edit on account page (`PATCH /me/profile`: name, age, sex, phone, city).
- [x] Encyclopedia search filter on disease info page.
- [x] Update account history to match the backend confidence contract (web + iOS treat `confidence_score` as 0–100).
- [x] Complete admin dashboard sections for users, and disease info; current navigation includes placeholders.
- [x] Add user-facing clinical disclaimers around screening results and confidence values.
- [ ] Improve auth token storage strategy. Current localStorage use is simple but raises XSS exposure risk.
- [ ] Add frontend tests for protected routes, admin route gating, login/register/reset flows, and API error handling.
- [ ] Separate Terms/Privacy acceptance from explicit scan image processing/storage consent; do not set scan consent during registration.
- [x] Keep signed-in home demo execution anonymous/non-persistent and add regression coverage proving the demo omits authorization while authenticated uploads retain it (16 Jul 2026).
- [ ] Add ESLint and a valid lint configuration; `npm run lint` currently exits 127.
- [ ] Code-split PDF/export and dashboard dependencies; current production build emits a ~630 kB chunk warning.

## P1: Mobile iOS — Native Swift Host (`mobile-ios/NativeApp`)

- [x] Generate the local `.xcodeproj` via XcodeGen (`project.yml` / `project.unity.yml`); iOS 15 deployment target; Info.plist keys in spec. Duplicate numbered `.xcodeproj` folders are gitignored — regenerate on each machine.
- [x] Wire `ScanCoordinator` against `UnityBridgeFactory` (`UnityFrameworkBridge` when Unity export present, else `NoOpUnityBridge`).
- [x] Post-capture **body-part selection** and multipart upload with anatomical prior metadata (static capture path).
- [x] Scan result UI: Grad-CAM overlay, top-3 alternatives, low-confidence warning, body-area metadata row.
- [x] **Live AR Scan** mode in Unity with JWT/API config from Swift; history shows live vs static `scan_mode`.
- [x] **Gallery batch upload** — up to 100 images with progress UI and aggregated results (`BatchScanResultsView`).
- [x] Profile editor in Settings (display name, age, sex, phone, city; keyboard dismiss on save); Home greeting uses `displayName` when set.
- [x] Encyclopedia search via `.searchable` on `DiseaseInfoView` (offline bundled data).
- [ ] Add Camera / `AVFoundation` permission prompt copy and graceful denial UX.
- [x] Persist authenticated scan history via `POST /scans/verify` (JWT) and `POST /scans/live-session`; Grad-CAM saved to `visualization_records` and served via `/me/scans/{id}/original|gradcam`.
- [x] Scan history list with **detail view** for past result metadata + media replay/export (`UserScanDetailView`, web `UserScanDetailPanel`).
- [ ] Add unit tests for `APIClient` using `URLProtocol` stubs, and SwiftUI snapshot tests for Login / Home / History.
- [ ] Add an in-app build/version footer in Settings that reads `CFBundleShortVersionString` and the API base URL.
- [ ] Add structured logging (e.g. `OSLog`) for auth, network, and scan-flow events.
- [ ] Repair XcodeGen scheme separation: `ARDermX` must build without Unity; only `ARDermX-Unity` should link the prebuilt framework.
- [ ] Remove the hard-coded LAN API address from release configuration and fail release builds that do not provide an HTTPS endpoint.

## P1: Mobile iOS — Unity AR Capture Module (`mobile-ios/UnityProject`)

- [x] Build AR-DermX-specific Unity scripts (`SkinCaptureController`, `NativeCaptureBridge`, `SwiftBridgeHost`, live-scan managers, iOS plugin). Removed reliance on starter Mobile AR template assets.
- [x] **Live AR Scan** — mode menu, shared guidance UI, 2 s verify polling, live-session save (`LIVE_SCAN.md`).
- [x] **Live AR YOLO overlay** — YOLO box + EfficientNet crop label in `detections[]`; `LiveDetectionOverlay` renders boxes on device.
- [x] **Live AR dual readout UX** — status line shows full-image classifier; overlay shows in-box classifier (`Full image` / `In box` labels).
- [x] **Native iOS live verify bridge** — URLSession path for `/scans/verify-raw` (bypasses UnityWebRequest stalls).
- [x] Export path and Podfile hook documented; `UnityFramework` links automatically when `mobile-ios/Builds/iOS/` exists. Local export required (~2 GB, gitignored).
- [ ] Add an `ARStateManager` singleton (optional refactor; capture state currently in `SkinCaptureController` + `ScanSceneBootstrap`).
- [x] ARKit raycast-based **camera-to-skin distance guidance** in `SkinCaptureController` via **`SkinDistanceEstimator`** (depth + raycast fallback, 3–80 cm band aligned with `UnityCaptureGuidance`).
- [x] **Flashlight (torch) toggle** and **lighting score** gating in `SkinCaptureController`.
- [x] Hand captured JPEG back to Swift via native bridge; **static** networking in Swift (`POST /api/v1/scans/verify` + `body_part`). **Live** verify from Unity (`LiveNetworkManager`).
- [x] Display low-confidence “not a diagnosis” warning and Grad-CAM explainability in Swift result view.
- [x] Display a persistent non-diagnostic screening disclaimer on both Unity static capture and Live AR screens; reuse the scene panel, keep it above the iPhone safe area, and disable its raycasts.
- [ ] Avoid expensive `GetComponent` or object lookup calls inside `Update()` loops.
- [ ] Add an iOS device testing checklist for camera permissions, network failures, AR session reset, poor lighting, **live AR verify polling**, and gallery picker.
- [ ] Cancel or drain the independently started in-flight verify request before Stop & Save chooses and clears the best session result.
- [ ] Replace regex-based live response parsing with a typed JSON parser and contract tests.

## P1: Diagrams And Figma

- [x] Create a system architecture diagram showing React web, Unity iOS, FastAPI, MySQL, model artifacts, file storage, and external deployment boundaries — [`diagrams/02-component.drawio`](diagrams/02-component.drawio).
- [x] Create an API request-flow diagram for registration, login, scan upload, inference, Grad-CAM generation, scan persistence, and history retrieval — [`diagrams/07-sequence-static-scan.drawio`](diagrams/07-sequence-static-scan.drawio), [`diagrams/08-sequence-live-ar.drawio`](diagrams/08-sequence-live-ar.drawio).
- [x] Create a database ERD for users, password reset tokens, disease info, scan records, and visualization records — [`diagrams/04-erd.drawio`](diagrams/04-erd.drawio).
- [x] Create an ML pipeline diagram showing raw dataset, filtering, train/validation/test split, EfficientNet-B0 training, Optuna tuning, evaluation, weights export, and inference loading — [`diagrams/11-ml-pipeline.drawio`](diagrams/11-ml-pipeline.drawio).
- [x] Create a Unity AR capture flow diagram showing permissions, AR session startup, distance guidance, capture, upload, loading state, and result overlay — [`diagrams/09-activity-scan-journey.drawio`](diagrams/09-activity-scan-journey.drawio), [`diagrams/10-state-scan-coordinator.drawio`](diagrams/10-state-scan-coordinator.drawio).
- [x] Create or update Figma screens for public landing, registration, login, password reset, user account/history, scan upload/result, admin dashboard, and mobile AR result state. (Web frames 00–12 + Design System; mobile M01–M13 frozen on `03 Mobile iOS UI (FROZEN)` per [`figma_instructions/figma-mobile-ui-plan.md`](figma_instructions/figma-mobile-ui-plan.md) — missing splash/result/batch still noted there.)
- [x] Create Figma components for shared buttons, cards, form fields, alerts, navigation, metric cards, chart containers, and result/confidence displays. (Page `01 Design System`.)
- [x] Define Figma design tokens for colors, typography, spacing, radius, and clinical warning states, then map them to `frontend-web` Tailwind tokens and Unity UI styling. ([`figma_instructions/figma-handoff.md`](figma_instructions/figma-handoff.md).)
- [x] Add Figma handoff notes for responsive web breakpoints, iOS safe areas, accessibility states, empty states, error states, and loading states — [`figma_instructions/figma-handoff.md`](figma_instructions/figma-handoff.md).
- [x] Keep diagrams in version-controlled docs format where practical, and link to Figma source files from the relevant docs — [`diagrams/README.md`](diagrams/README.md).

## P2: Security, Privacy, And Compliance

- [x] Limit admin user directory to aggregate scan counts (no per-user scan diagnoses or media paths).
- [ ] Enforce HTTPS/TLS 1.3 at deployment and document local vs production transport expectations.
- [ ] Move all secrets into environment variables or a secret manager. Do not ship default credentials.
- [ ] Add password reset email delivery for production; only expose debug reset tokens in local development.
- [ ] Rate-limit login, registration, forgot-password, and reset-password by IP/account with suitable lockout/backoff behaviour.
- [ ] Add image retention policy and user data deletion workflow.
- [ ] Add input validation for file size, file type, image dimensions, and malformed uploads.
- [ ] Enforce decoded width, height, and total-pixel limits before OpenCV decodes/allocates image data.
- [ ] Add CORS configuration for production domains only.
- [ ] Review logs so uploaded image paths, user identifiers, and medical-adjacent content are not overexposed.
- [ ] Replace browser `localStorage` JWT storage with an XSS-resistant session strategy.
- [ ] Add explicit consent version, timestamp, purpose, withdrawal, retention, and deletion records rather than a client-only boolean.
- [ ] Add privacy copy explaining that AR-DermX is a screening aid, not a diagnosis.

## P2: Testing And CI

- [ ] Add Python unit tests for auth schemas, JWT helpers, password reset tokens, scan preprocessing, and DB services.
- [ ] Add FastAPI integration tests for health, auth, admin stats, scan upload, and `/me/scans`.
- [ ] Add a real-application startup test that imports/boots `main.app` with the CI dependency profile and verifies liveness without model artifacts.
- [x] Add automated FastAPI contract tests for auth and scan APIs (model-free registration/login/JWT, multipart/raw verify, live-poll persistence, response aliases, and live-session validation).
- [x] Add test database setup using MySQL or a clearly documented compatible test strategy. Contract CI uses isolated in-memory SQLite; production remains MySQL.
- [ ] Add frontend lint/build/test CI for `frontend-web`.
- [ ] Add backend lint/test CI for `backend`.
- [ ] Add backend type-check CI (Pyright or equivalent) and pin/install the tool.
- [x] Add GitHub Actions backend contract-test CI with lightweight dependencies and no model artifacts.
- [ ] Add Docker Compose smoke CI for health and auth scripts.
- [x] Add model-free tests that assert graceful `model_ready=false` behavior when weights are missing (`test_failed_model_startup_keeps_liveness_available`).
- [ ] Add model-present tests in the WSL/GPU training workflow or a separate manual validation checklist.
- [x] Add admin-response regression coverage proving password hashes are never serialized (16 Jul 2026).
- [ ] Add live-session integrity tests, consent-state tests, decompression-bomb tests, and persistence rollback cleanup tests. Demo non-persistence request coverage was added on 16 Jul 2026.

## P2: Deployment And Operations

- [ ] Split Docker configuration into local development and production targets. Current Compose bind-mounts backend and runs Uvicorn reload.
- [ ] Add production process guidance, such as Gunicorn/Uvicorn workers, health checks, and restart policy.
- [ ] Add persistent storage configuration for uploaded images and generated Grad-CAM files.
- [ ] Add database migration commands to deployment docs.
- [ ] Add backup and restore instructions for MySQL and artifact storage.
- [ ] Add application logging strategy with request IDs and severity levels.
- [ ] Add monitoring checks for API availability, DB availability, model readiness, and upload failures.

## P3: Documentation Cleanup

- [x] Update `docs/README.md` to include this TODO file, Docker instructions, connectivity testing, and image verification.
- [ ] Consolidate overlapping setup instructions between `README.md`, `docs/README.md`, `docs/install-instruction.md`, and `docs/docker-instruction.md`.
- [x] Add an architecture overview showing web, mobile, backend, MySQL, model artifacts, and storage — [`diagrams/02-component.drawio`](diagrams/02-component.drawio) and [`diagrams/03-deployment.drawio`](diagrams/03-deployment.drawio).
- [x] Add an API contract document since public OpenAPI UIs are disabled — [`api-contract.md`](api-contract.md).
- [ ] Add a database schema document for users, diseases, scans, password reset tokens, and visualizations.
- [ ] Add a product workflow document for registration, scan capture, inference, history, admin review, and model retraining.
- [ ] Add a design handoff document linking Figma files, diagrams, product flows, and implementation ownership.
- [ ] Add a release checklist covering secrets, migrations, tests, model artifacts, and mobile device validation.

## Suggested Execution Order

1. ~~Implement anatomical prior filtering and Grad-CAM explainability~~ (done — calibrate priors from field data next).
2. **P1:** ~~FastAPI lifespan model preload + readiness health~~ (15 Jul); tests/CI expansion remains. ~~Figma web screens + design tokens/components/handoff~~ (13 Jul). ~~Seed `disease_info`~~ (upsert 13 Jul). ~~P0 contract docs~~ (13 Jul). ~~Admin dashboard + disclaimers~~ (13 Jul).
3. ~~Remove committed JWT and database password defaults~~ (15 Jul); rotate the intentionally retained bootstrap sysadmin password before any shared deployment.
4. ~~Produce architecture, API, database, ML, and AR flow diagrams~~ (done — [`diagrams/`](diagrams/); Figma design system done).
5. ~~Create or update Figma screens and components~~ (done — see [`figma_instructions/figma-handoff.md`](figma_instructions/figma-handoff.md); optional mobile missing frames when screenshots land).
6. Add tests and CI around the stabilized backend contracts.
7. ~~Complete the web upload or account-history experience.~~ (done; admin disease editor + disclaimers 13 Jul).
8. ~~Build the Unity AR client integration against the stabilized API.~~ (static + live AR paths on device; polish and web parity remain).
9. Harden security, privacy, deployment, and operational processes before any external users test the app.
