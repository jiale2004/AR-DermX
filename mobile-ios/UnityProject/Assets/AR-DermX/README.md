# AR-DermX Unity assets layout

Only **`Assets/AR-DermX/`** is project-owned. Everything else is Unity engine,
template, or sample content.

## Expected directory map

```text
Assets/
├── AR-DermX/                    ← YOUR code, scenes, plugins (keep here)
│   ├── Scenes/
│   │   └── SkinScanScene.unity  ← only scene in iOS build
│   ├── Scripts/
│   │   ├── SwiftBridgeHost.cs
│   │   ├── SkinCaptureController.cs
│   │   ├── SkinDistanceEstimator.cs
│   │   ├── ArScreenCoordinateMapper.cs
│   │   ├── ScanSceneBootstrap.cs
│   │   ├── LiveScanSceneBootstrap.cs
│   │   ├── ARModeSelector.cs
│   │   ├── ARLiveScanManager.cs
│   │   ├── LiveNetworkManager.cs
│   │   ├── NativeLiveVerifyBridge.cs
│   │   ├── LiveDetectionOverlay.cs
│   │   ├── LiveCpuImageEncoder.cs
│   │   ├── LiveModeOverlayGate.cs
│   │   ├── ScanSceneUiLookup.cs
│   │   ├── NativeCaptureBridge.cs
│   │   └── CaptureGuidancePayload.cs
│   ├── Plugins/
│   │   └── iOS/
│   │       └── ARDermXNativeBridge.mm
│   ├── LIVE_SCAN.md               ← Live AR Scan feature reference
│   ├── UI/                        ← optional prefabs (fonts, sprites, panels)
│   └── Prefabs/                   ← optional reusable prefabs
│
├── XR/                          ← required ARKit / simulation settings (do not delete)
├── Settings/                    ← URP render pipeline assets (required)
├── TextMesh Pro/                ← UI font engine (required for TMP labels)
├── AppIcons/                    ← iOS app icon source images
│
└── Scenes/
    └── SampleScene.unity        ← old template scene (not in build; can delete)
```

## Current status (audit)

| Location | Status | Action |
|----------|--------|--------|
| `AR-DermX/Scripts/` | OK — capture, live-scan, YOLO overlay | Re-export after C# edits |
| `AR-DermX/Plugins/iOS/` | OK — native bridge present | None |
| `AR-DermX/Scenes/SkinScanScene.unity` | OK — active build scene | Open and verify in Play mode |
| `AR-DermX/LIVE_SCAN.md` | Live AR feature doc | Keep updated with API/flow changes |
| `AR-DermX/UI/` | Empty folder | Use later for UI prefabs/sprites |
| `AR-DermX/Prefabs/` | Empty folder | Use later for reusable objects |
| `Scenes/SampleScene.unity` | Leftover template | Delete when comfortable |
| `MobileARTemplateAssets/` | Template clutter (~4.7 MB) | Ignore or delete later |
| `Samples/` | Demo clutter (~11 MB) | Ignore or delete later |
| `Settings/Project Configuration/` | Template scene copies | Ignore |

## SkinScanScene wiring

You do **not** need manual Inspector wiring for the first pass:

- `ScanSceneBootstrap` creates **`ScanController`** at runtime.
- `LiveScanSceneBootstrap` builds the **mode menu** and live-scan managers.
- `SkinCaptureController` auto-finds UI objects by name (via `ScanSceneUiLookup` when UI is inactive):
  `Distance Label`, `Lighting Label`, `Distance_Slider`, `Capture`, `GalleryButton`, `TorchButton`, `Cancel`
- `SwiftBridgeHost` is created automatically for Swift ↔ Unity messages.

Scene fixes already applied:

- Duplicate root **`Camera`** disabled (use **Main Camera** under **XR Origin** only).
- Build settings list only **`SkinScanScene`**.

## Hierarchy you should see in SkinScanScene

```text
SkinScanScene
├── AR Session
├── XR Origin (Mobile AR)
│   └── Camera Offset
│       └── Main Camera          ← AR camera feed
├── Directional Light
├── EventSystem
├── ScanGuidanceUI               ← shared static + live AR guidance
│   ├── LightingPanel
│   ├── GuidancePanel
│   ├── GalleryButton            ← static capture only (hidden in live)
│   ├── TorchButton
│   ├── Cancel
│   ├── Capture                  ← shutter (static) or Stop & Save (live)
│   └── DisclaimerPanel
└── Camera                       ← disabled (duplicate)
```

At runtime Unity also adds:

- `SwiftBridgeHost` (DontDestroyOnLoad)
- `ScanController` (with SkinCaptureController)
- `LiveModeCanvas` → `ModeSelectionUI`
- `LiveScanSystems` (managers + `ARModeSelector`)

## iOS-only note

Ignore Android-related packages in the Project window (`Android Logcat`, ARCore).
Only **ARKit** under **XR Plug-in Management → iOS** is required.

## Build: NUnit TypeDB warnings

If the iOS build log shows messages like `TypeDB: Class 'NUnit.Framework.Api.*' was already
registered`, that comes from Unity's Test Framework (`nunit.framework.dll`) being present as a
transitive dependency of URP Collections. **These are warnings, not errors** — the export can
still finish.

This project does not use Unity Test Runner in player builds. Dev-only meta-packages
(`com.unity.feature.development`, tutorial frameworks, etc.) were removed from
`Packages/manifest.json` to reduce noise. After changing packages, reopen the project and let
Package Manager resolve dependencies before building again.

## Related docs

- Live AR Scan: `LIVE_SCAN.md` (this folder)
- Unity ↔ Xcode integration: `docs/mobile-ios-unity-integration.md`
- Swift host app: `mobile-ios/NativeApp/README.md`
- Supervisor logbook: `docs/supervisor-progress-report.md`
