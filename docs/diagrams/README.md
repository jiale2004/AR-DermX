# AR-DermX Diagrams (Final Report)

**Status: FROZEN (final report set) — 23 Jul 2026**

Editable sources: `01`–`11` `.drawio` files in this folder. Do not revise for the dissertation unless the owner lifts this freeze. Prefer the frozen PNG/SVG under [`Exports/`](Exports/).

Open `.drawio` files in [diagrams.net](https://app.diagrams.net), the draw.io desktop app, or the VS Code draw.io extension.

## Frozen exports

| Diagram | PNG | SVG |
|---------|-----|-----|
| 01 Use case | [`Exports/01-use-case.png`](Exports/01-use-case.png) | [`Exports/01-use-case.svg`](Exports/01-use-case.svg) |
| 02 Component | [`Exports/02-component.png`](Exports/02-component.png) | [`Exports/02-component.svg`](Exports/02-component.svg) |
| 03 Deployment | [`Exports/03-deployment.png`](Exports/03-deployment.png) | [`Exports/03-deployment.svg`](Exports/03-deployment.svg) |
| 04 ERD | [`Exports/04-erd.png`](Exports/04-erd.png) | [`Exports/04-erd.svg`](Exports/04-erd.svg) |
| 05 Class (backend) | [`Exports/05-class-backend.png`](Exports/05-class-backend.png) | [`Exports/05-class-backend.svg`](Exports/05-class-backend.svg) |
| 06 Class (mobile) | [`Exports/06-class-mobile.png`](Exports/06-class-mobile.png) | [`Exports/06-class-mobile.svg`](Exports/06-class-mobile.svg) |
| 07 Sequence (static) | [`Exports/07-sequence-static-scan.png`](Exports/07-sequence-static-scan.png) | [`Exports/07-sequence-static-scan.svg`](Exports/07-sequence-static-scan.svg) |
| 08 Sequence (live AR) | [`Exports/08-sequence-live-ar.png`](Exports/08-sequence-live-ar.png) | [`Exports/08-sequence-live-ar.svg`](Exports/08-sequence-live-ar.svg) |
| 09 Activity | [`Exports/09-activity-scan-journey.png`](Exports/09-activity-scan-journey.png) | [`Exports/09-activity-scan-journey.svg`](Exports/09-activity-scan-journey.svg) |
| 10 State machines | [`Exports/10-state-scan-coordinator.png`](Exports/10-state-scan-coordinator.png) | [`Exports/10-state-scan-coordinator.svg`](Exports/10-state-scan-coordinator.svg) |
| 11 ML pipeline | [`Exports/11-ml-pipeline.png`](Exports/11-ml-pipeline.png) | [`Exports/11-ml-pipeline.svg`](Exports/11-ml-pipeline.svg) |

Export settings used: PNG border **20 px**, scale **2×**; SVG border **20 px**. `sample-erd.drawio` is superseded and was not exported.

Re-export (owner-authorized only):

```bash
DRAWIO="/Applications/draw.io.app/Contents/MacOS/draw.io"
OUT=docs/diagrams/Exports
for f in docs/diagrams/0{1..9}-*.drawio docs/diagrams/1{0,1}-*.drawio; do
  base=$(basename "$f" .drawio)
  "$DRAWIO" --export --format png --output "$OUT/${base}.png" --border 20 --scale 2 "$f"
  "$DRAWIO" --export --format svg --output "$OUT/${base}.svg" --border 20 "$f"
done
```

## Insert into Microsoft Word

1. Prefer files from [`Exports/`](Exports/) (already at report resolution).
2. Insert: **Insert → Pictures**. Set width to **16–17 cm** (single column).
3. Add caption: **References → Insert Caption** → Label: **Figure**.
4. Cross-reference in text: **References → Cross-reference**.

Suggested chapter placement (adjust when structure is final):

| Figure | File | Suggested caption |
|--------|------|-------------------|
| — | `01-use-case` | Use case diagram of AR-DermX showing end-user screening flows and sysadmin console operations. |
| — | `02-component` | Component diagram of AR-DermX showing presentation, API, service, ML, and data layers. |
| — | `03-deployment` | Deployment diagram of local development, Docker Compose, and physical iOS device over private LAN. |
| — | `04-erd` | Entity-relationship diagram of the MySQL persistence layer. Image and heatmap binaries are stored as file paths. |
| — | `05-class-backend` | Class diagram of the backend scan verification and persistence services. |
| — | `06-class-mobile` | Class diagram of the Swift host and Unity AR modules for static and live scan paths. |
| — | `07-sequence-static-scan` | Sequence diagram of static AR capture: Unity capture, optional body-part selection, verify with Grad-CAM and authenticated persistence. |
| — | `08-sequence-live-ar` | Sequence diagram of Live AR Scan: 2 s polling via native URLSession, YOLO box + EfficientNet crop classify, and live-session save. |
| — | `09-activity-scan-journey` | Activity diagram of the end-to-end user screening journey across static, live, and gallery paths. |
| — | `10-state-scan-coordinator` | State machine diagrams for ScanCoordinator (Swift) and ARLiveScanManager (Unity). |
| — | `11-ml-pipeline` | ML pipeline from DermNet preprocessing through Run 004 inference, Grad-CAM, and YOLO pseudo-label training. |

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
| [`03-deployment.drawio`](03-deployment.drawio) | Deployment | [`docker-compose.yml`](../../docker-compose.yml), device QA docs (HPC omitted from frozen figure) |
| [`11-ml-pipeline.drawio`](11-ml-pipeline.drawio) | ML pipeline | [`docs/training-runs/`](../../docs/training-runs/), training scripts |

### Sample (superseded)

| File | Notes |
|------|-------|
| [`sample-erd.drawio`](sample-erd.drawio) | Original style sample; use `04-erd.drawio` for the report. |

## Style conventions

- UML 2.x notation; neutral grey entity fill (`#f5f5f5`), dark strokes (`#333333`).
- Layer colours: presentation blue, services green, ML yellow (component diagram only).
- Diagrams reflect **implemented** behaviour as of Jul 2026; planned items (U-Net segmentation cancelled → YOLO, Run 005) are noted in diagram footnotes where relevant.

## Accuracy notes

- **Persistence:** Static verify persists when JWT is present and `live_poll` is false (`body_part` optional; web/iOS omit it when raw-model-only). Live polls (`X-Live-Scan-Poll: 1`) skip DB writes. Live session save uses `POST /scans/live-session`.
- **Grad-CAM storage:** `ScanPersistenceService.persist_verified_scan` writes Grad-CAM JPEGs to disk and creates `visualization_records` rows when `gradcam_image_base64` is present.
- **Profile:** `users` stores optional `display_name`, `age`, `sex`, `phone`, `city`; `PATCH /me/profile` (Jul 2026).
- **Body-part priors:** Optional `body_part` field; disabled by default in iOS (`ScanFeatureFlags.isBodyPartSelectionEnabled = false`) and web upload flows.
- **Live AR `detections[]`:** YOLO supplies box coordinates; `label` and `confidence (%)` come from EfficientNet-B0 on each YOLO crop (Jul 2026). Unity shows **Full image** (status) vs **In box** (overlay).
- **Confidence:** User-facing APIs return **0–100** (verify `confidence (%)`, history/admin `confidence_score`). `scan_records.confidence_score` stores **0–1** (÷100 on persist, ×100 on read via `ScanPersistenceService.to_api_percent`).
- **Web Try Scan:** Public demo on `/` (`#try-scan`) calls `POST /scans/verify` without JWT; no persistence.
- **Static capture gating (20 Jul 2026):** Unity static AR lighting/distance are non-blocking reminders — Capture stays enabled and a `CaptureConditionReminderPopup` (Continue/Cancel) appears only when conditions are suboptimal. The Laplacian focus gate is disabled (`CaptureImageQualityAssessor` retained for optional re-enable). Web/gallery uploads still use backend `ImageQualityService` (HTTP 422).
