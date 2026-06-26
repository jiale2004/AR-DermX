#if canImport(UnityFramework)
import Foundation
import UIKit
import UnityFramework

/// Loads, presents, and unloads the embedded Unity runtime for AR capture.
@MainActor
final class UnityRuntimeController: NSObject, UnityFrameworkListener {

    static let shared = UnityRuntimeController()

    private var unityFramework: UnityFramework?
    private var isRunning = false
    private var hiddenHostWindows: [UIWindow] = []

    private override init() {
        super.init()
    }

    var isLoaded: Bool {
        unityFramework != nil && isRunning
    }

    func ensureRunning() throws {
        if isRunning, let framework = unityFramework {
            presentUnityWindow(using: framework)
            return
        }

        guard let frameworkBundle = Bundle(
            path: Bundle.main.bundlePath + "/Frameworks/UnityFramework.framework"
        ) else {
            throw UnityCaptureError.unityNotEmbedded
        }

        guard frameworkBundle.load() else {
            throw UnityCaptureError.underlying(
                NSError(
                    domain: "ARDermX.UnityBridge",
                    code: 10,
                    userInfo: [NSLocalizedDescriptionKey: "Failed to load UnityFramework.bundle."]
                )
            )
        }

        guard let frameworkClass = frameworkBundle.principalClass as? UnityFramework.Type else {
            throw UnityCaptureError.underlying(
                NSError(
                    domain: "ARDermX.UnityBridge",
                    code: 11,
                    userInfo: [NSLocalizedDescriptionKey: "UnityFramework principal class was not found."]
                )
            )
        }

        guard let framework = frameworkClass.getInstance() else {
            throw UnityCaptureError.underlying(
                NSError(
                    domain: "ARDermX.UnityBridge",
                    code: 12,
                    userInfo: [NSLocalizedDescriptionKey: "UnityFramework.getInstance() returned nil."]
                )
            )
        }

        if framework.appController() == nil {
            ARDermXConfigureUnityExecuteHeader(framework)
            framework.setDataBundleId("com.unity3d.framework")
            framework.runEmbedded(
                withArgc: CommandLine.argc,
                argv: CommandLine.unsafeArgv,
                appLaunchOpts: nil
            )
            framework.register(self)
        }

        unityFramework = framework
        isRunning = true
        presentUnityWindow(using: framework)
    }

    func dismissUnity() {
        guard let framework = unityFramework else { return }
        notifyUnityWillResignActive(using: framework)
        framework.appController()?.window.isHidden = true
        restoreHostApplicationWindows()
    }

    /// Pauses Unity before presenting native UI over the embedded player.
    func prepareForNativeOverlay() {
        guard let framework = unityFramework, isRunning else { return }
        notifyUnityWillResignActive(using: framework)
        framework.pause(true)
    }

    /// Resumes Unity after native overlay UI is dismissed.
    func resumeAfterNativeOverlay() {
        guard let framework = unityFramework, isRunning else { return }
        framework.pause(false)
        notifyUnityDidBecomeActive(using: framework)
    }

    private func presentUnityWindow(using framework: UnityFramework) {
        hideHostApplicationWindows(except: framework.appController()?.window)

        if let window = framework.appController()?.window {
            window.frame = UIScreen.main.bounds
            window.windowLevel = UIWindow.Level.normal + 1
            window.isHidden = false
            window.makeKeyAndVisible()
        }

        framework.showUnityWindow()
        framework.pause(false)
        notifyUnityDidBecomeActive(using: framework)
    }

    private func notifyUnityWillResignActive(using framework: UnityFramework) {
        guard let appController = framework.appController() else { return }
        appController.applicationWillResignActive(UIApplication.shared)
    }

    private func notifyUnityDidBecomeActive(using framework: UnityFramework) {
        guard let appController = framework.appController() else { return }
        let application = UIApplication.shared
        appController.applicationWillEnterForeground(application)
        appController.applicationDidBecomeActive(application)
    }

    private func hideHostApplicationWindows(except unityWindow: UIWindow?) {
        restoreHostApplicationWindows()

        let hostWindows = UIApplication.shared.connectedScenes
            .compactMap { $0 as? UIWindowScene }
            .flatMap(\.windows)
            .filter { window in
                !window.isHidden && window !== unityWindow
            }

        hiddenHostWindows = hostWindows
        hostWindows.forEach { $0.isHidden = true }
    }

    private func restoreHostApplicationWindows() {
        hiddenHostWindows.forEach { $0.isHidden = false }
        hiddenHostWindows.removeAll()
    }

    func sendMessage(
        gameObjectName: String,
        functionName: String,
        message: String
    ) {
        unityFramework?.sendMessageToGO(
            withName: gameObjectName,
            functionName: functionName,
            message: message
        )
    }

    /// View controller used to present native overlays above the embedded Unity player.
    var embeddedPresentationViewController: UIViewController? {
        guard let framework = unityFramework else { return nil }
        if let root = framework.appController()?.rootViewController {
            return root
        }

        return framework.appController()?.window?.rootViewController
    }

    func shutdown() {
        guard let framework = unityFramework, isRunning else { return }
        restoreHostApplicationWindows()
        framework.unloadApplication()
    }

    nonisolated func unityDidUnload(_ notification: Notification!) {
        Task { @MainActor in
            unityFramework = nil
            isRunning = false
        }
    }
}
#endif
