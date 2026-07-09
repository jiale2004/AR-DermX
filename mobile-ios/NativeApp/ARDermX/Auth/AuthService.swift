import Foundation

/// Backend-facing authentication operations.
///
/// Encapsulates calls to `/auth/*` and persists the resulting JWT in the
/// Keychain. The service is intentionally `actor`-free: the underlying
/// `APIClient` is already thread-safe and SwiftUI views call into this from
/// the main thread via async/await.
final class AuthService {

    private let apiClient: APIClient
    private let keychain: KeychainStore

    init(apiClient: APIClient, keychain: KeychainStore) {
        self.apiClient = apiClient
        self.keychain = keychain
    }

    func register(
        username: String,
        email: String,
        password: String
    ) async throws -> TokenResponse {
        let payload = RegisterRequest(
            username: username,
            email: email,
            password: password
        )
        let response: TokenResponse = try await apiClient.send(
            .post,
            path: "auth/register",
            body: payload
        )
        keychain.writeToken(response.accessToken)
        return response
    }

    func login(identifier: String, password: String) async throws -> TokenResponse {
        let trimmed = identifier.trimmingCharacters(in: .whitespacesAndNewlines)
        let payload: LoginRequest = trimmed.contains("@")
            ? .email(trimmed.lowercased(), password: password)
            : .userId(trimmed, password: password)
        let response: TokenResponse = try await apiClient.send(
            .post,
            path: "auth/login",
            body: payload
        )
        keychain.writeToken(response.accessToken)
        return response
    }

    func me() async throws -> MeResponse {
        try await apiClient.send(.get, path: "auth/me", authenticated: true)
    }

    func updateProfile(
        displayName: String?,
        age: Int?,
        sex: String?,
        phone: String?,
        city: String?
    ) async throws -> MeResponse {
        let payload = ProfileUpdateRequest(
            displayName: displayName,
            age: age,
            sex: sex,
            phone: phone,
            city: city
        )
        return try await apiClient.send(
            .patch,
            path: "me/profile",
            body: payload,
            authenticated: true
        )
    }

    func requestPasswordReset(email: String) async throws -> ForgotPasswordResponse {
        let payload = ForgotPasswordRequest(email: email)
        return try await apiClient.send(.post, path: "auth/forgot-password", body: payload)
    }

    func resetPassword(token: String, newPassword: String) async throws -> MessageResponse {
        let payload = ResetPasswordRequest(token: token, newPassword: newPassword)
        return try await apiClient.send(.post, path: "auth/reset-password", body: payload)
    }

    func logout() {
        keychain.clearToken()
    }
}
