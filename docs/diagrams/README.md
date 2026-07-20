# AR-DermX Diagrams (Final Report)

Version-controlled diagram sources for the dissertation / final report. Open `.drawio` files in [diagrams.net](https://app.diagrams.net), the draw.io desktop app, or the VS Code draw.io extension.

## Export for Microsoft Word

1. Open each `.drawio` file in draw.io.
2. **File → Export as → PNG**:
   - Border width: **10–20 px**
   - Zoom: **200%** (prints clearly at ~16–17 cm page width)
   - Transparent background: **off**
3. Insert in Word: **Insert → Pictures**. Set width to **16–17 cm** (single column).
4. Add caption: **References → Insert Caption** → Label: **Figure**.
5. Cross-reference in text: **References → Cross-reference**.

Suggested chapter placement (adjust when structure is final):

| Figure | File | Suggested caption |
|--------|------|-------------------|
| — | `01-use-case.drawio` | Use case diagram of AR-DermX showing end-user screening flows and sysadmin console operations. |
| — | `02-component.drawio` | Component diagram of AR-DermX showing presentation, API, service, ML, and data layers. |
| — | `03-deployment.drawio` | Deployment diagram of local development, Docker Compose, physical iOS device, and HPC training topology. |
| — | `04-erd.drawio` | Entity-relationship diagram of the MySQL persistence layer. Image and heatmap binaries are stored as file paths. |
| — | `05-class-backend.drawio` | Class diagram of the backend scan verification and persistence services. |
| — | `06-class-mobile.drawio` | Class diagram of the Swift host and Unity AR modules for static and live scan paths. |
| — | `07-sequence-static-scan.drawio` | Sequence diagram of static AR capture: Unity capture, optional body-part selection, verify with Grad-CAM and authenticated persistence. |
| — | `08-sequence-live-ar.drawio` | Sequence diagram of Live AR Scan: 2 s polling via native URLSession, YOLO box + EfficientNet crop classify, and live-session save. |
| — | `09-activity-scan-journey.drawio` | Activity diagram of the end-to-end user screening journey across static, live, and gallery paths. |
| — | `10-state-scan-coordinator.drawio` | State machine diagrams for ScanCoordinator (Swift) and ARLiveScanManager (Unity). |
| — | `11-ml-pipeline.drawio` | ML pipeline from DermNet preprocessing through Run 004 inference, Grad-CAM, and YOLO pseudo-label training. |

Replace figure numbers (`Figure X.X`) when the report chapter is known.

## Diagram index

### Structural

| File | Type | Source of truth |
|------|------|-----------------|
| [`04-erd.drawio`](04-erd.drawio) | Entity-relationship | [`backend/app/db/models.py`](../../backend/app/db/models.py) |
| [`05-class-backend.drawio`](05-class-backend.drawio) | Class (backend) | [`backend/app/services/`](../../backend/app/services/), [`backend/app/ml/`](../../backend/app/ml/) |
| [`06-class-mobile.drawio`](06-class-mobile.drawio) | Class (mobile) | [`mobile-ios/NativeApp/`](../../mobile-ios/NativeApp/), Unity `AR-DermX/` scripts |

### Behavioral

| File | Type | Source of truth |
|------|------|-----------------|
| [`01-use-case.drawio`](01-use-case.drawio) | Use case | Product scope + implemented routes |
| [`07-sequence-static-scan.drawio`](07-sequence-static-scan.drawio) | Sequence | [`ScanCoordinator.swift`](../../mobile-ios/NativeApp/ARDermX/Features/Scan/ScanCoordinator.swift), [`scan.py`](../../backend/app/api/v1/scan.py) |
| [`08-sequence-live-ar.drawio`](08-sequence-live-ar.drawio) | Sequence | [`LIVE_SCAN.md`](../../mobile-ios/UnityProject/Assets/AR-DermX/LIVE_SCAN.md), [`LiveNetworkManager.cs`](../../mobile-ios/UnityProject/Assets/AR-DermX/Scripts/LiveNetworkManager.cs) |
| [`09-activity-scan-journey.drawio`](09-activity-scan-journey.drawio) | Activity | Combined user flows |
| [`10-state-scan-coordinator.drawio`](10-state-scan-coordinator.drawio) | State machine | `ScanCoordinator.State`, `ARLiveScanManager` flags |

### Architecture and deployment

| File | Type | Source of truth |
|------|------|-----------------|
| [`02-component.drawio`](02-component.drawio) | Component | Monorepo layout |
| [`03-deployment.drawio`](03-deployment.drawio) | Deployment | [`docker-compose.yml`](../../docker-compose.yml), device QA docs |
| [`11-ml-pipeline.drawio`](11-ml-pipeline.drawio) | ML pipeline | [`docs/training-runs/`](../../docs/training-runs/), training scripts |

### Sample (superseded)

| File | Notes |
|------|-------|
| [`sample-erd.drawio`](sample-erd.drawio) | Original style sample; use `04-erd.drawio` for the report. |

## Style conventions

- UML 2.x notation; neutral grey entity fill (`#f5f5f5`), dark strokes (`#333333`).
- Layer colours: presentation blue, services green, ML yellow (component diagram only).
- Diagrams reflect **implemented** behaviour as of Jul 2026; planned items (U-Net segmentation, Run 005 production merge) are noted in diagram footnotes where relevant.

## Accuracy notes

- **Persistence:** Static verify persists when JWT is present and `live_poll` is false (`body_part` optional; web/iOS omit it when raw-model-only). Live polls (`X-Live-Scan-Poll: 1`) skip DB writes. Live session save uses `POST /scans/live-session`.
- **Grad-CAM storage:** `ScanPersistenceService.persist_verified_scan` writes Grad-CAM JPEGs to disk and creates `visualization_records` rows when `gradcam_image_base64` is present.
- **Profile:** `users` stores optional `display_name`, `age`, `sex`, `phone`, `city`; `PATCH /me/profile` (Jul 2026).
- **Body-part priors:** Optional `body_part` field; disabled by default in iOS (`ScanFeatureFlags.isBodyPartSelectionEnabled = false`) and web upload flows.
- **Live AR `detections[]`:** YOLO supplies box coordinates; `label` and `confidence (%)` come from EfficientNet-B0 on each YOLO crop (Jul 2026). Unity shows **Full image** (status) vs **In box** (overlay).
- **Confidence:** User-facing APIs return **0–100** (verify `confidence (%)`, history/admin `confidence_score`). `scan_records.confidence_score` stores **0–1** (÷100 on persist, ×100 on read via `ScanPersistenceService.to_api_percent`).
- **Web Try Scan:** Public demo on `/` (`#try-scan`) calls `POST /scans/verify` without JWT; no persistence.
- **Static capture gating (20 Jul 2026):** Unity static AR lighting/distance are non-blocking reminders — Capture stays enabled and a `CaptureConditionReminderPopup` (Continue/Cancel) appears only when conditions are suboptimal. The Laplacian focus gate is disabled (`CaptureImageQualityAssessor` retained for optional re-enable). Web/gallery uploads still use backend `ImageQualityService` (HTTP 422).
