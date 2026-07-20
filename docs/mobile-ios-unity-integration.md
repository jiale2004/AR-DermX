# Unity + Xcode integration (iOS only)

This guide connects the Unity AR capture module (`mobile-ios/UnityProject`) to the
native Swift host (`mobile-ios/NativeApp`) using **Unity as a Library**.

## Architecture

```text
ARDermX (Swift)  --loads-->  UnityFramework.framework
       |                              |
       |  sendMessageToGO             |  SkinScanScene (mode menu + guidance UI)
       v                              v
 UnityFrameworkBridge            ARDermXNativeBridge.mm
       ^                              |
       |  NSNotificationCenter       |  JPEG bytes (static capture only)
       +------------------------------+
```

Swift owns networking for **static capture** (JPEG + body part → verify). Unity performs **live AR verify** and **live-session save** via native iOS URLSession (`UnityLiveVerifyService`, `NativeLiveVerifyBridge`) using JWT/API URL passed from Swift. Live verify polls `POST /scans/verify-raw` every ~2 s (`X-Live-Scan-Poll: 1`, no `body_part`). Live responses use a **two-stage** pipeline: YOLO localizes a box; EfficientNet classifies each crop (`detections[]`). Status line shows full-frame classifier; overlay shows in-box classifier. Stop & Save → `POST /scans/live-session` (native bridge with 30 s watchdog).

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

> **Known generator limitation (16 Jul 2026):** a project generated from `project.unity.yml` currently applies the prebuilt Unity framework dependency to all configurations, so the `ARDermX` scheme in that generated project is not reliably Swift-only. Run `xcodegen generate --spec project.yml` for Swift-only work, or use `ARDermX-Unity` with the prebuilt framework. A configuration-safe split is pending.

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

## Step 7 — Test end-to-end (static capture + anatomical priors)

1. Start backend: `uvicorn main:app --reload --host 0.0.0.0 --port 8000`
2. Confirm **`backend/models/run004.weights.h5`** is present (or set `H5_WEIGHTS_FILE` in `.env`).
3. On iPhone, set scheme env `ARDERMX_API_BASE_URL` to your Mac LAN IP (not `127.0.0.1`).
4. Sign in → **Scan** → **Start AR scan**.
5. Unity shows the **mode menu** → choose **AR Capturing**.
6. Confirm the persistent screening disclaimer is centered and wrapped above the iPhone bottom safe area, does not cover Torch, Gallery, Cancel, or Capture, and does not block taps.
7. Tap **Capture** (or **Gallery** for photo library). If lighting or distance looks suboptimal, a reminder popup appears — choose **Continue** to capture anyway, or **Cancel**. Unity focus gating is disabled; web/gallery uploads still use backend quality checks.
8. Swift shows **“Where on the body is this?”** — select a zone or **Not sure — skip**.
9. Swift uploads JPEG + `body_part` to `POST /api/v1/scans/verify`.
10. Result screen shows: **Original scan**, **Grad-CAM explainability**, adjusted diagnosis, top-3 alternatives, low-confidence warning when appropriate.

Feature reference: [`anatomical-prior-filtering.md`](anatomical-prior-filtering.md)

## Step 8 — Test Live AR Scan (raw model, no body part)

1. Same backend and LAN URL as Step 7.
2. Sign in → **Scan** → **Start AR scan** → **AR Live Scan**.
3. Shared guidance UI appears (distance, lighting, torch, targeting frame). Gallery is hidden.
4. Confirm the same persistent screening disclaimer is centered and wrapped above the bottom safe area without covering or blocking Torch, Cancel, or **Stop & Save**.
5. Status line updates every ~2 s: `Scanning... → {label}: {confidence}%` (raw model fields).
6. Cancel to the mode menu and confirm the capture disclaimer is hidden; re-enter Live AR to continue.
7. Tap red **Stop & Save** → `POST /api/v1/scans/live-session` (requires sign-in).
8. **History** shows the record as **Live AR Scan**.

**Known Stop & Save race:** `ARLiveScanManager` starts the verify coroutine independently, while `StopPolling()` only stops the outer poll loop. A late response can mutate the session while the best result is being saved/cleared. This remains pending in [`cross-stack-review-2026-07-16.md`](cross-stack-review-2026-07-16.md).

Feature reference: [`../mobile-ios/UnityProject/Assets/AR-DermX/LIVE_SCAN.md`](../mobile-ios/UnityProject/Assets/AR-DermX/LIVE_SCAN.md)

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
| Live AR stuck on `Scanning...` | Confirm `ARDERMX_API_BASE_URL` is Mac LAN IP; check Xcode for `[LiveNetworkManager]` errors; re-export after network-config fixes |
| Static / live buttons unresponsive | Re-export Unity; overlay gate + UI lookup fixes require fresh framework |
| Gallery not opening (static) | Rebuild iOS app after `GalleryImagePickerCoordinator` presenter fix |

## Key source files

| File | Role |
|------|------|
| `NativeApp/ARDermX/UnityBridge/UnityFrameworkBridge.swift` | Swift-side Unity loader; sends config + `BeginScanScene` |
| `NativeApp/ARDermX/UnityBridge/UnityRuntimeController.swift` | Unity runtime lifecycle; embedded presentation VC |
| `NativeApp/ARDermX/UnityBridge/UnityScanHostConfig.swift` | API URL + JWT passed into Unity |
| `NativeApp/ARDermX/UnityBridge/GalleryImagePickerCoordinator.swift` | Photo library picker for static gallery button |
| `NativeApp/ARDermX/Features/History/ScanHistoryView.swift` | `/me/scans` list + `UserScanDetailView`; live vs static labels |
| `NativeApp/ARDermX/Features/Scan/BodyPartSelectionView.swift` | Post-capture anatomical zone picker (static path) |
| `NativeApp/ARDermX/Features/Scan/ScanResultView.swift` | Original + Grad-CAM + top-3 + low-confidence UI |
| `UnityProject/Assets/AR-DermX/Scripts/SwiftBridgeHost.cs` | Receives guidance + network config from Swift |
| `UnityProject/Assets/AR-DermX/Scripts/ARModeSelector.cs` | Mode menu (Live AR vs static) |
| `UnityProject/Assets/AR-DermX/Scripts/ARLiveScanManager.cs` | Live frame polling loop |
| `UnityProject/Assets/AR-DermX/Scripts/LiveNetworkManager.cs` | Verify + live-session HTTP (native URLSession on device) |
| `UnityProject/Assets/AR-DermX/Scripts/NativeLiveVerifyBridge.cs` | P/Invoke bridge for live verify **and live-session save** |
| `UnityProject/Assets/AR-DermX/Scripts/SkinCaptureController.cs` | Shared AR guidance + static capture |
| `UnityProject/Assets/AR-DermX/Scripts/SkinDistanceEstimator.cs` | Environment depth + raycast distance (3–80 cm) |
| `UnityProject/Assets/AR-DermX/Plugins/iOS/ARDermXNativeBridge.mm` | Posts capture / gallery request to Swift |
