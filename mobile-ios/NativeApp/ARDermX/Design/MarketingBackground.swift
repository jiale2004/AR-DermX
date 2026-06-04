import SwiftUI

/// Auth / splash backdrop: Metal fluid field + film grain.
struct MarketingBackground<Content: View>: View {
    private let content: Content

    init(@ViewBuilder content: () -> Content) {
        self.content = content()
    }

    var body: some View {
        ZStack {
            FluidBackgroundView()
            FilmGrainOverlay()
            content
        }
    }
}
