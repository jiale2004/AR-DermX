import SwiftUI

struct ForgotPasswordView: View {

    @Environment(\.dismiss) private var dismiss
    @EnvironmentObject private var environment: AppEnvironment

    @State private var email: String = ""
    @State private var message: String?
    @State private var error: String?
    @State private var debugToken: String?
    @State private var isWorking: Bool = false

    var body: some View {
        NavigationView {
            ZStack {
                BrandColors.primary.ignoresSafeArea()
                ScrollView {
                    VStack(alignment: .leading, spacing: 16) {
                        Text("Reset your password")
                            .font(.system(size: 22, weight: .bold))
                            .foregroundColor(BrandColors.primaryInk)
                        Text("We will send a reset link to your email. In local development, the token is returned in the response.")
                            .font(.footnote)
                            .foregroundColor(BrandColors.primaryInk.opacity(0.7))

                        TextField("Email", text: $email)
                            .keyboardType(.emailAddress)
                            .textInputAutocapitalization(.never)
                            .autocorrectionDisabled()
                            .padding(12)
                            .background(BrandColors.primarySurface)
                            .clipShape(RoundedRectangle(cornerRadius: 8))

                        Button {
                            Task { await request() }
                        } label: {
                            HStack {
                                Spacer()
                                Text(isWorking ? "Sending…" : "Send reset link")
                                    .font(.system(size: 17, weight: .bold))
                                Spacer()
                            }
                            .padding(.vertical, 14)
                            .background(BrandColors.accent)
                            .foregroundColor(BrandColors.accentInk)
                            .clipShape(RoundedRectangle(cornerRadius: 10))
                        }
                        .disabled(isWorking)

                        if let message = message {
                            Text(message).font(.footnote).foregroundColor(BrandColors.primaryInk)
                        }
                        if let debugToken = debugToken {
                            Text("Dev token: \(debugToken)")
                                .font(.system(.footnote, design: .monospaced))
                                .foregroundColor(BrandColors.primaryInk)
                        }
                        if let error = error {
                            Text(error).font(.footnote).foregroundColor(.red)
                        }
                    }
                    .padding(20)
                }
            }
            .navigationTitle("Forgot password")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("Close") { dismiss() }
                }
            }
        }
        .navigationViewStyle(.stack)
    }

    private func request() async {
        isWorking = true
        defer { isWorking = false }
        do {
            let response = try await environment.authService.requestPasswordReset(email: email)
            message = response.message
            debugToken = response.debugResetToken
        } catch {
            self.error = error.localizedDescription
        }
    }
}
