# AR-DermX — Project Report (Draft)

**Purpose:** Compare current implementation against the original project proposal.  
**Status:** Section 1 only — tech stack and progress baseline. Further sections (objectives met, evaluation, limitations, future work) to be added after proposal review.

**As of:** 15 Jul 2026

---

## 1. Current technology stack and implementation progress

### 1.1 Technology stack

AR-DermX is implemented as a **multi-platform clinical screening application** with a shared FastAPI backend and separate web and mobile clients.

| Component | Proposed direction | Current implementation |
|-----------|-------------------|------------------------|
| **Backend** | API for auth, scans, admin | **FastAPI** (Python 3), **Uvicorn**, **SQLAlchemy** ORM, **JWT** stateless auth, **MySQL** database |
| **Machine learning — classification** | Deep learning skin disease screening | **EfficientNet-B0** (TensorFlow/Keras), production weights **Run 004** (`run004.weights.h5`), 224×224 input, **Grad-CAM** explainability on every inference |
| **Machine learning — localization (live AR)** | Region of interest for AR overlay | **Ultralytics YOLOv8n**; production default `train_tight/best.pt`; experimental retrain `full/best.pt` under evaluation |
| **Web application** | User account, results, admin | **React 18**, **Vite**, **Tailwind CSS**; routes for marketing, auth, scan upload, history, disease encyclopedia, sysadmin dashboard |
| **Mobile application** | AR capture on iPhone | **Unity 6000** + **AR Foundation** / **ARKit** (iOS 15+), embedded in **SwiftUI** host via Unity as a Library |
| **Networking** | Secure client–server communication | HTTPS-oriented design; live AR uses native **URLSession** bridge; CORS configured for LAN device QA |
| **Training infrastructure** | Model development | **WSL2** (local GPU) and **Lumiere HPC** (NVIDIA L4); documented pipelines under `backend/training_scripts/` |
| **Design** | Consistent clinical UI | **Figma** design system (web + mobile frozen 15 Jul 2026); **web implementation is canonical** for product layout |

**Supporting services and patterns**

- **Docker Compose** for local MySQL + API stack.
- **Postman** collections and connectivity scripts for API verification.
- **Pydantic** schemas for strict request/response typing.
- **Scan persistence** — file paths in DB (not binary blobs); originals and Grad-CAM JPEGs on disk.
- **Triage layer** — post-classification risk tier (`red` / `orange` / `green`) with clinical advice text.
- **Anatomical prior filtering** — Bayesian body-zone priors (implemented; disabled by default on web/iOS for raw-model demos).

---

### 1.2 Current implementation progress

#### Backend and API

The backend delivers an end-to-end screening API aligned with the dissertation functional requirements:

| Capability | Status |
|------------|--------|
| User registration, login, password reset | **Complete** |
| User profile (display name, age, sex, phone, city) | **Complete** |
| Scan verify (multipart image → prediction + Grad-CAM) | **Complete** |
| Public demo verify (no auth) | **Complete** — used by web home Try Scan |
| Authenticated scan persistence | **Complete** — original + Grad-CAM stored |
| Scan history (`/me/scans`) with media download | **Complete** |
| Live AR verify (`verify-raw`, polling) | **Complete** |
| Live session save (`live-session`) | **Complete** |
| Two-stage live pipeline (YOLO + EfficientNet) | **Complete** |
| Triage status and clinical advice | **Complete** |
| Image quality gate (blur/brightness) | **Complete** (web); Unity gates on mobile |
| Consent gate (FR-02) | **Complete** (web + iOS) |
| Admin dashboard (stats, users, disease editor) | **Complete** — user privacy: scan count only |
| Model readiness health check | **Complete** — `GET /health/ready` |
| API contract documentation | **Complete** — `docs/api-contract.md` |

#### Machine learning

| Item | Status |
|------|--------|
| Run 004 classifier (10 classes, triage layout) | **Production** — test accuracy ~96.94%, macro F1 ~96.70% |
| Grad-CAM explainability | **Production** — returned on verify; persisted for authenticated scans |
| Anatomical prior filtering | **Implemented** — optional `body_part` field; off by default in current UX |
| YOLO `train_tight` (pseudo-label tight boxes) | **Production default** for live AR |
| YOLO lesions retrain (single-class experimental) | **Pilot + full HPC runs complete** on partial dataset; full weights under device trial |
| Run 005 (class 07 Psoriasis recall focus) | **Planned** — not yet production |

**YOLO retrain results (15 Jul 2026, partial lesions data)**

- **Lesions test split:** 88.7% detection rate, mAP50 0.87 (full 40-epoch run).
- **AR-DermX healthy images:** false positive rate reduced from ~97.5% (pilot) to **12.5%** at confidence 0.10.
- **Next ML step:** retrain on **complete** lesions dataset (~8,800 train images) when upload finishes.

#### Web application

| Feature | Status |
|---------|--------|
| Marketing landing with Try Scan demo | **Complete** — three sample images, live API, no login |
| Auth flows (login, register, reset) | **Complete** |
| Protected scan upload with Grad-CAM | **Complete** |
| Account history + detail replay + export | **Complete** |
| Disease encyclopedia with search | **Complete** — 10 Run 004 classes |
| Sysadmin console | **Complete** |
| Figma-aligned clinical theme | **In progress** — landing refreshed; **product sections retained** |

#### Mobile (iOS + Unity)

| Feature | Status |
|---------|--------|
| AR Live Scan (polling verify) | **Complete** |
| AR static capture → Swift upload | **Complete** |
| Distance and lighting guidance | **Complete** |
| Quality gate before capture | **Complete** |
| Live detection overlay (YOLO boxes) | **Complete** |
| Two-stage labels (full image vs in-box) | **Complete** |
| Stop & Save live session | **Complete** — native bridge + watchdog |
| Batch gallery upload (up to 100) | **Complete** |
| Scan history + detail + PDF export | **Complete** |
| Consent before first scan | **Complete** |
| Persistent screening disclaimer (static + live) | **Complete** in Unity — **re-export required** for device |

#### Documentation and process

| Item | Status |
|------|--------|
| Weekly supervisor logbook | **Through 15 Jul 2026** — `supervisor-progress-report.md` |
| Training run log | **Run 001–005 documented** |
| Installation, Docker, training, API testing guides | **Complete** |
| Dissertation diagrams (draw.io) | **Complete** — `docs/diagrams/` |
| Session handoff | **This sprint** — `handoff.md` |
| Full project report | **Section 1 draft** — this file |

#### Known gaps vs a complete proposal delivery

1. **YOLO on complete lesions data** — current full retrain used partial upload; production still on `train_tight` until complete retrain and phone QA sign-off.
2. **Production deployment** — development secrets and local `.env` patterns; no production TLS/hosting checklist closed yet.
3. **Find Doctor (FR-07)** — cancelled by product decision.
4. **Automated CI test suite** — manual Postman/smoke tests; limited automated regression.
5. **Run 005 / class 07** — weakest Run 004 class (Psoriasis recall ~83%); improvement run not merged to production.

---

### 1.3 Summary statement for proposal comparison

The project has moved from a **prototype API** to a **deployable multi-client screening system**: users can register, scan skin images on web or iPhone, receive EfficientNet-B0 predictions with Grad-CAM explainability and triage advice, review history, and export reports. Live AR adds real-time region localization via YOLO with crop-level classification. The core proposal stack (FastAPI, MySQL, React, Unity/ARKit, EfficientNet, explainability) is **implemented and integrated**. Remaining work is concentrated on **detector quality with full training data**, **production hardening**, and **formal evaluation chapters** for the written report.

---

*Next sections (to be written): objectives mapping, methodology, evaluation results, limitations, timeline, references.*

*Last updated: 15 Jul 2026*
