import SwiftUI

/// Brand palette mirroring the web design tokens in
/// `frontend-web/tailwind.config.js`. Keep these in sync when changing the
/// web theme so the native app reads as the same product.
enum BrandColors {
    /// App shell background (`primary.surface` on web).
    static let primary = Color(hex: 0xF3F5F7)
    /// Cards and elevated panels (`clinical.base` / web `.card`).
    static let primarySurface = Color(hex: 0xF8F9FA)
    /// Nested inset blocks inside cards (`primary.50`).
    static let insetSurface = Color(hex: 0xE3E7EB)
    /// Page wash behind layered screens.
    static let layerWash = Color(hex: 0xE8ECEF)
    /// Accent-tinted section headers (`accent.200`).
    static let accentHighlight = Color(hex: 0xB3D4F0)
    /// Body text on light surfaces (`primary.ink`).
    static let primaryInk = Color(hex: 0x2F353A)
    /// Input borders and dividers (`primary.200` / `clinical.border`).
    static let secondaryNeutral = Color(hex: 0xCDD3D9)
    /// Text on dark chrome (`secondary.ink`).
    static let secondaryInk = Color(hex: 0xFFFFFF)
    /// Dark header/footer chrome (`secondary.900`).
    static let secondaryDark = Color(hex: 0x2F353A)
    /// Primary CTA and links (`accent.DEFAULT`).
    static let accent = Color(hex: 0x0057B7)
    /// Pressed/hover accent (`accent.600`).
    static let accentHover = Color(hex: 0x004494)
    /// Text on accent buttons (`accent.ink`).
    static let accentInk = Color.white
    /// Secondary body/meta text (`clinical.muted`).
    static let muted = Color(hex: 0x6B7280)
}

private extension Color {
    init(hex: UInt32, alpha: Double = 1.0) {
        let red = Double((hex >> 16) & 0xFF) / 255.0
        let green = Double((hex >> 8) & 0xFF) / 255.0
        let blue = Double(hex & 0xFF) / 255.0
        self.init(.sRGB, red: red, green: green, blue: blue, opacity: alpha)
    }
}
