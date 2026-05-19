import Foundation

/// Resolved API configuration: the FastAPI base URL the native app talks to.
///
/// Resolution order:
///   1. `ARDERMX_API_BASE_URL` environment variable (Xcode scheme → Run → Arguments).
///   2. `ARDERMX_API_BASE_URL` in the app Info.plist.
///   3. `http://127.0.0.1:8000/api/v1` (simulator → Mac localhost).
///
/// **Simulator:** `127.0.0.1` or `localhost` on port 8000 works when Uvicorn runs on
/// the same Mac (`uvicorn main:app --reload --host 0.0.0.0 --port 8000`).
///
/// **Physical iPhone:** replace the host with your Mac's LAN IP, e.g.
/// `http://192.168.1.10:8000/api/v1` — `localhost` on the phone means the phone itself.
struct APIConfig {

    let baseURL: URL

    static func resolveFromEnvironment() -> APIConfig {
        let raw = ProcessInfo.processInfo.environment["ARDERMX_API_BASE_URL"]
            ?? (Bundle.main.object(forInfoDictionaryKey: "ARDERMX_API_BASE_URL") as? String)
            ?? "http://127.0.0.1:8000/api/v1"
        guard let url = normalizeBaseURL(raw) else {
            fatalError("ARDERMX_API_BASE_URL is not a valid URL: \(raw)")
        }
        return APIConfig(baseURL: url)
    }

    /// Ensures the base URL always ends with `/api/v1` so paths like `auth/login`
    /// resolve to `…/api/v1/auth/login` (a missing `/api/v1` prefix yields HTTP 404).
    private static func normalizeBaseURL(_ raw: String) -> URL? {
        var trimmed = raw.trimmingCharacters(in: .whitespacesAndNewlines)
        while trimmed.hasSuffix("/") {
            trimmed.removeLast()
        }
        guard var components = URLComponents(string: trimmed) else {
            return nil
        }
        var path = components.path
        if path.hasSuffix("/") {
            path.removeLast()
        }
        if !path.hasSuffix("/api/v1") {
            path = path + "/api/v1"
        }
        components.path = path
        return components.url
    }
}
