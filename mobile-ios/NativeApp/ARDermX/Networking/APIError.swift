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
            return body?.detail ?? "Server error (HTTP \(status))."
        case .decoding:
            return "The server returned an unexpected response shape."
        case .unauthorized:
            return "Your session has expired. Please sign in again."
        }
    }
}

/// FastAPI's typical `{"detail": "..."}` shape on 4xx/5xx responses.
struct APIErrorBody: Decodable {
    let detail: String?
}
