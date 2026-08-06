# Live AR Scan (Unity)

Continuous **raw-model** inference mode for AR-DermX. Demonstrates EfficientNet-B0 (Run 004) **without** body-part priors — one frame every ~2 seconds via `POST /api/v1/scans/verify-raw` (raw JPEG body, no `body_part` field). When YOLO is enabled, the backend uses **YOLO for box localization** and **EfficientNet on each crop** for the overlay label; Unity renders boxes via **`LiveDetectionOverlay`**.

Static **AR Capturing** may use anatomical priors when enabled: Unity returns a JPEG to Swift → optional body-part picker (`ScanFeatureFlags`) → Swift uploads with `body_part`.

## Scripts

| Script | Role |
|--------|------|
| `ARModeSelector.cs` | Mode menu: **AR Live Scan** vs **AR Capturing** |
| `ARLiveScanManager.cs` | Frame poller (~2 s), coordinates encoder + network + UI |
| `LiveNetworkManager.cs` | Verify + in-memory session + `live-session` save (native URLSession on device) |
| `NativeLiveVerifyBridge.cs` | P/Invoke to Swift `UnityLiveVerifyService` for verify **and live-session save** |
| `LiveDetectionOverlay.cs` | Renders YOLO boxes with EfficientNet crop labels on live view |
| `LiveScanUIManager.cs` | Routes status text to shared `ScanGuidanceUI` |
| `LiveCpuImageEncoder.cs` | `XRCpuImage` → 224×224 JPEG |
| `LiveScanModels.cs` | `LiveScanResult` + FastAPI JSON parsers (`raw_predicted_label`, `raw confidence (%)`, `detections`) |
| `LiveScanNetworkConfig.cs` | Host config DTO (`apiBaseUrl`, `bearerToken`) |
| `LiveScanSceneBootstrap.cs` | Builds mode menu + wires managers at runtime |
| `LiveModeOverlayGate.cs` | Disables overlay canvas during static capture (input routing) |
| `ScanSceneUiLookup.cs` | Finds UI objects when `ScanGuidanceUI` is inactive |
| `ScanGuidanceUiMode.cs` | Static vs live presentation enum |
| `SwiftBridgeHost.cs` | Swift messages: config, mode menu, static/live start |
| `SkinCaptureController.cs` | Soft lighting/distance tip labels + reminder popup on Capture; focus gate disabled; live **Stop & Save** on capture button |
| `CaptureConditionReminderPopup.cs` | Modal Continue/Cancel reminder for suboptimal lighting/distance |

## UI (shared with static capture)

Live AR reuses **`ScanGuidanceUI`** from `SkinScanScene` (not a separate minimal overlay):

| Element | Live AR | Static capture |
|---------|---------|----------------|
| Targeting frame + instruction | Yes | Yes |
| Distance + lighting guidance | Soft tip labels (non-blocking) | Soft tip labels (non-blocking) |
| Capture condition reminder | N/A (Stop & Save) | Popup on Capture when lighting/distance suboptimal; Continue allowed |
| Focus (Laplacian) gate | N/A for live poll frames | Disabled (class retained for optional re-enable) |
| Torch | Yes | Yes |
| YOLO detection boxes | Yes (YOLO box + classifier label on crop); last box held across up to 3 empty polls (~6 s) | No |
| Cancel | Yes (returns to mode menu) | Yes (returns to Swift) |
| Gallery | **Hidden** | Yes (photo library → Swift) |
| Centre button | **Stop & Save** (red) | Capture (shutter) |
| Status line | `LiveScanStatusLabel` — rolling inference text | — |
| Screening disclaimer | Persistent; non-interactive | Persistent; non-interactive |

`ScanCaptureUiStyler` respects `ScanGuidanceUiMode` so gallery is not shown/restyled in live mode. It also applies the approved “Screening aid only — not a diagnosis” wording, disables disclaimer raycasts, and offsets the disclaimer, controls, and live guidance above the iPhone bottom safe area. The single scene-authored `DisclaimerPanel` is reused; no runtime duplicate is created. Returning to the mode menu hides the shared guidance root and its disclaimer.

## Scene wiring (automatic)

`LiveScanSceneBootstrap` runs on `SkinScanScene` load:

1. `ScanSceneBootstrap.EnsureCaptureControllerExists()` (wires buttons before UI is hidden).
2. `LiveModeCanvas` → `ModeSelectionUI` (mode menu only).
3. `LiveScanSystems` → `LiveNetworkManager`, `LiveScanUIManager`, `ARLiveScanManager`, `ARModeSelector`.
4. Applies Swift stored network config via `SwiftBridgeHost.ApplyStoredLiveScanNetworkConfig()` when available.

No manual Inspector wiring is required.

## Swift host integration

When the user taps **Start AR scan**:

1. Swift loads Unity (`UnityFrameworkBridge`).
2. Swift sends **`ConfigureLiveScanNetwork`** (JWT + API base URL) — may arrive **before** scene load; Unity stores and re-applies when managers exist.
3. Swift sends **`ApplyGuidance`** + **`BeginScanScene`**.
4. Unity shows the **mode menu**.
5. **AR Live Scan** — shared guidance UI + 2 s verify polling (raw model + optional YOLO overlay).
6. **AR Capturing** — static capture UI; JPEG returns to Swift for body-part upload.
7. **Cancel** (mode menu) — `NativeCaptureBridge.DeliverCancel()`.

Swift files:

- `UnityScanHostConfig.swift`, `UnityLiveScanNetworkConfigPayload.swift`
- `UnityFrameworkBridge.swift`, `ScanCoordinator.swift`
- `UnityLiveVerifyService.swift` — native URLSession verify **and live-session save** (bypasses UnityWebRequest on device)

## API contract

**Verify (every ~2 s):** `POST {baseUrl}/scans/verify-raw`

- **Body:** raw JPEG bytes (`Content-Type: image/jpeg`)
- **Headers:** `Authorization: Bearer <jwt>`, `X-Live-Scan-Poll: 1`, `X-Upload-Filename: live-frame.jpg`, `Accept: application/json`
- **Response fields used:** `raw_predicted_label`, `raw confidence (%)` (full frame), `detections[]` (YOLO box coords + EfficientNet label/confidence on each crop), `top_predictions` (when present)

Static multipart verify remains at `POST {baseUrl}/scans/verify` (multipart `image` + optional `body_part`).

**Save (on Stop & Save):** `POST {baseUrl}/scans/live-session` — JSON:

```json
{
  "predicted_label": "Melanoma, Skin Cancer, Nevi, and Moles",
  "confidence_percent": 91.2,
  "mode": "live_ar",
  "session_frame_count": 12
}
```

Requires JWT. Persists to `scan_records` with `scan_mode = live_ar` and `original_image_path = "(live-ar-session)"`.

**Current integrity limitation:** the save payload is client-asserted; the backend does not bind it to a server-issued verify result. A modified client can submit a recognized label/confidence without proving inference origin. Saved live-session rows are prototype/demo records and are **not suitable for trusted clinical records** until server-issued or signed inference proof is implemented.

Static captures saved via authenticated `/scans/verify` use `scan_mode = static_capture`.

## YOLO + classifier regions (backend)

Live AR uses a **two-stage** pipeline on each poll:

1. **YOLO** — finds where to look (normalized box on the 224×224 frame).
2. **EfficientNet-B0** — crops that region, resizes to 224×224, and classifies **what is inside the box**.

The status line shows the **full-image** classifier read. The orange overlay shows the **in-box** classifier read.

Enable in `backend/.env`:

```env
YOLO_DETECTION_ENABLED=true
# Production default when unset: runs/detect/train_tight/weights/best.pt
# Device trial (HPC full retrain): ../runs/detect/full/weights/best.pt @ conf 0.15
# YOLO_WEIGHTS_PATH=../runs/detect/full/weights/best.pt
# YOLO_CONFIDENCE_THRESHOLD=0.15
PRELOAD_YOLO_AT_STARTUP=true
```

Requires `ultralytics` (`pip install ultralytics`). When weights are missing or disabled, live verify still returns classifier output; Unity overlay stays empty.

## Device verification

1. Backend running with `run004.weights.h5`, optional YOLO weights, bound `0.0.0.0:8000`.
2. Re-export Unity → `./scripts/build-unity-framework.sh`.
3. Scheme **ARDermX-Unity** on a physical iPhone; `ARDERMX_API_BASE_URL` = Mac LAN IP.
4. Sign in → Scan → **Start AR scan** → **AR Live Scan**.
5. Point at skin; status updates (~0.5 s first poll, then every ~2 s): `Scanning... → Full image: {label} {confidence}%`; when YOLO finds a region, overlay shows `In box: {label} {confidence}%`.
6. Confirm the screening disclaimer remains centered and wrapped above the home indicator without covering Torch, Cancel, or **Stop & Save**; all three controls remain tappable.
7. Cancel to the mode menu and confirm the capture disclaimer is no longer visible.
8. Choose **AR Capturing** and confirm the same disclaimer remains visible without covering Torch, Gallery, Cancel, or Capture.
9. **Stop & Save** in Live AR → History shows **Live AR Scan**.

> **Known race (16 Jul 2026):** Stop & Save stops the outer poll coroutine but does not reliably cancel/drain the independently started verify request. A late result may arrive during or after session save/clear.

## Troubleshooting

| Symptom | Likely cause |
|---------|----------------|
| Stuck on `Scanning...` | API URL still `localhost` — rebuild after network-config fix; confirm Settings API URL |
| `Scanning... (waiting: …)` | Network/auth/backend error — check Xcode console `[LiveNetworkManager]` / `[UnityLiveVerifyService]` logs |
| Verify hangs then aborts | Watchdog timeout (30 s) — backend slow or unreachable; check Uvicorn logs |
| No detection boxes | YOLO disabled or weights missing — check `YOLO_DETECTION_ENABLED` and `runs/detect/train_tight/weights/best.pt` |
| Oversized boxes clipped | Expected — display clamp (65% max side) keeps pseudo-label boxes readable |
| Static buttons dead after mode pick | Stale Unity export — re-export + `build-unity-framework.sh` |
| Save hangs on "Saving best result..." | Stale export without native live-session bridge — re-export Unity + `build-unity-framework.sh`; confirm signed-in JWT |
| `Save failed: Authentication required` | Live-session save requires sign-in before starting live scan |
| Gallery visible in live mode | Stale export — `ScanCaptureUiStyler` presentation mode fix |

## Editor-only testing

Play `SkinScanScene` in Unity Editor: mode menu appears; live verify defaults to `http://localhost:8000/api/v1` unless `ARDERMX_API_BASE_URL` is set in the environment. Native URLSession bridge is iOS-only; Editor falls back to UnityWebRequest.
