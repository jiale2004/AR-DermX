import Foundation

/// Resolved API configuration: the FastAPI base URL the native app talks to.
///
/// Resolution order:
///   1. `ARDERMX_API_BASE_URL` environment variable (set on the Xcode scheme).
///   2. `ARDERMX_API_BASE_URL` value in the app's Info.plist (build settings).
///   3. Hard-coded local development fallback (`http://localhost:8000/api/v1`).
struct APIConfig {

    let baseURL: URL

    static func resolveFromEnvironment() -> APIConfig {
        let raw = ProcessInfo.processInfo.environment["ARDERMX_API_BASE_URL"]
            ?? (Bundle.main.object(forInfoDictionaryKey: "ARDERMX_API_BASE_URL") as? String)
            ?? "http://localhost:8000/api/v1"
        guard let url = URL(string: raw) else {
            fatalError("ARDERMX_API_BASE_URL is not a valid URL: \(raw)")
        }
        return APIConfig(baseURL: url)
    }
}
