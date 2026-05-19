import Foundation
import UIKit

/// Result handed back from the Unity AR capture flow.
struct UnityScanCapture {
    /// JPEG-encoded image data ready for upload to `/scans/verify`.
    let imageData: Data
    /// Suggested filename used when posting the multipart upload.
    let suggestedFilename: String
    /// Pixel dimensions of the underlying image, for UI display.
    let pixelSize: CGSize
    /// Optional preview the Swift UI can display before upload finishes.
    let preview: UIImage?

    init(
        imageData: Data,
        suggestedFilename: String,
        pixelSize: CGSize,
        preview: UIImage? = nil
    ) {
        self.imageData = imageData
        self.suggestedFilename = suggestedFilename
        self.pixelSize = pixelSize
        self.preview = preview
    }
}

/// Errors the Unity bridge may raise when launching or completing a capture.
enum UnityCaptureError: Error, LocalizedError {
    case unityNotEmbedded
    case userCancelled
    case unsupportedDevice
    case lightingFailed
    case timeout
    case underlying(Error)

    var errorDescription: String? {
        switch self {
        case .unityNotEmbedded:
            return "AR capture is not yet available in this build."
        case .userCancelled:
            return "Scan cancelled."
        case .unsupportedDevice:
            return "This device does not support AR capture."
        case .lightingFailed:
            return "Lighting is too low. Please move to a brighter area."
        case .timeout:
            return "Scan timed out. Please try again."
        case .underlying(let error):
            return error.localizedDescription
        }
    }
}
