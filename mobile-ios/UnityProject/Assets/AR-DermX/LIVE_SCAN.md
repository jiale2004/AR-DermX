# Live AR Scan (Unity)

Continuous **raw-model** inference mode for AR-DermX. Demonstrates EfficientNet-B0 (Run 004) **without** body-part priors — one frame every ~2 seconds via `POST /api/v1/scans/verify` (multipart `image` only, no `body_part` field).

Static **AR Capturing** remains the anatomical-prior path: Unity returns a JPEG to Swift → body-part picker → Swift uploads with `body_part`.

## Scripts

| Script | Role |
|--------|------|
| `ARModeSelector.cs` | Mode menu: **AR Live Scan** vs **AR Capturing** |
| `ARLiveScanManager.cs` | Frame poller (~2 s), coordinates encoder + network + UI |
| `LiveNetworkManager.cs` | `UnityWebRequest` verify + in-memory session + `live-session` save |
| `LiveScanUIManager.cs` | Routes status text to shared `ScanGuidanceUI` |
| `LiveCpuImageEncoder.cs` | `XRCpuImage` → 224×224 JPEG |
| `LiveScanModels.cs` | `LiveScanResult` + FastAPI JSON parsers (`raw_predicted_label`, `raw confidence (%)`) |
| `LiveScanNetworkConfig.cs` | Host config DTO (`apiBaseUrl`, `bearerToken`) |
| `LiveScanSceneBootstrap.cs` | Builds mode menu + wires managers at runtime |
| `LiveModeOverlayGate.cs` | Disables overlay canvas during static capture (input routing) |
| `ScanSceneUiLookup.cs` | Finds UI objects when `ScanGuidanceUI` is inactive |
| `ScanGuidanceUiMode.cs` | Static vs live presentation enum |
| `SwiftBridgeHost.cs` | Swift messages: config, mode menu, static/live start |
| `SkinCaptureController.cs` | Shared distance/lighting/torch guidance; live **Stop & Save** on capture button |

## UI (shared with static capture)

Live AR reuses **`ScanGuidanceUI`** from `SkinScanScene` (not a separate minimal overlay):

| Element | Live AR | Static capture |
|---------|---------|----------------|
| Targeting frame + instruction | Yes | Yes |
| Distance + lighting guidance | Yes | Yes |
| Torch | Yes | Yes |
| Cancel | Yes (returns to mode menu) | Yes (returns to Swift) |
| Gallery | **Hidden** | Yes (photo library → Swift) |
| Centre button | **Stop & Save** (red) | Capture (shutter) |
| Status line | `LiveScanStatusLabel` — rolling inference text | — |

`ScanCaptureUiStyler` respects `ScanGuidanceUiMode` so gallery is not shown/restyled in live mode.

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
5. **AR Live Scan** — shared guidance UI + 2 s verify polling (raw model).
6. **AR Capturing** — static capture UI; JPEG returns to Swift for body-part upload.
7. **Cancel** (mode menu) — `NativeCaptureBridge.DeliverCancel()`.

Swift files:

- `UnityScanHostConfig.swift`, `UnityLiveScanNetworkConfigPayload.swift`
- `UnityFrameworkBridge.swift`, `ScanCoordinator.swift`

## API contract

**Verify (every ~2 s):** `POST {baseUrl}/scans/verify` — multipart field `image` only. Response fields used: `raw_predicted_label`, `raw confidence (%)` (falls back to adjusted fields when identical).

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

Static captures saved via authenticated `/scans/verify` use `scan_mode = static_capture`.

## Device verification

1. Backend running with `run004.weights.h5`, bound `0.0.0.0:8000`.
2. Re-export Unity → `./scripts/build-unity-framework.sh`.
3. Scheme **ARDermX-Unity** on a physical iPhone; `ARDERMX_API_BASE_URL` = Mac LAN IP.
4. Sign in → Scan → **Start AR scan** → **AR Live Scan**.
5. Point at skin; status updates (~0.5 s first poll, then every ~2 s): `Scanning... → {label}: {confidence}%`.
6. **Stop & Save** → History shows **Live AR Scan**.

## Troubleshooting

| Symptom | Likely cause |
|---------|----------------|
| Stuck on `Scanning...` | API URL still `localhost` — rebuild after network-config fix; confirm Settings API URL |
| `Scanning... (waiting: …)` | Network/auth/backend error — check Xcode console `[LiveNetworkManager]` logs |
| Static buttons dead after mode pick | Stale Unity export — re-export + `build-unity-framework.sh` |
| Gallery visible in live mode | Stale export — `ScanCaptureUiStyler` presentation mode fix |

## Editor-only testing

Play `SkinScanScene` in Unity Editor: mode menu appears; live verify defaults to `http://localhost:8000/api/v1` unless `ARDERMX_API_BASE_URL` is set in the environment.
