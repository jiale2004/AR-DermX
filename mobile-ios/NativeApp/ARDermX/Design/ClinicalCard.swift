import SwiftUI

/// Layered card with accent header band — used across tabs and auth panels.
struct ClinicalLayerCard<Content: View>: View {

    let title: String?
    let headerTint: Color
    @ViewBuilder let content: () -> Content

    init(
        title: String? = nil,
        headerTint: Color = BrandColors.accentHighlight,
        @ViewBuilder content: @escaping () -> Content
    ) {
        self.title = title
        self.headerTint = headerTint
        self.content = content
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            if let title {
                HStack(spacing: 10) {
                    RoundedRectangle(cornerRadius: 2, style: .continuous)
                        .fill(BrandColors.accent)
                        .frame(width: 4, height: 22)
                    Text(title)
                        .font(.headline)
                        .foregroundColor(BrandColors.primaryInk)
                }
                .padding(.horizontal, 16)
                .padding(.vertical, 12)
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(headerTint.opacity(0.55))
            }

            VStack(alignment: .leading, spacing: 10) {
                content()
            }
            .padding(16)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(BrandColors.primarySurface)
        }
        .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 12, style: .continuous)
                .stroke(BrandColors.secondaryNeutral, lineWidth: 1)
        )
        .shadow(color: BrandColors.primaryInk.opacity(0.08), radius: 8, y: 4)
    }
}

/// Auth and sheet form container with accent stripe and inset body.
struct ClinicalPanel: ViewModifier {

    func body(content: Content) -> some View {
        VStack(spacing: 0) {
            BrandColors.accent
                .frame(height: 4)
            content
                .padding(20)
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(BrandColors.primarySurface)
        }
        .clipShape(RoundedRectangle(cornerRadius: 16, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 16, style: .continuous)
                .stroke(BrandColors.secondaryNeutral, lineWidth: 1)
        )
        .shadow(color: BrandColors.primaryInk.opacity(0.1), radius: 12, y: 6)
    }
}

extension View {
    func clinicalPanel() -> some View {
        modifier(ClinicalPanel())
    }
}
