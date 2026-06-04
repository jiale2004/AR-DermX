import SwiftUI

/// Shown briefly while `AuthSession.state == .unknown`.
struct SplashView: View {
    var body: some View {
        MarketingBackground {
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
