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
| REST networking (`/api/v1/*`)        | **Swift**            | `Networking/` — `URLSession`, `Codable`, no third-party HTTP client.                 |
| Marketing-style home / dashboard UI  | **Swift / SwiftUI**  | `Features/Home`                                                                      |
| Scan history, disease info, settings | **Swift / SwiftUI**  | `Features/History`, `Features/DiseaseInfo`, `Features/Settings`                      |
| AR capture experience                | **Unity (embedded)** | Started only on demand via `UnityBridge`. Returns a captured image to Swift.         |
| Upload + inference call              | **Swift**            | After Unity returns an image, Swift posts to `POST /api/v1/scans/verify`.            |

Unity is treated as a **camera capture module**, not as a network client. All
backend communication is performed from Swift over HTTPS using stateless JWT
bearer tokens, matching the FastAPI contracts in `backend/app/api/v1/`.

## Folder Layout

```text
mobile-ios/NativeApp/
├── README.md                      # this file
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
│   │   ├── History/               # ScanHistoryView
│   │   ├── DiseaseInfo/           # DiseaseInfoView
│   │   ├── Settings/              # SettingsView
│   │   └── Scan/                  # ScanLauncherView, ScanResultView, ScanCoordinator
│   ├── UnityBridge/               # Protocol + no-op + capture DTO
│   └── Resources/                 # BrandColors etc.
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

`mobile-ios/NativeApp/` intentionally does **not** contain a generated
`.xcodeproj` (those should not be hand-edited or committed before they exist).
You create the Xcode project once locally, then add the source folders below.

1. Open **Xcode** (15.0+).
2. **File → New → Project…**
3. iOS → **App** → Next.
4. **Product Name**: `ARDermX`
5. **Organization Identifier**: e.g. `com.ardermx`
6. **Interface**: **SwiftUI**
7. **Language**: **Swift**
8. **Storage**: None
9. **Include Tests**: yes (creates `ARDermXTests`)
10. Save **inside** `mobile-ios/NativeApp/` — uncheck "Create Git repository"
    because the project already lives inside the AR-DermX repository.
11. When Xcode finishes generating the boilerplate, **delete** the auto-created
    `ContentView.swift` and `ARDermXApp.swift` files — but keep the `Assets`
    and `Preview Content`. Then **drag** the `ARDermX/` source folders from
    Finder into the Xcode Project Navigator (choose **Create groups**, not
    folder references).
12. Set the **Deployment Target** to **iOS 15.0** on the app target.
13. Add the required `Info.plist` keys listed in
    `ARDermX/Info.plist.snippets` to your Xcode target's Info tab.

## CocoaPods (optional for now, required when embedding Unity)

```bash
cd mobile-ios/NativeApp
sudo gem install cocoapods   # once per machine
pod install
open ARDermX.xcworkspace      # use the workspace from now on
```

The provided [`Podfile`](Podfile) is currently minimal and contains commented
hooks for the future `UnityFramework` pod. When the Unity iOS export is
generated (`UnityProject` → File → Build Settings → iOS → Build), follow
Unity's "Unity as a Library" documentation and uncomment the related Podfile
sections.

## Running and Testing in Xcode

- **Scheme**: ARDermX
- **Destination**: iPhone Simulator (e.g. iPhone 15 Pro)
- **Run**: ⌘R
- **Tests**: ⌘U

Until Unity is embedded, the **Scan** flow uses `NoOpUnityBridge`, which
returns a deterministic placeholder image so the rest of the app can be
developed and tested end-to-end against the real backend at
`http://localhost:8000/api/v1` (or your LAN IP).

## Configuring the API Base URL

Edit `Configuration/APIConfig.swift` or set the `ARDERMX_API_BASE_URL`
environment variable on the Xcode scheme (Edit Scheme → Run → Arguments).

When testing on a physical iPhone over LAN, point the app at the host
machine's IP and confirm Uvicorn is bound with `--host 0.0.0.0`. See
`docs/connectivity-testing.md`.

## Future Work

See `docs/TODO-list.md` for the rolling implementation roadmap, including the
Unity-as-Library embedding, real capture handoff, distance/flashlight
guidance UX, and authenticated scan upload persistence.
