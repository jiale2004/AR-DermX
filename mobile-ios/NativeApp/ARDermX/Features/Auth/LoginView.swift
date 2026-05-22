import SwiftUI

/// Email/username + password sign-in. Sysadmin users are not handled by the
/// mobile app — they sign in on the web portal.
struct LoginView: View {

    @EnvironmentObject private var session: AuthSession
    @EnvironmentObject private var environment: AppEnvironment

    @State private var identifier: String = ""
    @State private var password: String = ""
    @State private var showRegister: Bool = false
    @State private var showForgotPassword: Bool = false

    var body: some View {
        NavigationView {
            ZStack {
                BrandColors.primary.ignoresSafeArea()
                ScrollView {
                    VStack(alignment: .leading, spacing: 24) {
                        header
                        formCard
                        footerLinks
                    }
                    .padding(.horizontal, 20)
                    .padding(.vertical, 28)
                }
            }
            .navigationTitle("")
            .navigationBarHidden(true)
            .sheet(isPresented: $showRegister) {
                RegisterView()
                    .environmentObject(session)
            }
            .sheet(isPresented: $showForgotPassword) {
                ForgotPasswordView()
            }
        }
        .navigationViewStyle(.stack)
    }

    private var header: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("AR-DermX")
                .font(.system(size: 14, weight: .semibold))
                .tracking(2)
                .foregroundColor(BrandColors.accent)
            Text("Sign in to continue")
                .font(.system(size: 28, weight: .bold))
                .foregroundColor(BrandColors.primaryInk)
            Text("Use your email or username (e.g. sysadmin / example@email.com).")
                .font(.system(size: 14))
                .foregroundColor(BrandColors.primaryInk.opacity(0.7))
        }
    }

    private var formCard: some View {
        VStack(alignment: .leading, spacing: 16) {
            VStack(alignment: .leading, spacing: 6) {
                Text("Email or username").font(.callout).foregroundColor(BrandColors.primaryInk)
                TextField("", text: $identifier)
                    .textInputAutocapitalization(.never)
                    .autocorrectionDisabled()
                    .padding(12)
                    .background(BrandColors.primarySurface)
                    .clipShape(RoundedRectangle(cornerRadius: 8))
            }
            VStack(alignment: .leading, spacing: 6) {
                Text("Password").font(.callout).foregroundColor(BrandColors.primaryInk)
                SecureField("", text: $password)
                    .padding(12)
                    .background(BrandColors.primarySurface)
                    .clipShape(RoundedRectangle(cornerRadius: 8))
            }

            if let error = session.lastError {
                Text(error)
                    .font(.footnote)
                    .foregroundColor(.red)
            }

            Button {
                Task {
                    await session.login(identifier: identifier, password: password)
                }
            } label: {
                HStack {
                    Spacer()
                    Text(session.isWorking ? "Signing in…" : "Sign in")
                        .font(.system(size: 17, weight: .bold))
                    Spacer()
                }
                .padding(.vertical, 14)
                .background(BrandColors.accent)
                .foregroundColor(BrandColors.accentInk)
                .clipShape(RoundedRectangle(cornerRadius: 10))
            }
            .disabled(session.isWorking)
        }
        .padding(20)
        .background(BrandColors.primarySurface)
        .clipShape(RoundedRectangle(cornerRadius: 16))
        .shadow(color: .black.opacity(0.06), radius: 6, y: 2)
    }

    private var footerLinks: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("API: \(environment.configuration.baseURL.absoluteString)")
                .font(.system(size: 11, design: .monospaced))
                .foregroundColor(BrandColors.primaryInk.opacity(0.55))
                .lineLimit(3)
                .fixedSize(horizontal: false, vertical: true)
            if let warning = environment.configuration.deviceWarning {
                Text(warning)
                    .font(.footnote)
                    .foregroundColor(.orange)
            }
            HStack {
                Button("Forgot password?") { showForgotPassword = true }
                    .foregroundColor(BrandColors.accent)
                Spacer()
                Button("Create account") { showRegister = true }
                    .foregroundColor(BrandColors.accent)
            }
            .font(.footnote)
        }
    }
}
