import SwiftUI

/// FR-02: Terms of Service, Privacy Policy, and camera consent before first scan.
struct ConsentView: View {

    let onAccepted: () -> Void
    let onCancelled: () -> Void

    @State private var acceptedTerms = false
    @State private var acceptedCamera = false
    @State private var showTerms = false
    @State private var showPrivacy = false

    var body: some View {
        NavigationView {
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    Text("Before you scan")
                        .font(.system(size: 24, weight: .bold))
                        .foregroundColor(BrandColors.primaryInk)

                    Text(
                        "AR-DermX needs your consent to use the camera for skin screening. "
                        + "Please review the Terms of Service and Privacy Policy."
                    )
                    .font(.callout)
                    .foregroundColor(BrandColors.primaryInk.opacity(0.85))

                    VStack(alignment: .leading, spacing: 10) {
                        Button("View Terms of Service") { showTerms = true }
                            .foregroundColor(BrandColors.accent)
                        Button("View Privacy Policy") { showPrivacy = true }
                            .foregroundColor(BrandColors.accent)
                    }
                    .font(.callout.weight(.semibold))

                    Toggle(isOn: $acceptedTerms) {
                        Text("I have read and agree to the Terms of Service and Privacy Policy.")
                            .font(.footnote)
                            .foregroundColor(BrandColors.primaryInk)
                    }
                    .toggleStyle(CheckboxToggleStyle())

                    Toggle(isOn: $acceptedCamera) {
                        Text(
                            "I consent to camera access for capturing skin images for "
                            + "AI-assisted screening (not a medical diagnosis)."
                        )
                        .font(.footnote)
                        .foregroundColor(BrandColors.primaryInk)
                    }
                    .toggleStyle(CheckboxToggleStyle())

                    Button {
                        ConsentStore.shared.acceptConsent()
                        onAccepted()
                    } label: {
                        HStack {
                            Spacer()
                            Text("Continue to scan")
                                .font(.headline)
                            Spacer()
                        }
                        .padding(.vertical, 14)
                        .background(canContinue ? BrandColors.accent : BrandColors.accent.opacity(0.4))
                        .foregroundColor(BrandColors.accentInk)
                        .clipShape(RoundedRectangle(cornerRadius: 10))
                    }
                    .disabled(!canContinue)

                    Button("Cancel", action: onCancelled)
                        .font(.callout)
                        .foregroundColor(BrandColors.primaryInk.opacity(0.7))
                        .frame(maxWidth: .infinity)
                }
                .padding(20)
            }
            .appScreenBackground()
            .navigationTitle("Consent")
            .navigationBarTitleDisplayMode(.inline)
            .sheet(isPresented: $showTerms) {
                LegalDocumentView(title: "Terms of Service", bodyText: LegalDocuments.termsOfService)
            }
            .sheet(isPresented: $showPrivacy) {
                LegalDocumentView(title: "Privacy Policy", bodyText: LegalDocuments.privacyPolicy)
            }
        }
        .navigationViewStyle(.stack)
    }

    private var canContinue: Bool {
        acceptedTerms && acceptedCamera
    }
}

/// Simple checkbox-style toggle for consent acknowledgements.
private struct CheckboxToggleStyle: ToggleStyle {
    func makeBody(configuration: Configuration) -> some View {
        Button {
            configuration.isOn.toggle()
        } label: {
            HStack(alignment: .top, spacing: 10) {
                Image(systemName: configuration.isOn ? "checkmark.square.fill" : "square")
                    .foregroundColor(configuration.isOn ? BrandColors.accent : BrandColors.primaryInk.opacity(0.45))
                    .font(.title3)
                configuration.label
            }
        }
        .buttonStyle(.plain)
    }
}

struct LegalDocumentView: View {
    let title: String
    let bodyText: String

    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationView {
            ScrollView {
                Text(bodyText)
                    .font(.body)
                    .foregroundColor(BrandColors.primaryInk)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(20)
            }
            .appScreenBackground()
            .navigationTitle(title)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button("Done") { dismiss() }
                }
            }
        }
        .navigationViewStyle(.stack)
    }
}

enum LegalDocuments {
    static let termsOfService = """
    AR-DermX Terms of Service

    AR-DermX is a screening and education tool. It does not provide medical diagnosis, \
    treatment, or emergency care. Outputs from the AI model are probabilistic estimates \
    and may be incorrect.

    By using AR-DermX you agree that:
    1. You will not rely on screening results as a substitute for professional medical advice.
    2. You will seek qualified clinical care for concerning or changing skin lesions.
    3. You will use the camera only to capture your own skin images for personal screening.
    4. You will not misuse the service to harm others or violate applicable law.

    The service may change, and features may be unavailable without notice. Use is at your own risk.
    """

    static let privacyPolicy = """
    AR-DermX Privacy Policy

    Camera access is used only to capture skin images for screening. When you are signed in, \
    scan images and Grad-CAM overlays may be stored on the server as file paths linked to your \
    account so you can review history and export reports.

    We use your account details (username, email, optional profile fields) for authentication \
    and personalisation. Passwords are stored as bcrypt hashes. Session access uses JWT tokens.

    Live AR sessions may analyse frames without permanently storing each frame. You may request \
    account-related data handling through your project administrator.

    AR-DermX is a screening aid, not a clinical diagnosis system.
    """
}
