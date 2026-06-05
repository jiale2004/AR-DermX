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
        case uploading(Data)
        case result(ScanVerifyResponse, UIImage?)
        case failure(String)
    }

    @Published private(set) var state: State = .idle

    private let unityBridge: UnityBridge
    private let apiClient: APIClient

    init(unityBridge: UnityBridge, apiClient: APIClient) {
        self.unityBridge = unityBridge
        self.apiClient = apiClient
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

    private func runFlow(guidance: UnityCaptureGuidance) async {
        state = .launchingUnity
        do {
            state = .capturing
            let capture = try await unityBridge.captureSkinImage(guidance: guidance)
            state = .uploading(capture.imageData)
            let response: ScanVerifyResponse = try await apiClient.upload(
                path: "scans/verify",
                fileFieldName: "image",
                fileName: capture.suggestedFilename,
                mimeType: "image/jpeg",
                fileData: capture.imageData,
                authenticated: true
            )
            state = .result(response, capture.preview)
        } catch let error as UnityCaptureError {
            state = .failure(error.localizedDescription)
        } catch {
            state = .failure(error.localizedDescription)
        }
    }
}
