import Foundation
import UIKit

/// Boundary between the native Swift host and the embedded Unity AR module.
///
/// Swift owns JWT authentication and passes host configuration into Unity for
/// live scan networking. Static capture still returns JPEG data to Swift.
protocol UnityBridge: AnyObject {

    /// Whether the Unity runtime is currently embedded in this build.
    var isAvailable: Bool { get }

    /// Launch the Unity AR scan scene (mode menu, live scan, or static capture).
    ///
    /// - Parameters:
    ///   - guidance: Capture guidance for the static photo flow.
    ///   - hostConfig: API base URL and JWT for Unity live scan requests.
    /// - Returns: The captured image data when the user completes static capture.
    /// - Throws: `UnityCaptureError` on cancellation or failure.
    func captureSkinImage(
        guidance: UnityCaptureGuidance,
        hostConfig: UnityScanHostConfig
    ) async throws -> UnityScanCapture

    /// Force the Unity runtime to unload (used on logout or memory pressure).
    func shutdown()
}
