import Foundation

enum UnityBridgeFactory {

    /// Returns the embedded Unity bridge when `UnityFramework` is linked, otherwise
    /// the no-op stub used for simulator builds and pre-export development.
    @MainActor
    static func makeBridge() -> UnityBridge {
        #if canImport(UnityFramework)
        return UnityFrameworkBridge()
        #else
        return NoOpUnityBridge()
        #endif
    }
}
