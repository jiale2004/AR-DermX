import Foundation
import UIKit

/// Holds the async continuation while Unity runs the AR capture flow.
@MainActor
final class UnityCaptureCallback {

    static let shared = UnityCaptureCallback()

    private var continuation: CheckedContinuation<UnityScanCapture, Error>?

    private init() {}

    func waitForCapture(timeout: TimeInterval) async throws -> UnityScanCapture {
        if continuation != nil {
            throw UnityCaptureError.underlying(
                NSError(
                    domain: "ARDermX.UnityBridge",
                    code: 2,
                    userInfo: [NSLocalizedDescriptionKey: "A Unity capture is already in progress."]
                )
            )
        }

        return try await withCheckedThrowingContinuation { continuation in
            self.continuation = continuation

            Task { @MainActor in
                try? await Task.sleep(nanoseconds: UInt64(timeout * 1_000_000_000))
                guard self.continuation != nil else { return }
                self.continuation?.resume(throwing: UnityCaptureError.timeout)
                self.continuation = nil
                #if canImport(UnityFramework)
                UnityRuntimeController.shared.dismissUnity()
                #endif
            }
        }
    }

    func deliverCapture(imageData: Data, suggestedFilename: String) {
        guard let continuation else { return }
        let preview = UIImage(data: imageData)
        let pixelSize = preview?.size ?? .zero
        let capture = UnityScanCapture(
            imageData: imageData,
            suggestedFilename: suggestedFilename,
            pixelSize: pixelSize,
            preview: preview
        )
        self.continuation = nil
        continuation.resume(returning: capture)
        #if canImport(UnityFramework)
        UnityRuntimeController.shared.dismissUnity()
        #endif
    }

    func deliverCancel() {
        guard let continuation else { return }
        self.continuation = nil
        continuation.resume(throwing: UnityCaptureError.userCancelled)
        #if canImport(UnityFramework)
        UnityRuntimeController.shared.dismissUnity()
        #endif
    }

    func deliverFailure(_ error: UnityCaptureError) {
        guard let continuation else { return }
        self.continuation = nil
        continuation.resume(throwing: error)
        #if canImport(UnityFramework)
        UnityRuntimeController.shared.dismissUnity()
        #endif
    }

    func cancelPendingWait() {
        guard let continuation else { return }
        self.continuation = nil
        continuation.resume(throwing: UnityCaptureError.userCancelled)
        #if canImport(UnityFramework)
        UnityRuntimeController.shared.dismissUnity()
        #endif
    }
}
