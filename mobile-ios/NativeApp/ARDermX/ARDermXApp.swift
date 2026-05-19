import SwiftUI

/// Application entry point. Wires up `AppEnvironment` and chooses the root view
/// based on the current authentication state held in `AuthSession`.
@main
struct ARDermXApp: App {

    @StateObject private var environment: AppEnvironment

    init() {
        let env = AppEnvironment.makeDefault()
        _environment = StateObject(wrappedValue: env)
    }

    var body: some Scene {
        WindowGroup {
            RootView()
                .environmentObject(environment)
                .environmentObject(environment.authSession)
                .preferredColorScheme(.light)
        }
    }
}

/// Picks the top-level screen based on the active authentication state.
struct RootView: View {

    @EnvironmentObject private var session: AuthSession

    var body: some View {
        switch session.state {
        case .unknown:
            SplashView()
        case .authenticated:
            HomeView()
        case .anonymous:
            LoginView()
        }
    }
}
