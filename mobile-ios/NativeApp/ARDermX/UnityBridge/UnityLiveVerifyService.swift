import Foundation

#if canImport(UnityFramework)
/// Performs live verify HTTP from native iOS URLSession and returns JSON to Unity.
@MainActor
enum UnityLiveVerifyService {

    private static let timeoutSeconds: TimeInterval = 30

    static func postSessionSave(
        urlString: String,
        jsonBody: String,
        bearerToken: String,
        requestId: Int
    ) {
        Task {
            do {
                guard let url = URL(string: urlString) else {
                    deliverFailure(requestId: requestId, error: "Invalid live-session save URL.")
                    return
                }

                var request = URLRequest(url: url)
                request.httpMethod = "POST"
                request.httpBody = jsonBody.data(using: .utf8)
                request.timeoutInterval = timeoutSeconds
                request.setValue("application/json", forHTTPHeaderField: "Content-Type")
                request.setValue("application/json", forHTTPHeaderField: "Accept")
                if !bearerToken.isEmpty {
                    request.setValue("Bearer \(bearerToken)", forHTTPHeaderField: "Authorization")
                }

                let (data, response) = try await URLSession.shared.data(for: request)
                guard let http = response as? HTTPURLResponse else {
                    deliverFailure(requestId: requestId, error: "Non-HTTP response.")
                    return
                }

                let body = String(data: data, encoding: .utf8) ?? ""
                guard (200..<300).contains(http.statusCode) else {
                    let detail = body.isEmpty ? "HTTP \(http.statusCode)" : "HTTP \(http.statusCode): \(body)"
                    deliverFailure(requestId: requestId, error: detail)
                    return
                }

                deliverSuccess(requestId: requestId, body: body)
            } catch {
                deliverFailure(requestId: requestId, error: error.localizedDescription)
            }
        }
    }

    static func postVerify(
        urlString: String,
        filename: String,
        jpegData: Data,
        requestId: Int
    ) {
        Task {
            do {
                guard let url = URL(string: urlString) else {
                    deliverFailure(requestId: requestId, error: "Invalid verify URL.")
                    return
                }

                var request = URLRequest(url: url)
                request.httpMethod = "POST"
                request.httpBody = jpegData
                request.timeoutInterval = timeoutSeconds
                request.setValue("image/jpeg", forHTTPHeaderField: "Content-Type")
                request.setValue("application/json", forHTTPHeaderField: "Accept")
                request.setValue("1", forHTTPHeaderField: "X-Live-Scan-Poll")
                request.setValue(filename, forHTTPHeaderField: "X-Upload-Filename")

                let (data, response) = try await URLSession.shared.data(for: request)
                guard let http = response as? HTTPURLResponse else {
                    deliverFailure(requestId: requestId, error: "Non-HTTP response.")
                    return
                }

                let body = String(data: data, encoding: .utf8) ?? ""
                guard (200..<300).contains(http.statusCode) else {
                    let detail = body.isEmpty ? "HTTP \(http.statusCode)" : "HTTP \(http.statusCode): \(body)"
                    deliverFailure(requestId: requestId, error: detail)
                    return
                }

                deliverSuccess(requestId: requestId, body: body)
            } catch {
                deliverFailure(requestId: requestId, error: error.localizedDescription)
            }
        }
    }

    private static func deliverSuccess(requestId: Int, body: String) {
        deliver(
            requestId: requestId,
            ok: true,
            body: body,
            error: nil
        )
    }

    private static func deliverFailure(requestId: Int, error: String) {
        deliver(
            requestId: requestId,
            ok: false,
            body: nil,
            error: error
        )
    }

    private static func deliver(
        requestId: Int,
        ok: Bool,
        body: String?,
        error: String?
    ) {
        var payload: [String: Any] = [
            "requestId": requestId,
            "ok": ok
        ]
        if let body {
            payload["body"] = body
        }
        if let error {
            payload["error"] = error
        }

        guard
            let data = try? JSONSerialization.data(withJSONObject: payload),
            let json = String(data: data, encoding: .utf8)
        else {
            return
        }

        UnityRuntimeController.shared.sendMessage(
            gameObjectName: "SwiftBridgeHost",
            functionName: "OnNativeLiveVerifyResponse",
            message: json
        )
    }
}
#endif
