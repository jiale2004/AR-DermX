import SwiftUI

/// Frosted panel for legible content on top of the fluid backdrop.
struct LiquidGlassPanel: ViewModifier {
    func body(content: Content) -> some View {
        content
            .padding(20)
            .background(
                RoundedRectangle(cornerRadius: 16, style: .continuous)
                    .fill(BrandColors.primarySurface.opacity(0.78))
                    .background(
                        RoundedRectangle(cornerRadius: 16, style: .continuous)
                            .fill(.ultraThinMaterial)
                    )
            )
            .overlay(
                RoundedRectangle(cornerRadius: 16, style: .continuous)
                    .stroke(Color.white.opacity(0.22), lineWidth: 1)
            )
            .shadow(color: .black.opacity(0.18), radius: 10, y: 4)
    }
}

extension View {
    func liquidGlassPanel() -> some View {
        modifier(LiquidGlassPanel())
    }
}
