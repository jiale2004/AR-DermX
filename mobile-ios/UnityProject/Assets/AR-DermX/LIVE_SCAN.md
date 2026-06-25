# Live AR Scan (Unity)

Continuous raw-model inference mode for AR-DermX. Demonstrates EfficientNet-B0 predictions **without** body-part priors or static capture — one frame every 2 seconds via `POST /api/v1/scans/verify` (no `body_part` field).

## Scripts

| Script | Role |
|--------|------|
| `ARModeSelector.cs` | Mode menu: **AR Live Scan** vs **AR Capturing** (existing static flow) |
| `ARLiveScanManager.cs` | 2 s frame poller, coordinates encoder + network + UI |
| `LiveNetworkManager.cs` | `UnityWebRequest` verify + session list + best-result save |
| `LiveScanUIManager.cs` | Reticle, status text, **Stop Scan & Save** button |
| `LiveCpuImageEncoder.cs` | `XRCpuImage` → 224×224 JPEG |
| `LiveScanModels.cs` | `LiveScanResult` + FastAPI JSON parsers |
| `LiveScanNetworkConfig.cs` | Host config DTO (`apiBaseUrl`, `bearerToken`) |
| `LiveScanSceneBootstrap.cs` | Builds and wires UI + managers at runtime |
| `SwiftBridgeHost.cs` | Receives Swift messages: config, mode menu, static capture |

## Scene wiring (automatic)

`LiveScanSceneBootstrap` runs on `SkinScanScene` load and builds:

- `LiveModeCanvas` → `ModeSelectionUI` + `LiveScanUI`
- `LiveScanSystems` → managers + `ARModeSelector`

No manual Inspector wiring is required.

## Swift host integration

When the user taps **Start AR scan** in the native app:

1. Swift loads Unity (`UnityFrameworkBridge`).
2. Swift sends `ConfigureLiveScanNetwork` with JWT + API base URL.
3. Swift sends `ApplyGuidance` + `BeginScanScene`.
4. Unity shows the mode menu.
5. **Live AR Scan** — Unity polls verify every 2 s (raw model only).
6. **AR Capturing** — Unity starts the existing static capture UI; JPEG returns to Swift for body-part upload.
7. **Cancel** — returns to Swift via `NativeCaptureBridge.DeliverCancel()`.

Swift files:

- `UnityScanHostConfig.swift`
- `UnityLiveScanNetworkConfigPayload.swift`
- `UnityFrameworkBridge.swift` (sends Unity messages)
- `ScanCoordinator.swift` (passes JWT from Keychain)

## API contract

**Verify (every 2 s):** `POST {baseUrl}/scans/verify` — multipart `image` only.

**Save (on stop):** `POST {baseUrl}/scans/live-session` — JSON:

```json
{
  "predicted_label": "Melanoma, Skin Cancer, Nevi, and Moles",
  "confidence_percent": 91.2,
  "mode": "live_ar",
  "session_frame_count": 12
}
```

Requires JWT. Persists to `scan_records` with `scan_mode = live_ar` and `original_image_path = "(live-ar-session)"`.

Static captures saved via `/scans/verify` use `scan_mode = static_capture`.

## Device verification

1. Backend running with `run004.weights.h5`.
2. Re-export Unity → `./scripts/build-unity-framework.sh`.
3. Run scheme **ARDermX-Unity** on a physical iPhone.
4. Sign in → Scan → **Start AR scan** → pick **AR Live Scan**.
5. Point at skin; status updates every ~2 s with disease + confidence.
6. **Stop Scan & Save** → record appears in History as **Live AR Scan**.

## Editor-only testing

Play `SkinScanScene` in Unity Editor: mode menu appears; live verify calls use `http://localhost:8000/api/v1` unless `ARDERMX_API_BASE_URL` is set in the environment.
