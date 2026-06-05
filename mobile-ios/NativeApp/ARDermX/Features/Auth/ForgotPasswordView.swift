import SwiftUI

/// Password reset request sheet launched from `LoginView`.
struct ForgotPasswordView: View {

    @EnvironmentObject private var environment: AppEnvironment
    @Environment(\.dismiss) private var dismiss

    @State private var email = ""
    @State private var isWorking = false
    @State private var errorMessage: String?
    @State private var successMessage: String?

    var body: some View {
        NavigationView {
            MarketingBackground {
                ScrollView {
                    VStack(alignment: .leading, spacing: 16) {
                        Text("Enter the email on your account. If it exists, we will send reset instructions.")
                            .font(.callout)
                            .foregroundColor(BrandColors.primaryInk.opacity(0.8))

                        AuthFormField(
                            title: "Email",
                            text: $email,
                            isSecure: false,
                            textContentType: .emailAddress,
                            autocapitalization: .never
                        )

                        if let errorMessage {
                            Text(errorMessage)
                                .font(.footnote)
                                .foregroundColor(.red)
                        }

                        if let successMessage {
                            Text(successMessage)
                                .font(.footnote)
                                .foregroundColor(BrandColors.primaryInk)
                                .padding(12)
                                .frame(maxWidth: .infinity, alignment: .leading)
                                .background(Color.green.opacity(0.12))
                                .clipShape(RoundedRectangle(cornerRadius: 10))
                        }

                        Button {
                            Task { await submit() }
                        } label: {
                            HStack {
                                Spacer()
                                if isWorking {
                                    ProgressView()
                                        .progressViewStyle(.circular)
                                        .tint(BrandColors.accentInk)
                                } else {
                                    Text("Send reset link")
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
                        .disabled(isWorking || email.isEmpty)
                        .opacity(isWorking || email.isEmpty ? 0.6 : 1)
                    }
                    .liquidGlassPanel()
                    .padding(24)
                }
            }
            .navigationTitle("Forgot password")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Close") { dismiss() }
                }
            }
        }
        .navigationViewStyle(.stack)
    }

    private func submit() async {
        isWorking = true
        errorMessage = nil
        successMessage = nil
        defer { isWorking = false }

        do {
            let response = try await environment.authService.requestPasswordReset(
                email: email.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
            )
            var message = response.message
            if let token = response.debugResetToken, !token.isEmpty {
                message += "\n\nDev token: \(token)"
            }
            successMessage = message
        } catch {
            errorMessage = error.localizedDescription
        }
    }
}
