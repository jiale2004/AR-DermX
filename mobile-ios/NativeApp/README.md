# AR-DermX Native iOS App (Swift + SwiftUI)

Native iOS application shell for **AR-DermX**. Implements the application
lifecycle, authentication, dashboard, scan history, and settings. The Unity AR
Foundation runtime in [`../UnityProject`](../UnityProject) is integrated later
as an **embedded library** that is only activated when the user triggers a
skin scan.

## Hybrid Architecture

| Concern                              | Owner                | Notes                                                                                |
| ------------------------------------ | -------------------- | ------------------------------------------------------------------------------------ |
| App lifecycle, navigation, chrome    | **Swift / SwiftUI**  | `ARDermXApp.swift`                                                                   |
| Authentication, JWT, Keychain        | **Swift**            | `Auth/`                                                                              |
| REST networking (`/api/v1/*`)        | **Swift**            | `Networking/` — static capture verify + history.                                     |
| Marketing-style home / dashboard UI  | **Swift / SwiftUI**  | `Features/Home`                                                                      |
| Scan history, disease info, settings | **Swift / SwiftUI**  | `Features/History` (`ScanHistoryView` + media replay detail), `Features/DiseaseInfo` (searchable encyclopedia), `Features/Settings` (profile editor), `Features/Consent` (`ConsentView`, `ConsentStore`) |
| AR capture experience                | **Unity (embedded)** | Mode menu: **Live AR Scan** or **AR Capturing**; returns JPEG to Swift (static only). |
| Live AR inference polling            | **Unity + Swift**    | `LiveNetworkManager` → `/scans/verify-raw` via native URLSession bridge (~2 s; JWT from Swift). |
| Static upload                        | **Swift**            | After static capture or gallery batch, uploads image (raw model when `ScanFeatureFlags.isBodyPartSelectionEnabled` is false). |
| Gallery batch upload (up to 100)     | **Swift**            | `ScanCoordinator.startGalleryUpload()` — concurrent uploads, progress + aggregated results.          |
| Anatomical prior + Grad-CAM display  | **Swift**            | `ScanResultView` (static path): adjusted diagnosis, top-3, Grad-CAM overlay, **triage badge**, PDF export via `ScanReportExporter`.         |

Unity is the **AR camera module**. Swift remains the primary API client; Unity additionally calls the verify endpoint during **Live AR Scan** only, using credentials passed at launch.

## Folder Layout

```text
mobile-ios/NativeApp/
├── README.md                      # this file
├── project.yml                    # XcodeGen spec — `xcodegen generate` produces ARDermX.xcodeproj
├── Podfile                        # CocoaPods (UnityFramework integration hook included)
├── .gitignore                     # Xcode / Swift / CocoaPods
├── ARDermX/                       # Application sources (added to Xcode app target)
│   ├── ARDermXApp.swift           # @main SwiftUI App
│   ├── Info.plist.snippets        # Required Info.plist keys (copy into your Xcode target)
│   ├── Configuration/             # APIConfig, AppEnvironment
│   ├── Networking/                # APIClient, APIError, HTTPMethod
│   ├── Models/                    # Codable DTOs matching backend Pydantic schemas
│   ├── Auth/                      # AuthService, AuthSession, KeychainStore
│   ├── Features/
│   │   ├── Splash/
│   │   ├── Auth/                  # LoginView, RegisterView
│   │   ├── Home/                  # HomeView (post-login)
│   │   ├── History/               # ScanHistoryView, UserScanDetailView
│   │   ├── DiseaseInfo/           # DiseaseInfoView
│   │   ├── Settings/              # SettingsView
│   │   └── Scan/                  # ScanLauncherView, BodyPartSelectionView, ScanResultView, BatchScanResultsView, ScanCoordinator
│   ├── UnityBridge/               # Protocol, factory, UnityFramework + no-op implementations
│   └── Resources/                 # BrandColors etc.
├── scripts/
│   └── prepare-unity-integration.sh  # XcodeGen + pod install when Builds/iOS exists
└── ARDermXTests/                  # Unit tests (stubs)
```

## Tech and Conventions

- **Language**: Swift 5.9+
- **UI**: SwiftUI (declarative; iOS 15+ baseline)
- **Networking**: `URLSession`, `Codable`, async/await
- **Auth storage**: Keychain (`kSecClassGenericPassword`)
- **Dependency manager**: **CocoaPods** (for `UnityFramework` integration later)
- **OOP**: All logic lives in classes / structs / protocols. No top-level free
  functions for product logic. Singletons used sparingly and only via
  dependency injection through `AppEnvironment`.
- **Style**: No emojis, no narrating comments. Comments explain non-obvious
  intent, trade-offs, or constraints.
- **Minimum iOS**: **15.0** (matches ARKit 6 / AR Foundation requirements).

## Creating the Xcode Project

The `.xcodeproj` is **not committed**. Instead, the project is defined in
[`project.yml`](project.yml) and generated by
[XcodeGen](https://github.com/yonaskolb/XcodeGen). This keeps the project file
reproducible and avoids merge conflicts inside `pbxproj`.

### One-time setup

```bash
brew install xcodegen
```

### Generate (or regenerate) the project

```bash
cd mobile-ios/NativeApp
xcodegen generate
```

This creates `ARDermX.xcodeproj` next to `project.yml`. Open it:

```bash
open ARDermX.xcodeproj
```

In Xcode:

- Select the **ARDermX** scheme.
- Select an iPhone Simulator (e.g. iPhone 15 Pro).
- Press ⌘R to build and run.

The XcodeGen spec already configures: SwiftUI iOS app target, `iOS 15.0`
deployment, tests target, bundle identifier `com.ardermx.ios`, the camera and
photo-library Info.plist keys, ATS `NSAllowsLocalNetworking`, and an
`ARDERMX_API_BASE_URL` environment variable on the Run scheme defaulting to
`http://localhost:8000/api/v1`.

### Manual fallback (no Homebrew / no XcodeGen)

1. **Xcode → File → New → Project…** → iOS → **App** → Next.
2. **Product Name**: `ARDermX`, **Interface**: SwiftUI, **Language**: Swift,
   **Include Tests**: yes. Save inside `mobile-ios/NativeApp/`. Uncheck
   "Create Git repository".
3. Delete the auto-created `ContentView.swift` and `ARDermXApp.swift`.
4. Drag `ARDermX/` and `ARDermXTests/` into Xcode (Create groups).
5. Set Deployment Target to **iOS 15.0**.
6. Add the Info.plist keys listed in `ARDermX/Info.plist.snippets`.

## CocoaPods and Unity export

When `mobile-ios/Builds/iOS/` exists (Unity **Build Settings → iOS → Build**), the [`Podfile`](Podfile) links **`UnityFramework`** automatically:

```bash
cd mobile-ios/NativeApp
pod install
open ARDermX.xcworkspace
```

Or run the full integration script (XcodeGen + pods):

```bash
cd mobile-ios/NativeApp
chmod +x scripts/prepare-unity-integration.sh
./scripts/prepare-unity-integration.sh
```

Full steps: [`docs/mobile-ios-unity-integration.md`](../../docs/mobile-ios-unity-integration.md). The Unity export folder is **gitignored** (~2 GB); each developer builds locally.

## Running and Testing in Xcode

- **Scheme `ARDermX`**: Swift-only; `NoOpUnityBridge` (capture shows placeholder error).
- **Scheme `ARDermX-Unity`**: embedded Unity AR (requires `Builds/iOS` + `pod install`).
- **Destination**: physical **iPhone** for AR (simulator for auth/UI only).
- **Run**: ⌘R | **Tests**: ⌘U

`AppEnvironment.makeDefault()` uses **`UnityBridgeFactory.makeBridge()`** — real Unity when the framework is linked, otherwise no-op.

> **Known build issue (16 Jul 2026):** after generating with `project.unity.yml`, the current project carries the Unity framework dependency into the documented Swift-only scheme. A generic `ARDermX` build attempted to build Unity and failed on `il2cpp.a`. Regenerate from `project.yml` for Swift-only work; do not assume both modes coexist correctly until the XcodeGen split is repaired.

## Configuring the API Base URL

Edit `Configuration/APIConfig.swift` or set the `ARDERMX_API_BASE_URL`
environment variable on the Xcode scheme (Edit Scheme → Run → Arguments).

When testing on a physical iPhone over LAN, point the app at the host
machine's IP and confirm Uvicorn is bound with `--host 0.0.0.0`. See
`docs/connectivity-testing.md`.

## Consent (FR-02)

Before the first AR or gallery scan, **`ConsentView`** presents terms and privacy copy. Acceptance is stored in **`ConsentStore`** (UserDefaults). Register flow on web also requires the terms checkbox.

Consent is currently a client-only boolean. Versioned purpose, timestamp, withdrawal, retention, and server-side deletion records remain pending.

## Settings and profile

The **Settings** tab shows read-only account identifiers (username, email) and an editable **Profile** card:

- Display name, age, sex, phone, city
- Saves via `PATCH /api/v1/me/profile`; keyboard dismisses on save (Done toolbar + resign first responder)
- Home tab greeting uses display name when set (`AuthenticatedUser.greetingName`)

## Scan flows

### Static capture (Grad-CAM; anatomical priors optional)

1. **Start AR scan** — Unity mode menu → **AR Capturing** (distance, lighting, torch, gallery).
2. **Body-part picker** — `BodyPartSelectionView` when `ScanFeatureFlags.isBodyPartSelectionEnabled` is `true` (**disabled by default** — raw model upload only).
3. **Upload** — `ScanCoordinator` sends multipart `image` (+ optional `body_part` when priors enabled); batch path uploads up to 100 images concurrently.
4. **Results** — `ScanResultView` or `BatchScanResultsView`: original image, Grad-CAM, model label, top-3, low-confidence banner, **triage badge** and clinical advice; optional **PDF export** (`ScanResultExportBar`).
5. **History** — `ScanHistoryView` → detail with **media replay** (`/me/scans/{id}/original|gradcam`) and PDF export; labelled **Photo Capture** when `scan_mode=static_capture`.

### Gallery batch upload (Swift-only path)

1. **Scan tab** → gallery picker (no Unity required when using `NoOpUnityBridge` for UI dev).
2. Select up to **100** images → uploads immediately when body-part selection is disabled.
3. **Results** — `BatchScanResultsView` lists each image's screening outcome.

### Live AR Scan (raw model + YOLO overlay)

1. **Start AR scan** — Unity mode menu → **AR Live Scan** (same guidance UI; no gallery).
2. **Continuous verify** — Unity encodes frames; **native iOS URLSession** posts raw JPEG to `/scans/verify-raw` every ~2 s (no `body_part`); response may include YOLO **`detections[]`** rendered by `LiveDetectionOverlay`.
3. **Stop & Save** — Unity posts best result to `/scans/live-session` (JWT required).
4. **History** — row labelled **Live AR Scan** when `scan_mode=live_ar`.

**Known race:** stopping polling does not cancel the independently started in-flight verify request. A late result can arrive during or after best-result save and session clear.

Technical references:

- Static priors + Grad-CAM: [`docs/anatomical-prior-filtering.md`](../../docs/anatomical-prior-filtering.md)
- Live AR Unity module: [`../UnityProject/Assets/AR-DermX/LIVE_SCAN.md`](../UnityProject/Assets/AR-DermX/LIVE_SCAN.md)

## Disease encyclopedia

The **Info** tab lists all ten Run 004 classifier categories (bundled offline data in `DiseaseInfoView.swift`). A **search bar** filters by name, category, overview, signs, or guidance — no network required.

## Unity build note

Use `./scripts/build-unity-framework.sh` then scheme **ARDermX-Unity**. Do not build the **UnityFramework** target from the workspace (causes `il2cpp.a` linker errors). See [`docs/mobile-ios-unity-integration.md`](../../docs/mobile-ios-unity-integration.md).

## Future Work

See [`docs/TODO-list.md`](../../docs/TODO-list.md) and [`docs/cross-stack-review-2026-07-16.md`](../../docs/cross-stack-review-2026-07-16.md) for the current roadmap and production-hardening findings.
