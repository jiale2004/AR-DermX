import Foundation

/// JSON payload shared with the Unity `SwiftBridgeHost` script.
struct UnityCaptureGuidancePayload: Codable, Equatable {

    let minDistanceCm: Double
    let maxDistanceCm: Double
    let enableTorchOnLaunch: Bool
    let minimumLightingScore: Double
    let captureTimeoutSeconds: TimeInterval

    init(guidance: UnityCaptureGuidance) {
        minDistanceCm = guidance.targetDistanceCentimeters.lowerBound
        maxDistanceCm = guidance.targetDistanceCentimeters.upperBound
        enableTorchOnLaunch = guidance.enableTorchOnLaunch
        minimumLightingScore = guidance.minimumLightingScore
        captureTimeoutSeconds = guidance.captureTimeoutSeconds
    }

    func encodedJSON() throws -> String {
        let data = try JSONEncoder().encode(self)
        guard let json = String(data: data, encoding: .utf8) else {
            throw UnityCaptureError.underlying(
                NSError(
                    domain: "ARDermX.UnityBridge",
                    code: 1,
                    userInfo: [NSLocalizedDescriptionKey: "Failed to encode capture guidance."]
                )
            )
        }
        return json
    }
}
