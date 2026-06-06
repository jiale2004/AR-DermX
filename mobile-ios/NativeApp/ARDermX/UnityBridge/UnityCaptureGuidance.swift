import Foundation

/// Capture-time guidance the Unity AR module renders on top of the camera
/// feed: target distance, lighting recommendation, and flashlight defaults.
///
/// These values are shared between Swift and Unity. Swift decides what to
/// request; Unity is responsible for rendering the guidance and confirming
/// the conditions are met before allowing a capture.
struct UnityCaptureGuidance: Equatable {

    /// Recommended distance between the camera and the skin surface, in cm.
    let targetDistanceCentimeters: ClosedRange<Double>

    /// Whether the AR module should automatically enable the camera torch
    /// (flashlight) on launch.
    let enableTorchOnLaunch: Bool

    /// Minimum required ambient lighting score (0...1) the AR module must
    /// confirm before the user can capture.
    let minimumLightingScore: Double

    /// Maximum number of seconds the AR module should wait for a capture
    /// before automatically returning to Swift.
    let captureTimeoutSeconds: TimeInterval

    static let defaultDermatology = UnityCaptureGuidance(
        targetDistanceCentimeters: 12.0...20.0,
        enableTorchOnLaunch: false,
        minimumLightingScore: 0.25,
        captureTimeoutSeconds: 120
    )
}
