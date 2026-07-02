import SwiftUI

/// Account and app-level settings. Logout lives here, not in the home tab,
/// so the user is unlikely to trigger it accidentally.
struct SettingsView: View {

    @EnvironmentObject private var session: AuthSession
    @EnvironmentObject private var environment: AppEnvironment

    var body: some View {
        NavigationView {
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    ClinicalLayerCard(title: "Account") {
                        if let user = session.currentUser {
                            labelRow("Username", value: user.id)
                            Divider()
                            labelRow("Email", value: user.email)
                        } else {
                            Text("Not signed in")
                                .foregroundColor(BrandColors.muted)
                        }
                    }

                    ClinicalLayerCard(title: "Backend", headerTint: BrandColors.insetSurface) {
                        labelRow("API base URL", value: environment.configuration.baseURL.absoluteString)
                        Divider()
                        labelRow(
                            "Unity AR available",
                            value: environment.unityBridge.isAvailable ? "Yes" : "No"
                        )
                    }

                    Button(role: .destructive) {
                        session.logout()
                    } label: {
                        Text("Sign out")
                            .font(.headline)
                            .frame(maxWidth: .infinity)
                            .padding(.vertical, 14)
                    }
                    .buttonStyle(.plain)
                    .background(BrandColors.primarySurface)
                    .foregroundColor(.red)
                    .clipShape(RoundedRectangle(cornerRadius: 12))
                    .overlay(
                        RoundedRectangle(cornerRadius: 12)
                            .stroke(Color.red.opacity(0.35), lineWidth: 1)
                    )

                    Text("AR-DermX may make mistakes. Always seek professional medical advice. Use at your own risk.")
                        .font(.footnote)
                        .foregroundColor(BrandColors.muted)
                        .padding(.horizontal, 4)
                }
                .padding(20)
            }
            .appScreenBackground()
            .navigationTitle("Settings")
        }
        .navigationViewStyle(.stack)
    }

    private func labelRow(_ label: String, value: String) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(label)
                .font(.caption)
                .foregroundColor(BrandColors.muted)
            Text(value)
                .font(.callout)
                .foregroundColor(BrandColors.primaryInk)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }
}
