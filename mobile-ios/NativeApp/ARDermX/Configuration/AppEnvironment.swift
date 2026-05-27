import Foundation

/// Composition root for the application.
///
/// Holds the strong reference to every long-lived service the app depends on:
/// configuration, networking, authentication, and the Unity bridge. SwiftUI
/// views receive these via `@EnvironmentObject` so production / preview /
/// test code can substitute mocks without touching feature code.
final class AppEnvironment: ObservableObject {

    let configuration: APIConfig
    let apiClient: APIClient
    let keychain: KeychainStore
    let authService: AuthService
    let authSession: AuthSession
    let unityBridge: UnityBridge

    init(
        configuration: APIConfig,
        apiClient: APIClient,
        keychain: KeychainStore,
        authService: AuthService,
        authSession: AuthSession,
        unityBridge: UnityBridge
    ) {
        self.configuration = configuration
        self.apiClient = apiClient
        self.keychain = keychain
        self.authService = authService
        self.authSession = authSession
        self.unityBridge = unityBridge
    }

    /// Default production wiring used by `ARDermXApp`. Uses the embedded Unity
    /// bridge when `UnityFramework` is linked in the active Xcode configuration.
    @MainActor
    static func makeDefault() -> AppEnvironment {
        let configuration = APIConfig.resolveFromEnvironment()
        let keychain = KeychainStore(service: "com.ardermx.auth")
        let apiClient = APIClient(
            baseURL: configuration.baseURL,
            tokenProvider: { keychain.readToken() }
        )
        let authService = AuthService(apiClient: apiClient, keychain: keychain)
        let authSession = AuthSession(authService: authService)
        authSession.hydrateFromStoredToken()
        return AppEnvironment(
            configuration: configuration,
            apiClient: apiClient,
            keychain: keychain,
            authService: authService,
            authSession: authSession,
            unityBridge: UnityBridgeFactory.makeBridge()
        )
    }
}
