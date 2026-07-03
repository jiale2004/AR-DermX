import Foundation
import UIKit

/// Orchestrates: Unity capture -> backend upload -> result display.
///
/// Keeps the SwiftUI scan flow declarative by exposing a small state machine
/// the launcher view observes.
@MainActor
final class ScanCoordinator: ObservableObject {

    struct BatchScanResultItem: Identifiable {
        let id = UUID()
        let response: ScanVerifyResponse
        let preview: UIImage?
    }

    enum State {
        case idle
        case launchingUnity
        case capturing
        case selectingBodyPart([UnityScanCapture])
        case uploading(current: Int, total: Int)
        case result(ScanVerifyResponse, UIImage?)
        case batchResult([BatchScanResultItem])
        case failure(String)
    }

    @Published private(set) var state: State = .idle

    private let unityBridge: UnityBridge
    private let apiClient: APIClient
    private let hostConfigProvider: () -> UnityScanHostConfig

    init(
        unityBridge: UnityBridge,
        apiClient: APIClient,
        hostConfigProvider: @escaping () -> UnityScanHostConfig
    ) {
        self.unityBridge = unityBridge
        self.apiClient = apiClient
        self.hostConfigProvider = hostConfigProvider
    }

    func startScan(
        guidance: UnityCaptureGuidance = .defaultDermatology
    ) {
        Task {
            await runFlow(guidance: guidance)
        }
    }

    func startGalleryUpload() {
        Task {
            await runGalleryUploadFlow()
        }
    }

    func reset() {
        state = .idle
    }

    func retryScan(
        guidance: UnityCaptureGuidance = .defaultDermatology
    ) {
        reset()
        startScan(guidance: guidance)
    }

    /// Upload the captured image(s) with the user-selected anatomical zone, which
    /// the backend uses to apply an anatomical prior to the raw model output.
    func submitBodyPart(_ bodyPart: BodyPart) {
        guard case .selectingBodyPart(let captures) = state else { return }
        Task {
            await upload(captures: captures, bodyPart: bodyPart)
        }
    }

    private func runFlow(guidance: UnityCaptureGuidance) async {
        state = .launchingUnity
        do {
            state = .capturing
            let captures = try await unityBridge.captureSkinImage(
                guidance: guidance,
                hostConfig: hostConfigProvider()
            )
            guard !captures.isEmpty else {
                state = .idle
                return
            }
            state = .selectingBodyPart(captures)
        } catch let error as UnityCaptureError {
            if case .userCancelled = error {
                state = .idle
                return
            }
            state = .failure(error.localizedDescription)
        } catch {
            state = .failure(error.localizedDescription)
        }
    }

    private func runGalleryUploadFlow() async {
        do {
            let images = try await GalleryImagePickerCoordinator.shared.pickImages()
            guard !images.isEmpty else { return }

            let captures = images.map { image in
                let preview = UIImage(data: image.data)
                return UnityScanCapture(
                    imageData: image.data,
                    suggestedFilename: image.suggestedFilename,
                    pixelSize: preview?.size ?? .zero,
                    preview: preview
                )
            }
            state = .selectingBodyPart(captures)
        } catch let error as GalleryPickerError {
            if case .presenterUnavailable = error {
                state = .failure(error.localizedDescription)
            }
        } catch {
            state = .failure(error.localizedDescription)
        }
    }

    private func upload(captures: [UnityScanCapture], bodyPart: BodyPart) async {
        let total = captures.count
        var results: [BatchScanResultItem] = []
        results.reserveCapacity(total)

        for (index, capture) in captures.enumerated() {
            state = .uploading(current: index + 1, total: total)
            do {
                let response: ScanVerifyResponse = try await apiClient.upload(
                    path: "scans/verify",
                    fileFieldName: "image",
                    fileName: capture.suggestedFilename,
                    mimeType: "image/jpeg",
                    fileData: capture.imageData,
                    fields: ["body_part": bodyPart.rawValue],
                    authenticated: true
                )
                results.append(BatchScanResultItem(response: response, preview: capture.preview))
            } catch {
                state = .failure(error.localizedDescription)
                return
            }
        }

        if results.count == 1, let only = results.first {
            state = .result(only.response, only.preview)
        } else {
            state = .batchResult(results)
        }
    }
}
