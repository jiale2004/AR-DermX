import Foundation

/// Thin async HTTP client over `URLSession`.
///
/// Encapsulates auth header injection and JSON encode/decode. Each feature
/// service (auth, scans, history) uses this client through dependency
/// injection — no shared mutable singleton.
final class APIClient {

    private let baseURL: URL
    private let session: URLSession
    private let tokenProvider: () -> String?
    private let jsonEncoder: JSONEncoder
    private let jsonDecoder: JSONDecoder

    init(
        baseURL: URL,
        session: URLSession = .shared,
        tokenProvider: @escaping () -> String?
    ) {
        self.baseURL = baseURL
        self.session = session
        self.tokenProvider = tokenProvider

        let encoder = JSONEncoder()
        encoder.keyEncodingStrategy = .convertToSnakeCase
        self.jsonEncoder = encoder

        let decoder = JSONDecoder()
        decoder.keyDecodingStrategy = .convertFromSnakeCase
        decoder.dateDecodingStrategy = .iso8601
        self.jsonDecoder = decoder
    }

    /// Perform a JSON-in / JSON-out request and decode the response body.
    func send<Body: Encodable, Response: Decodable>(
        _ method: HTTPMethod,
        path: String,
        body: Body,
        authenticated: Bool = false
    ) async throws -> Response {
        let data = try jsonEncoder.encode(body)
        let request = try buildRequest(
            method: method,
            path: path,
            body: data,
            authenticated: authenticated
        )
        return try await execute(request: request)
    }

    /// Perform a request with no body and decode the response.
    func send<Response: Decodable>(
        _ method: HTTPMethod,
        path: String,
        authenticated: Bool = false
    ) async throws -> Response {
        let request = try buildRequest(
            method: method,
            path: path,
            body: nil,
            authenticated: authenticated
        )
        return try await execute(request: request)
    }

    /// Download raw bytes (used by scan media endpoints).
    func downloadData(
        path: String,
        authenticated: Bool = false
    ) async throws -> Data {
        let request = try buildRequest(
            method: .get,
            path: path,
            body: nil,
            authenticated: authenticated
        )
        let data: Data
        let response: URLResponse
        do {
            (data, response) = try await session.data(for: request)
        } catch {
            throw APIError.transport(error)
        }
        guard let http = response as? HTTPURLResponse else {
            throw APIError.nonHTTPResponse
        }
        switch http.statusCode {
        case 200..<300:
            return data
        case 401:
            throw APIError.unauthorized
        default:
            let body = try? jsonDecoder.decode(APIErrorBody.self, from: data)
            throw APIError.http(status: http.statusCode, body: body)
        }
    }

    /// Upload a multipart form (used by `POST /scans/verify`).
    ///
    /// - Parameter fields: Optional plain-text form fields sent alongside the
    ///   file part (e.g. `body_part` for anatomical prior filtering).
    func upload<Response: Decodable>(
        path: String,
        fileFieldName: String,
        fileName: String,
        mimeType: String,
        fileData: Data,
        fields: [String: String] = [:],
        authenticated: Bool = false
    ) async throws -> Response {
        let boundary = "ardermx-\(UUID().uuidString)"
        var request = try buildRequest(
            method: .post,
            path: path,
            body: nil,
            authenticated: authenticated
        )
        request.setValue(
            "multipart/form-data; boundary=\(boundary)",
            forHTTPHeaderField: "Content-Type"
        )

        var body = Data()
        for (name, value) in fields {
            body.append("--\(boundary)\r\n".utf8Data)
            body.append(
                "Content-Disposition: form-data; name=\"\(name)\"\r\n\r\n".utf8Data
            )
            body.append("\(value)\r\n".utf8Data)
        }
        body.append("--\(boundary)\r\n".utf8Data)
        body.append(
            "Content-Disposition: form-data; name=\"\(fileFieldName)\"; filename=\"\(fileName)\"\r\n".utf8Data
        )
        body.append("Content-Type: \(mimeType)\r\n\r\n".utf8Data)
        body.append(fileData)
        body.append("\r\n--\(boundary)--\r\n".utf8Data)
        request.httpBody = body

        return try await execute(request: request)
    }

    private func buildRequest(
        method: HTTPMethod,
        path: String,
        body: Data?,
        authenticated: Bool
    ) throws -> URLRequest {
        let url = endpointURL(for: path)
        var request = URLRequest(url: url)
        request.httpMethod = method.rawValue
        request.setValue("application/json", forHTTPHeaderField: "Accept")
        if body != nil {
            request.setValue("application/json", forHTTPHeaderField: "Content-Type")
            request.httpBody = body
        }
        if authenticated, let token = tokenProvider() {
            request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        return request
    }

    /// Build `…/api/v1/<path>` reliably (avoids `URL(relativeTo:)` edge cases).
    private func endpointURL(for path: String) -> URL {
        let trimmed = path.trimmingCharacters(in: CharacterSet(charactersIn: "/"))
        return baseURL.appendingPathComponent(trimmed)
    }

    private func execute<Response: Decodable>(request: URLRequest) async throws -> Response {
        let data: Data
        let response: URLResponse
        do {
            (data, response) = try await session.data(for: request)
        } catch {
            throw APIError.transport(error)
        }
        guard let http = response as? HTTPURLResponse else {
            throw APIError.nonHTTPResponse
        }
        switch http.statusCode {
        case 200..<300:
            do {
                return try jsonDecoder.decode(Response.self, from: data)
            } catch {
                throw APIError.decoding(error)
            }
        case 401:
            throw APIError.unauthorized
        default:
            let body = try? jsonDecoder.decode(APIErrorBody.self, from: data)
            throw APIError.http(status: http.statusCode, body: body)
        }
    }
}

private extension String {
    var utf8Data: Data {
        Data(self.utf8)
    }
}
