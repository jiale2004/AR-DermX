import Foundation

/// Errors surfaced by the AR-DermX API client. Maps both transport and HTTP
/// failures, plus decoding mismatches between Swift models and FastAPI output.
enum APIError: Error, LocalizedError {

    case invalidURL
    case transport(Error)
    case nonHTTPResponse
    case http(status: Int, body: APIErrorBody?)
    case decoding(Error)
    case unauthorized

    var errorDescription: String? {
        switch self {
        case .invalidURL:
            return "Internal error: malformed API URL."
        case .transport(let error):
            return "Network error: \(error.localizedDescription)"
        case .nonHTTPResponse:
            return "Unexpected response from the server."
        case .http(let status, let body):
            if status == 404 {
                return """
                API not found (HTTP 404). Check Settings → Backend URL includes /api/v1, \
                Uvicorn is running, and on a physical device use your Mac's LAN IP—not localhost.
                """
            }
            return body?.detail ?? "Server error (HTTP \(status))."
        case .decoding:
            return "The server returned an unexpected response shape."
        case .unauthorized:
            return "Your session has expired. Please sign in again."
        }
    }
}

/// FastAPI error bodies use `detail` as a string, an array of validation objects, or a map.
struct APIErrorBody: Decodable {
    let detail: String?

    enum CodingKeys: String, CodingKey {
        case detail
    }

    init(from decoder: Decoder) throws {
        let container = try decoder.container(keyedBy: CodingKeys.self)
        if let message = try? container.decode(String.self, forKey: .detail) {
            detail = message
            return
        }
        if let items = try? container.decode([ValidationDetail].self, forKey: .detail),
           let first = items.first?.msg {
            detail = first
            return
        }
        detail = nil
    }

    private struct ValidationDetail: Decodable {
        let msg: String
    }
}
