import SwiftUI

/// Account and app-level settings. Logout lives here, not in the home tab,
/// so the user is unlikely to trigger it accidentally.
struct SettingsView: View {

    @EnvironmentObject private var session: AuthSession
    @EnvironmentObject private var environment: AppEnvironment

    var body: some View {
        NavigationView {
            List {
                Section("Account") {
                    if let user = session.currentUser {
                        labelRow("Username", value: user.id)
                        labelRow("Email", value: user.email)
                    } else {
                        Text("Not signed in")
                    }
                }

                Section("Backend") {
                    labelRow("API base URL", value: environment.configuration.baseURL.absoluteString)
                    labelRow("Unity AR available", value: environment.unityBridge.isAvailable ? "Yes" : "No")
                }

                Section {
                    Button(role: .destructive) {
                        session.logout()
                    } label: {
                        HStack {
                            Spacer()
                            Text("Sign out")
                            Spacer()
                        }
                    }
                }

                Section {
                    Text("AR-DermX may make mistakes. Always seek professional medical advice. Use at your own risk.")
                        .font(.footnote)
                        .foregroundColor(BrandColors.primaryInk.opacity(0.7))
                }
            }
            .navigationTitle("Settings")
        }
        .navigationViewStyle(.stack)
    }

    private func labelRow(_ label: String, value: String) -> some View {
        HStack {
            Text(label).foregroundColor(BrandColors.primaryInk)
            Spacer()
            Text(value).foregroundColor(BrandColors.primaryInk.opacity(0.7))
        }
    }
}
