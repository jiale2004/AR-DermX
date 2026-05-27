#if canImport(UnityFramework)
import Foundation
import UIKit

/// Production bridge that embeds Unity as a Library for the AR skin-scan flow.
@MainActor
final class UnityFrameworkBridge: UnityBridge {

    let isAvailable: Bool = true

    init() {
        UnityCaptureNotificationBridge.registerIfNeeded()
    }

    func captureSkinImage(
        guidance: UnityCaptureGuidance
    ) async throws -> UnityScanCapture {
        guard UIDevice.current.userInterfaceIdiom == .phone else {
            throw UnityCaptureError.unsupportedDevice
        }

        try UnityRuntimeController.shared.ensureRunning()

        let payload = UnityCaptureGuidancePayload(guidance: guidance)
        let json = try payload.encodedJSON()
        UnityRuntimeController.shared.sendMessage(
            gameObjectName: "SwiftBridgeHost",
            functionName: "ApplyGuidance",
            message: json
        )
        UnityRuntimeController.shared.sendMessage(
            gameObjectName: "SwiftBridgeHost",
            functionName: "BeginCaptureFlow",
            message: ""
        )

        return try await UnityCaptureCallback.shared.waitForCapture(
            timeout: guidance.captureTimeoutSeconds
        )
    }

    func shutdown() {
        UnityCaptureCallback.shared.cancelPendingWait()
        UnityRuntimeController.shared.shutdown()
    }
}
#endif
