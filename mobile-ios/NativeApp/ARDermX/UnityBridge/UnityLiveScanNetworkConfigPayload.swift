import Foundation

/// JSON payload shared with Unity `SwiftBridgeHost.ConfigureLiveScanNetwork`.
struct UnityLiveScanNetworkConfigPayload: Codable, Equatable {

    let apiBaseUrl: String
    let bearerToken: String

    init(apiBaseURL: URL, accessToken: String?) {
        apiBaseUrl = apiBaseURL.absoluteString
        bearerToken = accessToken ?? ""
    }

    func encodedJSON() throws -> String {
        let data = try JSONEncoder().encode(self)
        guard let json = String(data: data, encoding: .utf8) else {
            throw UnityCaptureError.underlying(
                NSError(
                    domain: "ARDermX.UnityBridge",
                    code: 2,
                    userInfo: [NSLocalizedDescriptionKey: "Failed to encode live scan network config."]
                )
            )
        }
        return json
    }
}
