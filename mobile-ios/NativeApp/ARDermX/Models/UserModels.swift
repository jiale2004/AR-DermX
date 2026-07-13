import Foundation

/// Lightweight in-memory representation of the authenticated user.
struct AuthenticatedUser: Equatable {
    let id: String
    let email: String
    let isSysadmin: Bool
    let displayName: String?
    let age: Int?
    let sex: String?
    let phone: String?
    let city: String?

    init(from response: MeResponse) {
        self.id = response.id
        self.email = response.email
        self.isSysadmin = response.isSysadmin
        self.displayName = response.displayName
        self.age = response.age
        self.sex = response.sex
        self.phone = response.phone
        self.city = response.city
    }

    init(
        id: String,
        email: String,
        isSysadmin: Bool,
        displayName: String? = nil,
        age: Int? = nil,
        sex: String? = nil,
        phone: String? = nil,
        city: String? = nil
    ) {
        self.id = id
        self.email = email
        self.isSysadmin = isSysadmin
        self.displayName = displayName
        self.age = age
        self.sex = sex
        self.phone = phone
        self.city = city
    }

    /// Prefer display name for greetings; fall back to login username.
    var greetingName: String {
        if let displayName, !displayName.isEmpty {
            return displayName
        }
        return id
    }
}

/// Mirrors `backend/app/schemas/me.py::UserScanOut`.
/// `confidenceScore` is a percentage (0–100), matching live verify `confidence (%)`.
struct UserScan: Decodable, Identifiable {
    let id: Int
    let diseaseCode: String
    let diseaseName: String
    let confidenceScore: Double
    let scanMode: String?
    let hasOriginalImage: Bool?
    let hasGradcam: Bool?

    var scanModeDisplayName: String {
        switch scanMode {
        case "live_ar":
            return "Live AR Scan"
        case "static_capture":
            return "Photo Capture"
        default:
            return "Scan"
        }
    }

    var canExportOriginalImage: Bool { hasOriginalImage == true }
    var canExportGradcam: Bool { hasGradcam == true }
}
