import SwiftUI

/// Brand palette mirroring the web design tokens in
/// `frontend-web/tailwind.config.js`. Keep these in sync when changing the
/// web theme so the native app reads as the same product.
enum BrandColors {
    static let primary = Color(hex: 0xE4E0E1)
    static let primarySurface = Color(hex: 0xFAFAFA)
    static let primaryInk = Color(hex: 0x493628)
    static let secondaryNeutral = Color(hex: 0xD6C0B3)
    static let secondaryInk = Color(hex: 0xF5F2F0)
    static let secondaryDark = Color(hex: 0x493628)
    static let accent = Color(hex: 0xAB886D)
    static let accentHover = Color(hex: 0x957359)
    static let accentInk = Color.white

    /// Fluid marketing backdrop (aligned with web `FluidBackgroundRenderer`).
    static let fluidDeepBlue = Color(hex: 0x9AB17A)
    static let fluidMint = Color(hex: 0xE4DFB5)
}

private extension Color {
    init(hex: UInt32, alpha: Double = 1.0) {
        let red = Double((hex >> 16) & 0xFF) / 255.0
        let green = Double((hex >> 8) & 0xFF) / 255.0
        let blue = Double(hex & 0xFF) / 255.0
        self.init(.sRGB, red: red, green: green, blue: blue, opacity: alpha)
    }
}
