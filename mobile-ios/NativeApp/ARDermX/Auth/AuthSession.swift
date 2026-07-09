import Foundation

/// Observable authentication state consumed by SwiftUI views.
///
/// Source of truth for "am I signed in?" across the UI. `AuthService`
/// performs the network calls; `AuthSession` reflects results into
/// `@Published` properties so views update automatically.
@MainActor
final class AuthSession: ObservableObject {

    enum State: Equatable {
        case unknown
        case anonymous
        case authenticated(AuthenticatedUser)
    }

    @Published private(set) var state: State = .unknown
    @Published private(set) var lastError: String?
    @Published private(set) var isWorking: Bool = false

    private let authService: AuthService

    init(authService: AuthService) {
        self.authService = authService
    }

    var currentUser: AuthenticatedUser? {
        if case let .authenticated(user) = state {
            return user
        }
        return nil
    }

    /// On launch, if a token exists in the Keychain validate it against
    /// `/auth/me` so the UI knows whether to land on Login or Home.
    func hydrateFromStoredToken() {
        Task {
            await self.refreshFromBackend(fallbackToAnonymous: true)
        }
    }

    func login(identifier: String, password: String) async {
        await perform {
            _ = try await self.authService.login(identifier: identifier, password: password)
            await self.refreshFromBackend(fallbackToAnonymous: false)
        }
    }

    func register(username: String, email: String, password: String) async {
        await perform {
            _ = try await self.authService.register(
                username: username,
                email: email,
                password: password
            )
            await self.refreshFromBackend(fallbackToAnonymous: false)
        }
    }

    func logout() {
        authService.logout()
        state = .anonymous
        lastError = nil
    }

    /// Persist profile fields, then refresh the in-memory session user.
    func updateProfile(
        displayName: String?,
        age: Int?,
        sex: String?,
        phone: String?,
        city: String?
    ) async {
        await perform {
            let me = try await self.authService.updateProfile(
                displayName: displayName,
                age: age,
                sex: sex,
                phone: phone,
                city: city
            )
            self.state = .authenticated(AuthenticatedUser(from: me))
        }
    }

    private func refreshFromBackend(fallbackToAnonymous: Bool) async {
        do {
            let me = try await authService.me()
            self.state = .authenticated(AuthenticatedUser(from: me))
        } catch APIError.unauthorized {
            authService.logout()
            self.state = .anonymous
        } catch {
            if fallbackToAnonymous {
                self.state = .anonymous
            } else {
                self.lastError = error.localizedDescription
            }
        }
    }

    private func perform(_ block: @escaping () async throws -> Void) async {
        isWorking = true
        lastError = nil
        defer { isWorking = false }
        do {
            try await block()
        } catch {
            self.lastError = error.localizedDescription
        }
    }
}
