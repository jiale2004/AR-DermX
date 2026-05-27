import Foundation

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
    }
}
