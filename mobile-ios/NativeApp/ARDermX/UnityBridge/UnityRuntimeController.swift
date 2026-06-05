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
        framework.pause(true)
        framework.appController()?.window.isHidden = true
    }

    private func presentUnityWindow(using framework: UnityFramework) {
        framework.pause(false)
        if let window = framework.appController()?.window {
            window.isHidden = false
            window.makeKeyAndVisible()
        }
        framework.showUnityWindow()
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

    func shutdown() {
        guard let framework = unityFramework, isRunning else { return }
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
