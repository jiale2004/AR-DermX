import Foundation

/// Mirrors `backend/app/schemas/auth.py::RegisterRequest`.
struct RegisterRequest: Encodable {
    let username: String
    let email: String
    let password: String
}

/// Mirrors `backend/app/schemas/auth.py::LoginRequest`.
///
/// FastAPI requires exactly one of `email` or `user_id`. Use the static
/// factory methods to construct a valid payload.
struct LoginRequest: Encodable {
    let email: String?
    let userId: String?
    let password: String

    static func email(_ value: String, password: String) -> LoginRequest {
        LoginRequest(email: value, userId: nil, password: password)
    }

    static func userId(_ value: String, password: String) -> LoginRequest {
        LoginRequest(email: nil, userId: value, password: password)
    }
}

/// Mirrors `backend/app/schemas/auth.py::TokenResponse`.
struct TokenResponse: Decodable {
    let accessToken: String
    let tokenType: String
    let userId: String
    let isSysadmin: Bool
}

/// Mirrors `backend/app/schemas/auth.py::MeResponse`.
struct MeResponse: Decodable {
    let id: String
    let email: String
    let isSysadmin: Bool
    let displayName: String?
    let age: Int?
}

/// Mirrors `backend/app/schemas/me.py::ProfileUpdateRequest`.
/// Always encodes both keys (including JSON null) so the backend can clear fields.
struct ProfileUpdateRequest: Encodable {
    let displayName: String?
    let age: Int?

    enum CodingKeys: String, CodingKey {
        case displayName
        case age
    }

    func encode(to encoder: Encoder) throws {
        var container = encoder.container(keyedBy: CodingKeys.self)
        try container.encode(displayName, forKey: .displayName)
        try container.encode(age, forKey: .age)
    }
}

/// Mirrors `backend/app/schemas/auth.py::ForgotPasswordRequest/Response`.
struct ForgotPasswordRequest: Encodable {
    let email: String
}

struct ForgotPasswordResponse: Decodable {
    let message: String
    let debugResetToken: String?
}

/// Mirrors `backend/app/schemas/auth.py::ResetPasswordRequest`.
struct ResetPasswordRequest: Encodable {
    let token: String
    let newPassword: String
}

/// Generic message envelope used for several auth/reset endpoints.
struct MessageResponse: Decodable {
    let message: String
}
