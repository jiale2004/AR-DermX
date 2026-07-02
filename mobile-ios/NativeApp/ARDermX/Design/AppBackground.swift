import SwiftUI

/// Static layered backdrop for auth and splash — no Metal or animation.
struct AppBackground<Content: View>: View {

    private let content: Content

    init(@ViewBuilder content: () -> Content) {
        self.content = content()
    }

    var body: some View {
        ZStack {
            BrandColors.layerWash.ignoresSafeArea()

            VStack(spacing: 0) {
                BrandColors.accent.opacity(0.14)
                    .frame(height: 140)
                BrandColors.accentHighlight.opacity(0.35)
                    .frame(height: 72)
                Spacer()
            }
            .ignoresSafeArea()

            VStack {
                Spacer()
                BrandColors.primary
                    .frame(height: 160)
            }
            .ignoresSafeArea()

            content
        }
    }
}

/// Subtle top accent wash for signed-in tab screens.
struct AppScreenBackground: ViewModifier {

    func body(content: Content) -> some View {
        ZStack {
            BrandColors.layerWash.ignoresSafeArea()
            LinearGradient(
                colors: [
                    BrandColors.accent.opacity(0.1),
                    BrandColors.accentHighlight.opacity(0.2),
                    Color.clear,
                ],
                startPoint: .top,
                endPoint: UnitPoint(x: 0.5, y: 0.35)
            )
            .ignoresSafeArea()
            content
        }
    }
}

extension View {
    func appScreenBackground() -> some View {
        modifier(AppScreenBackground())
    }
}
