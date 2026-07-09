import SwiftUI
import UIKit

/// Account and app-level settings. Logout lives here, not in the home tab,
/// so the user is unlikely to trigger it accidentally.
struct SettingsView: View {

    @EnvironmentObject private var session: AuthSession
    @EnvironmentObject private var environment: AppEnvironment

    @FocusState private var focusedField: ProfileField?

    @State private var displayNameDraft: String = ""
    @State private var ageDraft: String = ""
    @State private var sexDraft: ProfileSex? = nil
    @State private var phoneDraft: String = ""
    @State private var cityDraft: String = ""
    @State private var saveMessage: String?
    @State private var didHydrateProfile = false

    private enum ProfileField: Hashable {
        case displayName
        case age
        case phone
        case city
    }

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

                    if session.currentUser != nil {
                        ClinicalLayerCard(title: "Profile") {
                            VStack(alignment: .leading, spacing: 12) {
                                profileTextField(
                                    title: "Display name",
                                    placeholder: "Name shown in the app",
                                    text: $displayNameDraft,
                                    field: .displayName,
                                    contentType: .name,
                                    keyboard: .default,
                                    autocapitalization: .words
                                )

                                profileTextField(
                                    title: "Age",
                                    placeholder: "Optional, 1–120",
                                    text: $ageDraft,
                                    field: .age,
                                    contentType: nil,
                                    keyboard: .numberPad,
                                    autocapitalization: .never
                                )

                                Text("Sex")
                                    .font(.caption)
                                    .foregroundColor(BrandColors.muted)
                                Picker("Sex", selection: $sexDraft) {
                                    Text("Not set").tag(Optional<ProfileSex>.none)
                                    ForEach(ProfileSex.allCases) { option in
                                        Text(option.displayLabel).tag(Optional(option))
                                    }
                                }
                                .pickerStyle(.menu)
                                .padding(10)
                                .frame(maxWidth: .infinity, alignment: .leading)
                                .background(BrandColors.insetSurface)
                                .clipShape(RoundedRectangle(cornerRadius: 8))

                                profileTextField(
                                    title: "Phone",
                                    placeholder: "Optional contact number",
                                    text: $phoneDraft,
                                    field: .phone,
                                    contentType: .telephoneNumber,
                                    keyboard: .phonePad,
                                    autocapitalization: .never
                                )

                                profileTextField(
                                    title: "City",
                                    placeholder: "Optional city or locality",
                                    text: $cityDraft,
                                    field: .city,
                                    contentType: .addressCity,
                                    keyboard: .default,
                                    autocapitalization: .words
                                )

                                if let saveMessage {
                                    Text(saveMessage)
                                        .font(.footnote)
                                        .foregroundColor(
                                            session.lastError == nil
                                                ? BrandColors.accent
                                                : .red
                                        )
                                }

                                if let error = session.lastError, saveMessage == nil {
                                    Text(error)
                                        .font(.footnote)
                                        .foregroundColor(.red)
                                }

                                Button {
                                    Task { await saveProfile() }
                                } label: {
                                    Text(session.isWorking ? "Saving…" : "Save profile")
                                        .font(.headline)
                                        .frame(maxWidth: .infinity)
                                        .padding(.vertical, 12)
                                }
                                .buttonStyle(.plain)
                                .background(BrandColors.accent)
                                .foregroundColor(.white)
                                .clipShape(RoundedRectangle(cornerRadius: 10))
                                .disabled(session.isWorking)
                            }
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
                        dismissKeyboard()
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
            .onAppear { hydrateProfileFieldsIfNeeded() }
            .toolbar {
                ToolbarItemGroup(placement: .keyboard) {
                    Spacer()
                    Button("Done") { dismissKeyboard() }
                }
            }
        }
        .navigationViewStyle(.stack)
    }

    private func profileTextField(
        title: String,
        placeholder: String,
        text: Binding<String>,
        field: ProfileField,
        contentType: UITextContentType?,
        keyboard: UIKeyboardType,
        autocapitalization: TextInputAutocapitalization
    ) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(title)
                .font(.caption)
                .foregroundColor(BrandColors.muted)
            TextField(placeholder, text: text)
                .textContentType(contentType)
                .keyboardType(keyboard)
                .textInputAutocapitalization(autocapitalization)
                .disableAutocorrection(true)
                .focused($focusedField, equals: field)
                .submitLabel(field == .city ? .done : .next)
                .onSubmit {
                    switch field {
                    case .displayName:
                        focusedField = .age
                    case .age:
                        focusedField = .phone
                    case .phone:
                        focusedField = .city
                    case .city:
                        dismissKeyboard()
                    }
                }
                .padding(10)
                .background(BrandColors.insetSurface)
                .clipShape(RoundedRectangle(cornerRadius: 8))
        }
    }

    private func dismissKeyboard() {
        focusedField = nil
        UIApplication.shared.sendAction(
            #selector(UIResponder.resignFirstResponder),
            to: nil,
            from: nil,
            for: nil
        )
    }

    private func hydrateProfileFieldsIfNeeded() {
        guard !didHydrateProfile, let user = session.currentUser else { return }
        displayNameDraft = user.displayName ?? ""
        if let age = user.age {
            ageDraft = String(age)
        } else {
            ageDraft = ""
        }
        sexDraft = ProfileSex.from(apiValue: user.sex)
        phoneDraft = user.phone ?? ""
        cityDraft = user.city ?? ""
        didHydrateProfile = true
    }

    private func saveProfile() async {
        dismissKeyboard()
        saveMessage = nil
        let trimmedName = displayNameDraft.trimmingCharacters(in: .whitespacesAndNewlines)
        let nameValue: String? = trimmedName.isEmpty ? nil : trimmedName

        let ageValue: Int?
        let ageTrimmed = ageDraft.trimmingCharacters(in: .whitespacesAndNewlines)
        if ageTrimmed.isEmpty {
            ageValue = nil
        } else if let parsed = Int(ageTrimmed), (1...120).contains(parsed) {
            ageValue = parsed
        } else {
            saveMessage = "Age must be a whole number between 1 and 120."
            return
        }

        let phoneTrimmed = phoneDraft.trimmingCharacters(in: .whitespacesAndNewlines)
        let cityTrimmed = cityDraft.trimmingCharacters(in: .whitespacesAndNewlines)

        await session.updateProfile(
            displayName: nameValue,
            age: ageValue,
            sex: sexDraft?.rawValue,
            phone: phoneTrimmed.isEmpty ? nil : phoneTrimmed,
            city: cityTrimmed.isEmpty ? nil : cityTrimmed
        )
        dismissKeyboard()
        if session.lastError == nil {
            saveMessage = "Profile saved."
            didHydrateProfile = false
            hydrateProfileFieldsIfNeeded()
        } else {
            saveMessage = nil
        }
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
