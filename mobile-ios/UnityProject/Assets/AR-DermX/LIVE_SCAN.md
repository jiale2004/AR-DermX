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
| `LiveScanModels.cs` | `LiveScanResult` + FastAPI JSON parser |
| `LiveScanSceneBootstrap.cs` | **Builds and wires the whole feature at runtime** (no manual scene edits) |

## Scene wiring (automatic)

This feature follows the same runtime-construction convention as `ScanSceneBootstrap`.
`LiveScanSceneBootstrap` runs on `SkinScanScene` load (`RuntimeInitializeOnLoadMethod`,
after scene load) and:

1. Ensures an `EventSystem` exists.
2. Creates an overlay `LiveModeCanvas` (ScreenSpaceOverlay, sortingOrder 100, 1080×1920 scaler).
3. Builds `ModeSelectionUI` (title, subtitle, **AR Live Scan** + **AR Capturing** buttons).
4. Builds `LiveScanUI` (center reticle, status label, **Stop Scan & Save** button — hidden until live mode).
5. Creates an inactive `LiveScanSystems` GameObject, attaches `LiveNetworkManager`,
   `LiveScanUIManager`, `ARLiveScanManager`, `ARModeSelector`, calls their `Bind(...)`
   hooks with the built UI, then activates it so `Awake()` wiring runs after binding.

Resulting runtime hierarchy:

```text
SkinScanScene
├── XR Origin / AR Session          (unchanged)
├── ScanGuidanceUI                  (existing static capture UI — toggled by ARModeSelector)
├── ScanController                  (existing — created by ScanSceneBootstrap)
├── LiveModeCanvas                  (built at runtime)
│   ├── ModeSelectionUI             (title + subtitle + 2 buttons; shown on entry)
│   └── LiveScanUI                  (reticle + status + Stop & Save; hidden until live)
└── LiveScanSystems                 (ARModeSelector, ARLiveScanManager, LiveNetworkManager, LiveScanUIManager)
```

No Inspector wiring is required. To customize, edit constants/colors in
`LiveScanSceneBootstrap` or set `[SerializeField]` defaults on the managers.

## API contract

**Verify (every 2 s):** `POST {baseUrl}/scans/verify` — multipart `image` only (raw model).

**Save (on stop):** `POST {baseUrl}/scans/live-session` — JSON body with highest-confidence session frame. Implemented in `backend/app/api/v1/scan.py`.

Request body:

```json
{
  "predicted_label": "Melanoma, Skin Cancer, Nevi, and Moles",
  "confidence_percent": 91.2,
  "mode": "live_ar",
  "session_frame_count": 12
}
```

Response: `{ saved, detail, scan_id, predicted_label, disease_code, confidence_percent }`.

Persistence requires a JWT (`get_optional_current_user`). Without a token the endpoint
returns `saved: false` (prototype-friendly). Live records use `original_image_path =
"(live-ar-session)"` since live mode does not store frame images.

Set `m_apiBaseUrl` (default `http://localhost:8000/api/v1`) and optional `m_bearerToken` for authenticated save.

## Swift host note

The existing hybrid app routes static capture networking through Swift. Live mode currently uses Unity `UnityWebRequest` as specified for the prototype. For production TLS/JWT, pass `apiBaseUrl` and token from Swift via `SwiftBridgeHost` into `ARLiveScanManager.ConfigureNetwork(...)`.

## Swift host interaction

The hybrid app currently triggers the **static** flow from Swift via
`SwiftBridgeHost.BeginCaptureFlow` → `SkinCaptureController.BeginCapture`. The mode
menu coexists with this: choosing **AR Capturing** re-shows `ScanGuidanceUI`. If the
Swift host should auto-route to a mode (or pass JWT/base URL), call
`ARLiveScanManager.ConfigureNetwork(apiBaseUrl, bearerToken)` and
`ARModeSelector.Instance.SelectLiveScanMode()` from a new `SwiftBridgeHost` message.

## Next steps (awaiting instructions)

1. ~~Implement FastAPI `POST /api/v1/scans/live-session` persistence.~~ Done.
2. Optional: bridge live save through Swift + JWT instead of Unity auth header.
3. Optional: add a Swift `UnityBridge` message to preselect live mode and pass API config.
4. Re-export Unity to iOS and run `build-unity-framework.sh` after verifying in the Editor.
