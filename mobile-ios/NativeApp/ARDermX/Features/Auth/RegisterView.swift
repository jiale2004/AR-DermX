import SwiftUI

/// Account registration sheet launched from `LoginView`.
struct RegisterView: View {

    @EnvironmentObject private var session: AuthSession
    @Environment(\.dismiss) private var dismiss

    @State private var username = ""
    @State private var email = ""
    @State private var password = ""

    var body: some View {
        NavigationView {
            MarketingBackground {
                ScrollView {
                    VStack(alignment: .leading, spacing: 16) {
                        Text("Create your AR-DermX account to save scan history and sync results.")
                            .font(.callout)
                            .foregroundColor(BrandColors.primaryInk.opacity(0.8))

                        AuthFormField(
                            title: "Username",
                            text: $username,
                            isSecure: false,
                            textContentType: .username,
                            autocapitalization: .never
                        )

                        AuthFormField(
                            title: "Email",
                            text: $email,
                            isSecure: false,
                            textContentType: .emailAddress,
                            autocapitalization: .never
                        )

                        AuthFormField(
                            title: "Password",
                            text: $password,
                            isSecure: true,
                            textContentType: .newPassword,
                            autocapitalization: .never
                        )

                        Text("Minimum 8 characters.")
                            .font(.caption)
                            .foregroundColor(BrandColors.primaryInk.opacity(0.6))

                        if let error = session.lastError {
                            Text(error)
                                .font(.footnote)
                                .foregroundColor(.red)
                        }

                        Button {
                            Task {
                                await session.register(
                                    username: username,
                                    email: email,
                                    password: password
                                )
                                if session.currentUser != nil {
                                    dismiss()
                                }
                            }
                        } label: {
                            HStack {
                                Spacer()
                                if session.isWorking {
                                    ProgressView()
                                        .progressViewStyle(.circular)
                                        .tint(BrandColors.accentInk)
                                } else {
                                    Text("Create account")
                                        .font(.headline)
                                }
                                Spacer()
                            }
                            .padding(.vertical, 14)
                        }
                        .buttonStyle(.plain)
                        .background(BrandColors.accent)
                        .foregroundColor(BrandColors.accentInk)
                        .clipShape(RoundedRectangle(cornerRadius: 12))
                        .disabled(!canSubmit || session.isWorking)
                        .opacity(!canSubmit || session.isWorking ? 0.6 : 1)
                    }
                    .liquidGlassPanel()
                    .padding(24)
                }
            }
            .navigationTitle("Register")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Close") { dismiss() }
                }
            }
        }
        .navigationViewStyle(.stack)
    }

    private var canSubmit: Bool {
        !username.isEmpty && !email.isEmpty && password.count >= 8
    }
}
