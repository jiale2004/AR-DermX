import SwiftUI

/// Shown briefly while `AuthSession.state == .unknown`.
struct SplashView: View {
    var body: some View {
        ZStack {
            BrandColors.primary.ignoresSafeArea()
            VStack(spacing: 16) {
                Text("AR-DermX")
                    .font(.system(size: 32, weight: .bold))
                    .foregroundColor(BrandColors.primaryInk)
                ProgressView()
                    .progressViewStyle(.circular)
            }
        }
    }
}
