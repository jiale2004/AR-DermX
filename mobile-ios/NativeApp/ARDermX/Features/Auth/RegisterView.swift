import SwiftUI

struct RegisterView: View {

    @EnvironmentObject private var session: AuthSession
    @Environment(\.dismiss) private var dismiss

    @State private var username: String = ""
    @State private var email: String = ""
    @State private var password: String = ""

    var body: some View {
        NavigationView {
            ZStack {
                BrandColors.primary.ignoresSafeArea()
                ScrollView {
                    VStack(alignment: .leading, spacing: 20) {
                        Text("Create account")
                            .font(.system(size: 26, weight: .bold))
                            .foregroundColor(BrandColors.primaryInk)

                        formField(label: "Username", text: $username, autocap: false)
                        formField(label: "Email", text: $email, keyboard: .emailAddress)
                        secureField(label: "Password", text: $password)

                        if let error = session.lastError {
                            Text(error).font(.footnote).foregroundColor(.red)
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
                                Text(session.isWorking ? "Creating…" : "Create account")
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
                }
            }
            .navigationTitle("Create account")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("Cancel") { dismiss() }
                }
            }
        }
        .navigationViewStyle(.stack)
    }

    private func formField(
        label: String,
        text: Binding<String>,
        autocap: Bool = true,
        keyboard: UIKeyboardType = .default
    ) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(label).font(.callout).foregroundColor(BrandColors.primaryInk)
            TextField("", text: text)
                .textInputAutocapitalization(autocap ? .sentences : .never)
                .keyboardType(keyboard)
                .autocorrectionDisabled()
                .padding(12)
                .background(BrandColors.primarySurface)
                .clipShape(RoundedRectangle(cornerRadius: 8))
        }
    }

    private func secureField(label: String, text: Binding<String>) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(label).font(.callout).foregroundColor(BrandColors.primaryInk)
            SecureField("", text: text)
                .padding(12)
                .background(BrandColors.primarySurface)
                .clipShape(RoundedRectangle(cornerRadius: 8))
        }
    }
}
