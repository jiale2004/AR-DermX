import Foundation

/// Resolved API configuration: the FastAPI base URL the native app talks to.
///
/// Resolution order:
///   1. `ARDERMX_API_BASE_URL` environment variable (Xcode scheme → Run → Arguments).
///   2. `ARDERMX_API_BASE_URL` in the app Info.plist.
///   3. `http://127.0.0.1:8000/api/v1` (simulator → Mac localhost).
///
/// **Simulator:** `127.0.0.1` on port 8000 works when Uvicorn runs on the same Mac.
///
/// **Physical iPhone:** set your Mac's LAN IP in the scheme, e.g.
/// `http://192.168.1.10:8000/api/v1`. `localhost` / `127.0.0.1` on the phone
/// refers to the phone itself, not your Mac.
struct APIConfig {

    let baseURL: URL
    /// Set when the resolved URL cannot reach a Mac-hosted dev server on a physical device.
    let deviceWarning: String?

    static func resolveFromEnvironment() -> APIConfig {
        let candidates = [
            ProcessInfo.processInfo.environment["ARDERMX_API_BASE_URL"],
            Bundle.main.object(forInfoDictionaryKey: "ARDERMX_API_BASE_URL") as? String,
        ]
        let raw = candidates
            .compactMap { $0 }
            .map { $0.trimmingCharacters(in: .whitespacesAndNewlines) }
            .first(where: isUsableRawValue)
            ?? defaultBaseURLString()

        guard let url = normalizeBaseURL(raw) else {
            fatalError("ARDERMX_API_BASE_URL is not a valid URL: \(raw)")
        }
        return APIConfig(baseURL: url, deviceWarning: deviceWarning(for: url))
    }

    private static func isUsableRawValue(_ value: String) -> Bool {
        !value.isEmpty && !value.contains("$(")
    }

    private static func defaultBaseURLString() -> String {
        "http://127.0.0.1:8000/api/v1"
    }

    /// Ensures scheme, port 8000 for local hosts, and `/api/v1` suffix.
    private static func normalizeBaseURL(_ raw: String) -> URL? {
        var trimmed = raw.trimmingCharacters(in: .whitespacesAndNewlines)
        while trimmed.hasSuffix("/") {
            trimmed.removeLast()
        }
        if trimmed.isEmpty || trimmed.contains("$(") {
            return nil
        }
        if !trimmed.contains("://") {
            trimmed = "http://" + trimmed
        }
        guard var components = URLComponents(string: trimmed) else {
            return nil
        }

        let host = components.host?.lowercased()
        if host == "localhost" || host == "127.0.0.1" {
            #if targetEnvironment(simulator)
            components.host = "127.0.0.1"
            #endif
            if components.port == nil {
                components.port = 8000
            }
        } else if components.port == nil, isPrivateLANHost(host) {
            components.port = 8000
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

    private static func isPrivateLANHost(_ host: String?) -> Bool {
        guard let host else { return false }
        return host.hasPrefix("192.168.")
            || host.hasPrefix("10.")
            || host.hasPrefix("172.")
    }

    private static func deviceWarning(for url: URL) -> String? {
        #if targetEnvironment(simulator)
        return nil
        #else
        let host = url.host?.lowercased()
        guard host == "localhost" || host == "127.0.0.1" else {
            return nil
        }
        return """
        localhost does not work on a physical iPhone. In Xcode open Product → Scheme → \
        Edit Scheme → Run → Arguments → Environment Variables and set ARDERMX_API_BASE_URL \
        to http://YOUR_MAC_LAN_IP:8000/api/v1 (find the IP in System Settings → Wi‑Fi → Details).
        """
        #endif
    }
}
