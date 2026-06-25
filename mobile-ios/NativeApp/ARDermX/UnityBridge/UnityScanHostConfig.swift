import Foundation

/// API credentials and base URL passed from Swift into Unity for live scan networking.
struct UnityScanHostConfig: Equatable {
    let apiBaseURL: URL
    let accessToken: String?
}
