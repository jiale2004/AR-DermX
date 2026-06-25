import Foundation
import SwiftUI
import UIKit

/// Orchestrates: Unity capture -> backend upload -> result display.
///
/// Keeps the SwiftUI scan flow declarative by exposing a small state machine
/// the launcher view observes.
@MainActor
final class ScanCoordinator: ObservableObject {

    enum State {
        case idle
        case launchingUnity
        case capturing
        case selectingBodyPart(UnityScanCapture)
        case uploading(Data)
        case result(ScanVerifyResponse, UIImage?)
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

    func reset() {
        state = .idle
    }

    func retryScan(
        guidance: UnityCaptureGuidance = .defaultDermatology
    ) {
        reset()
        startScan(guidance: guidance)
    }

    /// Upload the captured image with the user-selected anatomical zone, which
    /// the backend uses to apply an anatomical prior to the raw model output.
    func submitBodyPart(_ bodyPart: BodyPart) {
        guard case .selectingBodyPart(let capture) = state else { return }
        Task {
            await upload(capture: capture, bodyPart: bodyPart)
        }
    }

    private func runFlow(guidance: UnityCaptureGuidance) async {
        state = .launchingUnity
        do {
            state = .capturing
            let capture = try await unityBridge.captureSkinImage(
                guidance: guidance,
                hostConfig: hostConfigProvider()
            )
            state = .selectingBodyPart(capture)
        } catch let error as UnityCaptureError {
            state = .failure(error.localizedDescription)
        } catch {
            state = .failure(error.localizedDescription)
        }
    }

    private func upload(capture: UnityScanCapture, bodyPart: BodyPart) async {
        state = .uploading(capture.imageData)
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
            state = .result(response, capture.preview)
        } catch {
            state = .failure(error.localizedDescription)
        }
    }
}
