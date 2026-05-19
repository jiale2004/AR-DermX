import Foundation
import UIKit

/// Boundary between the native Swift host and the embedded Unity AR module.
///
/// Swift treats Unity as a **camera capture module** only — Unity does not
/// own networking or authentication. The bridge is responsible for:
///
/// - Starting / stopping the Unity runtime on demand.
/// - Presenting the Unity view controller as the topmost view.
/// - Receiving the captured image back as a Swift-friendly DTO.
///
/// Two implementations are expected:
///   - `NoOpUnityBridge` — used today while Unity is not yet embedded.
///   - A `UnityFrameworkBridge` (to be added when "Unity as a Library"
///     export is wired into the Xcode workspace).
protocol UnityBridge: AnyObject {

    /// Whether the Unity runtime is currently embedded in this build.
    var isAvailable: Bool { get }

    /// Launch the Unity AR capture flow.
    ///
    /// - Parameter guidance: Capture guidance the Unity module should obey.
    /// - Returns: The captured image data plus metadata.
    /// - Throws: `UnityCaptureError` on cancellation or failure.
    func captureSkinImage(
        guidance: UnityCaptureGuidance
    ) async throws -> UnityScanCapture

    /// Force the Unity runtime to unload (used on logout or memory pressure).
    func shutdown()
}
