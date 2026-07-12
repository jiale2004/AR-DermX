import Foundation
import UIKit

/// Observes Unity native-plugin notifications and resumes the active capture continuation.
@MainActor
enum UnityCaptureNotificationBridge {

    private static var observerTokens: [NSObjectProtocol] = []
    private static var isRegistered = false

    static func registerIfNeeded() {
        guard !isRegistered else { return }
        isRegistered = true

        let center = NotificationCenter.default

        observerTokens.append(
            center.addObserver(
                forName: Notification.Name("ARDermX.CaptureComplete"),
                object: nil,
                queue: .main
            ) { notification in
                guard let data = notification.object as? Data else { return }
                let filename = notification.userInfo?["filename"] as? String ?? "scan.jpg"
                Task { @MainActor in
                    UnityCaptureCallback.shared.deliverCapture(
                        imageData: data,
                        suggestedFilename: filename
                    )
                }
            }
        )

        observerTokens.append(
            center.addObserver(
                forName: Notification.Name("ARDermX.CaptureCancelled"),
                object: nil,
                queue: .main
            ) { _ in
                Task { @MainActor in
                    UnityCaptureCallback.shared.deliverCancel()
                }
            }
        )

        observerTokens.append(
            center.addObserver(
                forName: Notification.Name("ARDermX.LightingFailed"),
                object: nil,
                queue: .main
            ) { _ in
                Task { @MainActor in
                    UnityCaptureCallback.shared.deliverFailure(.lightingFailed)
                }
            }
        )

        observerTokens.append(
            center.addObserver(
                forName: Notification.Name("ARDermX.LiveSessionSaveRequested"),
                object: nil,
                queue: .main
            ) { notification in
                let userInfo = notification.userInfo ?? [:]
                let url = userInfo["url"] as? String ?? ""
                let jsonBody = userInfo["jsonBody"] as? String ?? ""
                let bearerToken = userInfo["bearerToken"] as? String ?? ""
                let requestId = userInfo["requestId"] as? Int ?? 0
                guard !url.isEmpty, !jsonBody.isEmpty, requestId > 0 else { return }

                Task { @MainActor in
                    #if canImport(UnityFramework)
                    UnityLiveVerifyService.postSessionSave(
                        urlString: url,
                        jsonBody: jsonBody,
                        bearerToken: bearerToken,
                        requestId: requestId
                    )
                    #endif
                }
            }
        )

        observerTokens.append(
            center.addObserver(
                forName: Notification.Name("ARDermX.LiveVerifyRequested"),
                object: nil,
                queue: .main
            ) { notification in
                guard let jpegData = notification.object as? Data else { return }
                let userInfo = notification.userInfo ?? [:]
                let url = userInfo["url"] as? String ?? ""
                let filename = userInfo["filename"] as? String ?? "live.jpg"
                let requestId = userInfo["requestId"] as? Int ?? 0
                guard !url.isEmpty, requestId > 0 else { return }

                Task { @MainActor in
                    #if canImport(UnityFramework)
                    UnityLiveVerifyService.postVerify(
                        urlString: url,
                        filename: filename,
                        jpegData: jpegData,
                        requestId: requestId
                    )
                    #endif
                }
            }
        )

        observerTokens.append(
            center.addObserver(
                forName: Notification.Name("ARDermX.GalleryRequested"),
                object: nil,
                queue: .main
            ) { _ in
                Task { @MainActor in
                    try? await Task.sleep(nanoseconds: 50_000_000)
                    GalleryImagePickerCoordinator.shared.present { result in
                        switch result {
                        case .success(let images):
                            guard !images.isEmpty else { return }
                            let captures = images.map(Self.makeCapture(from:))
                            UnityCaptureCallback.shared.deliverCaptures(captures)
                        case .failure(let error as GalleryPickerError):
                            if case .presenterUnavailable = error {
                                UnityCaptureCallback.shared.deliverFailure(
                                    .underlying(
                                        NSError(
                                            domain: "ARDermX.GalleryPicker",
                                            code: 1,
                                            userInfo: [NSLocalizedDescriptionKey: error.localizedDescription]
                                        )
                                    )
                                )
                            }
                        case .failure:
                            break
                        }
                    }
                }
            }
        )
    }

    private static func makeCapture(from image: GalleryPickedImage) -> UnityScanCapture {
        let preview = UIImage(data: image.data)
        let pixelSize = preview?.size ?? .zero
        return UnityScanCapture(
            imageData: image.data,
            suggestedFilename: image.suggestedFilename,
            pixelSize: pixelSize,
            preview: preview
        )
    }
}
