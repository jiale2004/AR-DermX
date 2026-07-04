import Foundation
import UIKit

/// Placeholder bridge used while Unity is not yet embedded in the iOS build.
///
/// `captureSkinImage` always throws `UnityCaptureError.unityNotEmbedded`.
/// The rest of the app can still wire up the scan flow against this stub so
/// the moment the real `UnityFrameworkBridge` is added, no SwiftUI changes
/// are required.
final class NoOpUnityBridge: UnityBridge {

    let isAvailable: Bool = false

    func captureSkinImage(
        guidance: UnityCaptureGuidance,
        hostConfig: UnityScanHostConfig
    ) async throws -> [UnityScanCapture] {
        throw UnityCaptureError.unityNotEmbedded
    }

    func shutdown() {}
}
