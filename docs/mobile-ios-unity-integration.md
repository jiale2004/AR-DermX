# Unity + Xcode integration (iOS only)

This guide connects the Unity AR capture module (`mobile-ios/UnityProject`) to the
native Swift host (`mobile-ios/NativeApp`) using **Unity as a Library**.

## Architecture

```text
ARDermX (Swift)  --loads-->  UnityFramework.framework
       |                              |
       |  sendMessageToGO             |  SkinScanScene + SkinCaptureController
       v                              v
 UnityFrameworkBridge            ARDermXNativeBridge.mm
       ^                              |
       |  NSNotificationCenter       |  JPEG bytes
       +------------------------------+
```

Swift owns networking. Unity only captures and returns a JPEG.

## Prerequisites

- Unity **6000.4.3f1** with **iOS Build Support**
- Xcode with an Apple Developer signing team
- Physical **iPhone** (iOS 15+, ARKit)
- XcodeGen: `brew install xcodegen`
- CocoaPods: `sudo gem install cocoapods`

## Step 1 — Configure Unity (once)

In Unity **Player Settings → iOS**:

| Setting | Value |
|---------|--------|
| Bundle Identifier | `com.ardermx.unity` |
| Minimum iOS Version | `15.0` |
| Requires ARKit support | Enabled |
| Camera Usage Description | Set |
| Automatic Signing + Team | Your Apple team |

**Edit → Project Settings → XR Plug-in Management → iOS**: enable **ARKit** only.

## Step 2 — Wire SkinScanScene in Unity

1. Open `Assets/AR-DermX/Scenes/SkinScanScene.unity`.
2. Select the root object that owns your scan UI (or create **`ScanController`** empty object).
3. **Add Component → Skin Capture Controller** (`ARDermX.UnityBridge`).
4. Drag references in the Inspector:
   - `Distance Label`, `Lighting Label`, `Distance_Slider`
   - `Capture`, `TorchButton`, `Cancel`
   - `XR Origin` → **AR Raycast Manager**
   - **AR Camera Manager** on the AR camera
   - **Main Camera** as capture camera
5. Ensure **XR Origin** has **AR Raycast Manager** attached.
6. Save the scene.

`SwiftBridgeHost` is created automatically at runtime — no manual GameObject required.

## Step 3 — Export Unity to iOS (required before Xcode can link UnityFramework)

**This step must complete first.** Without `mobile-ios/Builds/iOS/Unity-iPhone.xcodeproj`,
Xcode will fail with `Framework 'UnityFramework' not found`.

**Important:** `build-unity-framework.sh` only recompiles the *existing* Unity export via Xcode.
It does **not** compile C# changes from `UnityProject/Assets`. After editing Unity scripts,
you must re-export from the Unity Editor before running the shell script.

1. **File → Build Settings → iOS → Switch Platform**
2. Confirm **`SkinScanScene`** is the only enabled scene.
3. **Build** to:

```text
mobile-ios/Builds/iOS/
```

4. Sanity check: open `Unity-iPhone.xcodeproj` and run on your iPhone. You should see the live camera and UI.
5. If distance guidance still shows values like `40297 cm`, you are almost certainly running a stale export — repeat this step.

## Step 4 — Generate the Swift project (after Unity export exists)

```bash
cd mobile-ios/NativeApp
chmod +x scripts/prepare-unity-integration.sh
./scripts/prepare-unity-integration.sh
open ARDermX.xcworkspace   # or ARDermX.xcodeproj if CocoaPods is not installed
```

Use scheme **`ARDermX-Unity`** when testing embedded Unity.

Use scheme **`ARDermX`** (default `project.yml`) for Swift-only development without Unity linked.

## Step 5 — Merge Xcode projects in the workspace

1. In **ARDermX.xcworkspace**, **File → Add Files to "ARDermX"…**
2. Add `mobile-ios/Builds/iOS/Unity-iPhone.xcodeproj` (reference only).
3. Select **ARDermX** target → **General → Frameworks, Libraries, and Embedded Content**.
4. Add **`UnityFramework.framework`** (from Unity-iPhone → Products).
5. Set embed to **Embed & Sign**.
6. **Build Phases → Target Dependencies** → add **UnityFramework**.

### Data folder target membership

1. Select **`Data`** under Unity-iPhone in the navigator.
2. **File Inspector → Target Membership**: check **UnityFramework**, uncheck **Unity-iPhone**.

## Step 6 — Build order (first time)

ARDermX links a **prebuilt** `UnityFramework.framework` — do not rebuild Unity inside the ARDermX workspace (causes `il2cpp.a` linker errors in DerivedData).

```bash
# 1) Re-export from Unity Editor to mobile-ios/Builds/iOS/  (required after C# edits)
# 2) Then rebuild the embedded framework:
cd mobile-ios/NativeApp
./scripts/build-unity-framework.sh    # builds to Builds/iOS/Build/Products/Debug-iphoneos/
open ARDermX.xcworkspace
```

In Xcode:

1. Scheme: **ARDermX-Unity** (not `UnityFramework` or `Unity-iPhone`)
2. Configuration: **Debug-Unity**
3. Destination: physical iPhone
4. **Product → Run** (Cmd+R)

If Xcode reports **No such module UnityFramework**, run `build-unity-framework.sh` again and confirm the prebuild script passes in the ARDermX target build log.

## Step 7 — Test end-to-end (anatomical priors + Grad-CAM)

1. Start backend: `uvicorn main:app --reload --host 0.0.0.0 --port 8000`
2. Confirm **`backend/models/run004.weights.h5`** is present (or set `H5_WEIGHTS_FILE` in `.env`).
3. On iPhone, set scheme env `ARDERMX_API_BASE_URL` to your Mac LAN IP (not `127.0.0.1`).
4. Sign in → **Scan** → **Start AR capture**.
5. Unity opens full-screen with AR guidance.
6. When distance and lighting are OK, tap **Capture**.
7. Swift shows **“Where on the body is this?”** — select a zone (e.g. Face, Legs / Feet) or **Not sure — skip**.
8. Swift uploads JPEG + `body_part` to `POST /api/v1/scans/verify`.
9. Result screen shows: **Original scan**, **Grad-CAM explainability**, adjusted diagnosis, top-3 alternatives, low-confidence warning when appropriate.

Feature reference: [`anatomical-prior-filtering.md`](anatomical-prior-filtering.md)

## Re-export after Unity changes

Each Unity rebuild overwrites `mobile-ios/Builds/iOS/`. After re-export:

1. Run `./scripts/prepare-unity-integration.sh`
2. Run `./scripts/build-unity-framework.sh`
3. Re-check **Data → UnityFramework** target membership if runtime metadata is missing.
4. Run scheme **ARDermX-Unity** (do not build UnityFramework from workspace).

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `il2cpp.a: no such file or directory` in DerivedData | You built **UnityFramework** inside the workspace. Run `./scripts/build-unity-framework.sh`, then **ARDermX-Unity** only |
| `AR capture is not yet available` | Use **ARDermX-Unity** scheme; confirm UnityFramework is embedded |
| Grad-CAM not showing on result screen | Rebuild iOS app after backend fix; run a **new** scan; check API returns `gradcam_image_base64` |
| Black camera / black screen | Remove extra standalone **Camera**; use **Main Camera** under XR Origin only; see Unity AR Mobile template cleanup |
| Crash on launch | Fix **Data** target membership |
| API upload fails on device | Use Mac LAN IP in `ARDERMX_API_BASE_URL` |
| Capture never returns | Confirm `SkinCaptureController` references are wired in SkinScanScene |
| Distance shows absurd values (e.g. 40297 cm) | Re-export from Unity Editor — C# scripts are newer than export; `build-unity-framework.sh` prints a warning |

## Key source files

| File | Role |
|------|------|
| `NativeApp/ARDermX/UnityBridge/UnityFrameworkBridge.swift` | Swift-side Unity loader |
| `NativeApp/ARDermX/UnityBridge/UnityRuntimeController.swift` | Unity runtime lifecycle |
| `NativeApp/ARDermX/Features/History/ScanHistoryView.swift` | `/me/scans` list + `UserScanDetailView` drill-down |
| `NativeApp/ARDermX/Features/Scan/BodyPartSelectionView.swift` | Post-capture anatomical zone picker |
| `NativeApp/ARDermX/Features/Scan/ScanResultView.swift` | Original + Grad-CAM + top-3 + low-confidence UI |
| `NativeApp/ARDermX/Models/ScanModels.swift` | `BodyPart`, `ScanVerifyResponse`, `PredictionItem` |
| `UnityProject/Assets/AR-DermX/Scripts/SwiftBridgeHost.cs` | Receives guidance from Swift |
| `UnityProject/Assets/AR-DermX/Scripts/SkinCaptureController.cs` | AR guidance + capture |
| `UnityProject/Assets/AR-DermX/Scripts/SkinDistanceEstimator.cs` | Environment depth + raycast distance (3–80 cm) |
| `UnityProject/Assets/AR-DermX/Scripts/ArScreenCoordinateMapper.cs` | UI screen point → AR raycast coordinates |
| `UnityProject/Assets/AR-DermX/Plugins/iOS/ARDermXNativeBridge.mm` | Posts capture to Swift |
