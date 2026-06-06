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

1. **File → Build Settings → iOS → Switch Platform**
2. Confirm **`SkinScanScene`** is the only enabled scene.
3. **Build** to:

```text
mobile-ios/Builds/iOS/
```

4. Sanity check: open `Unity-iPhone.xcodeproj` and run on your iPhone. You should see the live camera and UI.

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

If Xcode reports **No such module UnityFramework**:

1. Build **UnityFramework** target (Cmd+B)
2. Build **Unity-iPhone** target
3. Run scheme **ARDermX-Unity** on your iPhone

## Step 7 — Test end-to-end

1. Start backend: `uvicorn main:app --reload --host 0.0.0.0 --port 8000`
2. Confirm **`backend/models/run004.weights.h5`** is present (or set `H5_WEIGHTS_FILE` in `.env`).
3. On iPhone, set scheme env `ARDERMX_API_BASE_URL` to your Mac LAN IP (not `127.0.0.1`).
4. Sign in → **Scan** → **Start AR capture**.
5. Unity opens full-screen with AR guidance.
6. When distance and lighting are OK, tap **Capture**.
7. Swift receives the JPEG and uploads to `POST /api/v1/scans/verify` (10-class Run 004 labels in the JSON response).

## Re-export after Unity changes

Each Unity rebuild overwrites `mobile-ios/Builds/iOS/`. After re-export:

1. Re-check **Data → UnityFramework** target membership.
2. Build **UnityFramework**, then **ARDermX-Unity**.

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `AR capture is not yet available` | Use **ARDermX-Unity** scheme; confirm UnityFramework is embedded |
| Black camera / black screen | Remove extra standalone **Camera**; use **Main Camera** under XR Origin only; see Unity AR Mobile template cleanup |
| Crash on launch | Fix **Data** target membership |
| API upload fails on device | Use Mac LAN IP in `ARDERMX_API_BASE_URL` |
| Capture never returns | Confirm `SkinCaptureController` references are wired in SkinScanScene |

## Key source files

| File | Role |
|------|------|
| `NativeApp/ARDermX/UnityBridge/UnityFrameworkBridge.swift` | Swift-side Unity loader |
| `NativeApp/ARDermX/UnityBridge/UnityRuntimeController.swift` | Unity runtime lifecycle |
| `UnityProject/Assets/AR-DermX/Scripts/SwiftBridgeHost.cs` | Receives guidance from Swift |
| `UnityProject/Assets/AR-DermX/Scripts/SkinCaptureController.cs` | AR guidance + capture |
| `UnityProject/Assets/AR-DermX/Plugins/iOS/ARDermXNativeBridge.mm` | Posts capture to Swift |
