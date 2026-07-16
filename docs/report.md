# AR-DermX — Project Report (Draft)

**Purpose:** Compare current implementation against the original project proposal.  
**Status:** Full-report revision in progress. The Word draft must absorb all substantive material from `PS_22059034.pdf`, while distinguishing the original proposal from the final implementation.

**As of:** 16 Jul 2026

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
| Required secrets (no committed defaults) | **Complete** — root + backend `.env.example`; Compose fails closed |
| Scan upload size + rate limits | **Complete** — 10 MiB default; static/live/live-session windows; HTTP 413/429 |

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
| Persistent screening disclaimer (static + live) | **Complete** — Unity re-export and device QA done |

#### Documentation and process

| Item | Status |
|------|--------|
| Weekly supervisor logbook | **Through 16 Jul 2026** — `supervisor-progress-report.md` |
| Training run log | **Run 001–005 documented** |
| Installation, Docker, training, API testing guides | **Complete** |
| Dissertation diagrams (draw.io) | **Complete** — `docs/diagrams/` |
| Session handoff | **Current** — `handoff.md` |
| Backend contract CI | **Complete** — GitHub Actions + model-free unittest suite |
| Full project report | **Section 1 draft** — this file |

#### Known gaps vs a complete proposal delivery

1. **YOLO on complete lesions data** — current full retrain used partial upload; production still on `train_tight`; complete retrain postponed until further notice.
2. **Production deployment** — local `.env` required; no production TLS/hosting checklist closed yet; rotate bootstrap sysadmin password before shared deploy.
3. **Find Doctor (FR-07)** — cancelled by product decision.
4. **Multi-worker rate limiting** — current limiter is process-local; shared store (e.g. Redis) needed before horizontal scale-out.
5. **Run 005 / class 07** — weakest Run 004 class (Psoriasis recall ~83%); improvement run not merged to production.

---

### 1.3 Summary statement for proposal comparison

The project has moved from a **prototype API** to a **deployable multi-client screening system**: users can register, scan skin images on web or iPhone, receive EfficientNet-B0 predictions with Grad-CAM explainability and triage advice, review history, and export reports. Live AR adds real-time region localization via YOLO with crop-level classification. The core proposal stack (FastAPI, MySQL, React, Unity/ARKit, EfficientNet, explainability) is **implemented and integrated**. Remaining work is concentrated on **detector quality with full training data**, **production hardening**, and **formal evaluation chapters** for the written report.

---

*The expanded draft now includes objectives mapping, methodology, evaluation, limitations, timeline, and references. Remaining work is evidence verification, figure insertion, final QA, and results updates after outstanding detector/device testing.*

## 2. Final report revision requirements

The final report draft (`docs/Final_Report/AR-DermX_Final_Report_Draft.md` and `.docx`) must satisfy all of the following:

1. **Complete proposal coverage** — carry forward the proposal's introduction, research significance, literature review, methodology, questionnaire findings, software requirements, UI specification, use case, ERD/DFD explanations, test plan, deliverables, work plan, milestones, and bibliography.
2. **Proposal-to-implementation traceability** — explicitly label major changes: eight proposed classes became ten; U-Net/3D heatmap plans became YOLO localisation plus Grad-CAM; iOS-only scope expanded to web and iOS; Find Doctor (FR-07) and 3D inspection (FR-09) were cancelled; authenticated server-side history replaced the proposed purely local/anonymous record model.
3. **Recent literature** — strengthen the literature review with peer-reviewed evidence published from **2022 onward** to satisfy the current under-five-year window. Older sources may remain only when they are foundational or necessary for historical/proposal context and must not count toward the minimum evidence threshold.
4. **Implementation-aligned evidence** — include recent support for EfficientNet/transfer learning, Grad-CAM and explainable AI, YOLO/localisation, AR capture guidance, teledermatology image quality, human factors, mobile-app safety, privacy, and fairness across skin tones.
5. **Dataset selection rationale** — identify the **Massive Skin Disease Balanced Dataset** as the source dataset (262,874 images, 34 classes; research/education use) and explain both its strengths and its limitations/provenance risk.
6. **Ten-class selection rationale** — justify selecting ten triage-aligned folders instead of all 34 classes using prevalence, primary-care relevance, category coverage, class separability, computational scope, inference latency, reproducibility, and available labelled images.
7. **Minimum evidence threshold** — the dataset and ten-class rationale must cite **at least ten peer-reviewed articles from 2022 onward**, in addition to the dataset's own data card. Evidence should cover acne, atopic dermatitis, fungal disease, cellulitis, viral/HPV disease, psoriasis, scabies/infestations, urticaria, melanoma/skin cancer, and multi-disease dermatology AI.
8. **Honest evaluation language** — report Run 004 results as performance on the recorded held-out dataset, not clinical diagnostic accuracy. State the need for external, prospective, demographic, and device-level validation.
9. **Reference verification** — verify author names, titles, years, journals, DOI/URLs, and remove or flag references that do not support the associated claim.
10. **Submission formatting** — Word output must use **Arial 12 pt** for body text, **1.5 line spacing**, and **full justification**. Headings may use larger Arial sizes for hierarchy; tables may use a smaller Arial size only where necessary for legibility.

### 2.1 Recent evidence set for the literature review

The revision should incorporate, at minimum, the following recent evidence themes and sources:

| Evidence theme | Recent supporting source |
|---|---|
| Multi-disease dermatology DL and validation limitations | Choy et al. (2023), DOI `10.1038/s41746-023-00914-8` |
| Primary-care AI performance and heterogeneity | Escale-Besa et al. (2024), DOI `10.3390/healthcare12121192` |
| Direct-to-consumer app safety/transparency | Wongvibulsin et al. (2024), DOI `10.1001/jamadermatol.2024.0468` |
| Explainable image-quality assessment | Jalaboi et al. (2023), DOI `10.1089/tmj.2022.0405` |
| Patient-submitted image quality | Jiang et al. (2022), DOI `10.1001/jamadermatol.2022.2815` |
| Explainability and clinician trust | Chanda et al. (2024), DOI `10.1038/s41467-023-43095-4` |
| Performance disparities across skin tones | Daneshjou et al. (2022), DOI `10.1126/sciadv.abq6147` |
| AI-assisted diagnosis across skin tones | Groh et al. (2024), DOI `10.1038/s41591-023-02728-3` |
| Acne burden | Chen et al. (2022), DOI `10.1111/bjd.20882` |
| Atopic dermatitis burden | Faye et al. (2024), DOI `10.1111/jdv.19723` |
| Fungal skin-disease burden | Liu et al. (2024), DOI `10.1111/myc.13770` |
| Cellulitis misdiagnosis | Nightingale et al. (2023), DOI `10.1007/s11606-023-08229-w` |
| HPV prevalence / visible lesion relevance | Bruni et al. (2023), DOI `10.1016/S2214-109X(23)00305-4` |
| Psoriasis burden | Wang et al. (2024), DOI `10.1007/s00403-024-02846-z` |
| Scabies prevalence | Schneider et al. (2023), DOI `10.1111/jdv.19167` |
| Urticaria burden | Pu et al. (2024), PMID `38818613` |
| Melanoma burden | Arnold et al. (2022), DOI `10.1001/jamadermatol.2022.0160` |

*Last updated: 16 Jul 2026*
