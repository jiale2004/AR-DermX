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
            await proceedAfterCapture(captures)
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
            await proceedAfterCapture(captures)
        } catch let error as GalleryPickerError {
            if case .presenterUnavailable = error {
                state = .failure(error.localizedDescription)
            }
        } catch {
            state = .failure(error.localizedDescription)
        }
    }

    /// After static capture or gallery pick: show body-part picker or upload immediately.
    private func proceedAfterCapture(_ captures: [UnityScanCapture]) async {
        if ScanFeatureFlags.isBodyPartSelectionEnabled {
            state = .selectingBodyPart(captures)
            return
        }
        await upload(captures: captures, bodyPart: .unspecified)
    }

    private func upload(captures: [UnityScanCapture], bodyPart: BodyPart) async {
        let total = captures.count
        state = .uploading(current: 0, total: total)

        do {
            let results = try await performConcurrentUploads(
                captures: captures,
                bodyPart: bodyPart,
                maxConcurrent: min(Self.maxConcurrentUploads, total)
            )

            if results.count == 1, let only = results.first {
                state = .result(only.response, only.preview)
            } else {
                state = .batchResult(results)
            }
        } catch {
            state = .failure(error.localizedDescription)
        }
    }

    private static let maxConcurrentUploads = 3

    private func performConcurrentUploads(
        captures: [UnityScanCapture],
        bodyPart: BodyPart,
        maxConcurrent: Int
    ) async throws -> [BatchScanResultItem] {
        let total = captures.count
        var orderedResults = [BatchScanResultItem?](repeating: nil, count: total)
        var completedCount = 0

        try await withThrowingTaskGroup(of: (Int, BatchScanResultItem).self) { group in
            var nextIndex = 0

            func enqueueNext() {
                guard nextIndex < total else { return }
                let index = nextIndex
                nextIndex += 1
                let capture = captures[index]

                group.addTask {
                    let response: ScanVerifyResponse = try await self.apiClient.upload(
                        path: "scans/verify",
                        fileFieldName: "image",
                        fileName: capture.suggestedFilename,
                        mimeType: "image/jpeg",
                        fileData: capture.imageData,
                        fields: self.uploadFields(for: bodyPart),
                        authenticated: true
                    )
                    return (
                        index,
                        BatchScanResultItem(response: response, preview: capture.preview)
                    )
                }
            }

            for _ in 0..<maxConcurrent {
                enqueueNext()
            }

            while let (index, item) = try await group.next() {
                orderedResults[index] = item
                completedCount += 1
                state = .uploading(current: completedCount, total: total)

                if nextIndex < total {
                    enqueueNext()
                }
            }
        }

        return orderedResults.compactMap { $0 }
    }

    private func uploadFields(for bodyPart: BodyPart) -> [String: String] {
        guard ScanFeatureFlags.isBodyPartSelectionEnabled else { return [:] }
        return ["body_part": bodyPart.rawValue]
    }
}
