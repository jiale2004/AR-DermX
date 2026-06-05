import SwiftUI

/// Shared labeled text field for auth forms.
struct AuthFormField: View {

    let title: String
    @Binding var text: String
    let isSecure: Bool
    let textContentType: UITextContentType?
    let autocapitalization: TextInputAutocapitalization

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(title)
                .font(.subheadline.weight(.medium))
                .foregroundColor(BrandColors.primaryInk)

            Group {
                if isSecure {
                    SecureField(title, text: $text)
                } else {
                    TextField(title, text: $text)
                }
            }
            .textContentType(textContentType)
            .textInputAutocapitalization(autocapitalization)
            .autocorrectionDisabled()
            .padding(.horizontal, 12)
            .padding(.vertical, 10)
            .background(BrandColors.primarySurface)
            .foregroundColor(BrandColors.primaryInk)
            .clipShape(RoundedRectangle(cornerRadius: 10))
            .overlay(
                RoundedRectangle(cornerRadius: 10)
                    .stroke(BrandColors.secondaryNeutral.opacity(0.6), lineWidth: 1)
            )
        }
    }
}
