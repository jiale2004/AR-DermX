import Foundation

/// Persists FR-02 consent acceptance on-device (Terms, Privacy, camera use).
final class ConsentStore {

    static let shared = ConsentStore()

    private let defaults: UserDefaults
    private let consentKey = "consent.cameraAndTerms.v1"

    init(defaults: UserDefaults = .standard) {
        self.defaults = defaults
    }

    var hasAcceptedConsent: Bool {
        defaults.bool(forKey: consentKey)
    }

    func acceptConsent() {
        defaults.set(true, forKey: consentKey)
    }

    func clearConsent() {
        defaults.removeObject(forKey: consentKey)
    }
}
