import SwiftUI

/// Film grain at ~8% opacity with overlay blend (matches web `FilmGrainOverlay`).
struct FilmGrainOverlay: View {
    var body: some View {
        Image(uiImage: FilmGrainTexture.shared)
            .resizable(resizingMode: .tile)
            .ignoresSafeArea()
            .blendMode(.overlay)
            .opacity(0.08)
            .allowsHitTesting(false)
            .accessibilityHidden(true)
    }
}
