import SwiftUI

/// Sign-in screen shown when `AuthSession.state == .anonymous`.
struct LoginView: View {

    @EnvironmentObject private var session: AuthSession
    @EnvironmentObject private var environment: AppEnvironment

    @State private var identifier = ""
    @State private var password = ""
    @State private var showsRegister = false
    @State private var showsForgotPassword = false

    var body: some View {
        MarketingBackground {
            ScrollView {
                VStack(spacing: 20) {
                    header
                    form
                    footerLinks
                }
                .padding(.horizontal, 24)
                .padding(.vertical, 32)
            }
        }
        .sheet(isPresented: $showsRegister) {
            RegisterView()
        }
        .sheet(isPresented: $showsForgotPassword) {
            ForgotPasswordView()
        }
    }

    private var header: some View {
        VStack(spacing: 8) {
            Text("AR-DermX")
                .font(.system(size: 14, weight: .semibold))
                .tracking(2)
                .foregroundColor(BrandColors.accent)
            Text("Sign in")
                .font(.system(size: 32, weight: .bold))
                .foregroundColor(BrandColors.primaryInk)
            Text("Use your email or username.")
                .font(.callout)
                .foregroundColor(BrandColors.primaryInk.opacity(0.75))
        }
        .frame(maxWidth: .infinity)
    }

    private var form: some View {
        VStack(alignment: .leading, spacing: 16) {
            if let warning = environment.configuration.deviceWarning {
                Text(warning)
                    .font(.footnote)
                    .foregroundColor(BrandColors.primaryInk)
                    .padding(12)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(Color.orange.opacity(0.15))
                    .clipShape(RoundedRectangle(cornerRadius: 10))
            }

            AuthFormField(
                title: "Email or username",
                text: $identifier,
                isSecure: false,
                textContentType: .username,
                autocapitalization: .never
            )

            AuthFormField(
                title: "Password",
                text: $password,
                isSecure: true,
                textContentType: .password,
                autocapitalization: .never
            )

            Button("Forgot password?") {
                showsForgotPassword = true
            }
            .font(.footnote.weight(.medium))
            .foregroundColor(BrandColors.accent)
            .frame(maxWidth: .infinity, alignment: .trailing)

            if let error = session.lastError {
                Text(error)
                    .font(.footnote)
                    .foregroundColor(.red)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }

            Button {
                Task {
                    await session.login(identifier: identifier, password: password)
                }
            } label: {
                HStack {
                    Spacer()
                    if session.isWorking {
                        ProgressView()
                            .progressViewStyle(.circular)
                            .tint(BrandColors.accentInk)
                    } else {
                        Text("Sign in")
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
            .disabled(session.isWorking || identifier.isEmpty || password.isEmpty)
            .opacity(session.isWorking || identifier.isEmpty || password.isEmpty ? 0.6 : 1)
        }
        .liquidGlassPanel()
    }

    private var footerLinks: some View {
        VStack(spacing: 12) {
            Button("Create an account") {
                showsRegister = true
            }
            .font(.callout.weight(.medium))
            .foregroundColor(BrandColors.accent)
        }
    }
}
