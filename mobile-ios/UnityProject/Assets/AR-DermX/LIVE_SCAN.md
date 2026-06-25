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

## Recommended Canvas hierarchy

```text
SkinScanScene
├── XR Origin / AR Session          (unchanged)
├── ScanGuidanceUI                  (existing static capture UI — ARModeSelector toggles this)
├── ModeSelectionUI                 (NEW — active on scene entry)
│   ├── Panel
│   ├── TitleText                   "Choose scan mode"
│   ├── LiveScanButton              → ARModeSelector.m_liveScanButton
│   └── StaticCaptureButton         → ARModeSelector.m_staticCaptureButton
├── LiveScanUI                      (NEW — hidden until live mode)
│   ├── ReticleImage                (center circle, raycastTarget = false)
│   ├── StatusLabel                 (TMP) "Scanning... -> Psoriasis: 92%"
│   └── StopAndSaveButton           "Stop Scan & Save"
└── LiveScanSystems                 (NEW empty GameObject)
    ├── ARModeSelector
    ├── ARLiveScanManager
    ├── LiveNetworkManager
    └── LiveScanUIManager
```

Wire `ARModeSelector`:

- `m_modeSelectionRoot` → `ModeSelectionUI`
- `m_staticCaptureRoot` → `ScanGuidanceUI`
- `m_liveScanManager` / `m_liveScanUiManager` / `m_skinCaptureController` → components on scene

Wire `LiveScanUIManager`:

- `m_liveRoot` → `LiveScanUI`
- `m_reticleImage` → `ReticleImage`
- `m_statusLabel` → `StatusLabel`
- `m_stopAndSaveButton` → `StopAndSaveButton`

## API contract

**Verify (every 2 s):** `POST {baseUrl}/scans/verify` — multipart `image` only (raw model).

**Save (on stop):** `POST {baseUrl}/scans/live-session` — JSON body with highest-confidence session frame. **Backend endpoint not implemented yet**; configure `m_savePath` on `LiveNetworkManager` when ready.

Set `m_apiBaseUrl` (default `http://localhost:8000/api/v1`) and optional `m_bearerToken` for authenticated save.

## Swift host note

The existing hybrid app routes static capture networking through Swift. Live mode currently uses Unity `UnityWebRequest` as specified for the prototype. For production TLS/JWT, pass `apiBaseUrl` and token from Swift via `SwiftBridgeHost` into `ARLiveScanManager.ConfigureNetwork(...)`.

## Next steps (awaiting instructions)

1. Build `ModeSelectionUI` + `LiveScanUI` in SkinScanScene.
2. Implement FastAPI `POST /api/v1/scans/live-session` persistence.
3. Optional: bridge live save through Swift + JWT instead of Unity auth header.
