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
    let sex: String?
    let phone: String?
    let city: String?
}

/// Allowed `sex` values for `PATCH /me/profile`.
enum ProfileSex: String, CaseIterable, Identifiable {
    case female
    case male
    case other
    case preferNotToSay = "prefer_not_to_say"

    var id: String { rawValue }

    var displayLabel: String {
        switch self {
        case .female: return "Female"
        case .male: return "Male"
        case .other: return "Other"
        case .preferNotToSay: return "Prefer not to say"
        }
    }

    static func from(apiValue: String?) -> ProfileSex? {
        guard let apiValue, !apiValue.isEmpty else { return nil }
        return ProfileSex(rawValue: apiValue)
    }
}

/// Mirrors `backend/app/schemas/me.py::ProfileUpdateRequest`.
/// Always encodes keys (including JSON null) so the backend can clear fields.
struct ProfileUpdateRequest: Encodable {
    let displayName: String?
    let age: Int?
    let sex: String?
    let phone: String?
    let city: String?

    enum CodingKeys: String, CodingKey {
        case displayName
        case age
        case sex
        case phone
        case city
    }

    func encode(to encoder: Encoder) throws {
        var container = encoder.container(keyedBy: CodingKeys.self)
        try container.encode(displayName, forKey: .displayName)
        try container.encode(age, forKey: .age)
        try container.encode(sex, forKey: .sex)
        try container.encode(phone, forKey: .phone)
        try container.encode(city, forKey: .city)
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
