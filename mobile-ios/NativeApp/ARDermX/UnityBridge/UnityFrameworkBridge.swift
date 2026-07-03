#if canImport(UnityFramework)
import Foundation
import UIKit

/// Production bridge that embeds Unity as a Library for the AR skin-scan flow.
@MainActor
final class UnityFrameworkBridge: UnityBridge {

    var isAvailable: Bool {
        Self.isFrameworkEmbeddedInAppBundle
    }

    /// True when `UnityFramework.framework` was copied into the app bundle at build time.
    static var isFrameworkEmbeddedInAppBundle: Bool {
        Bundle(path: Bundle.main.bundlePath + "/Frameworks/UnityFramework.framework") != nil
    }

    init() {
        UnityCaptureNotificationBridge.registerIfNeeded()
    }

    func captureSkinImage(
        guidance: UnityCaptureGuidance,
        hostConfig: UnityScanHostConfig
    ) async throws -> [UnityScanCapture] {
        guard UIDevice.current.userInterfaceIdiom == .phone else {
            throw UnityCaptureError.unsupportedDevice
        }

        try UnityRuntimeController.shared.ensureRunning()
        try await Task.sleep(nanoseconds: 500_000_000)

        let networkPayload = UnityLiveScanNetworkConfigPayload(
            apiBaseURL: hostConfig.apiBaseURL,
            accessToken: hostConfig.accessToken
        )
        let networkJson = try networkPayload.encodedJSON()
        UnityRuntimeController.shared.sendMessage(
            gameObjectName: "SwiftBridgeHost",
            functionName: "ConfigureLiveScanNetwork",
            message: networkJson
        )

        let payload = UnityCaptureGuidancePayload(guidance: guidance)
        let json = try payload.encodedJSON()
        UnityRuntimeController.shared.sendMessage(
            gameObjectName: "SwiftBridgeHost",
            functionName: "ApplyGuidance",
            message: json
        )
        UnityRuntimeController.shared.sendMessage(
            gameObjectName: "SwiftBridgeHost",
            functionName: "BeginScanScene",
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
