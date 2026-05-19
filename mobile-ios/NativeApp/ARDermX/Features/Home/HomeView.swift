import SwiftUI

/// Post-login tab shell. Marketing-style "main page" of the app lives in the
/// Home tab; Scan triggers the Unity capture flow; History lists past scans;
/// Disease Info shows the encyclopedia; Settings includes sign-out.
struct HomeView: View {

    @EnvironmentObject private var session: AuthSession

    var body: some View {
        TabView {
            HomeDashboardView()
                .tabItem { Label("Home", systemImage: "house") }

            ScanLauncherView()
                .tabItem { Label("Scan", systemImage: "camera.viewfinder") }

            ScanHistoryView()
                .tabItem { Label("History", systemImage: "clock.arrow.circlepath") }

            DiseaseInfoView()
                .tabItem { Label("Info", systemImage: "book") }

            SettingsView()
                .tabItem { Label("Settings", systemImage: "gearshape") }
        }
        .tint(BrandColors.accent)
    }
}

/// Default tab landing — branding and CTA.
struct HomeDashboardView: View {

    @EnvironmentObject private var session: AuthSession

    var body: some View {
        NavigationView {
            ZStack {
                BrandColors.primary.ignoresSafeArea()
                ScrollView {
                    VStack(alignment: .leading, spacing: 20) {
                        if let user = session.currentUser {
                            Text("Welcome back, \(user.id).")
                                .font(.system(size: 14, weight: .semibold))
                                .foregroundColor(BrandColors.accent)
                        }
                        Text("AR-assisted skin screening")
                            .font(.system(size: 28, weight: .bold))
                            .foregroundColor(BrandColors.primaryInk)
                        Text("Use the Scan tab to capture a guided AR image of your skin. AR-DermX returns a model-assisted screening signal — it is not a diagnosis.")
                            .font(.body)
                            .foregroundColor(BrandColors.primaryInk.opacity(0.8))

                        infoCard(
                            title: "What AR-DermX is",
                            body: "An AR-assisted screening companion across the eight supported skin condition categories. Results help you decide whether to seek a clinician."
                        )
                        infoCard(
                            title: "Capture works best when",
                            body: "Lighting is even, your camera is 12–20 cm from the skin, and the area is centred. The Scan tab will guide you."
                        )
                    }
                    .padding(20)
                }
            }
            .navigationTitle("Home")
        }
        .navigationViewStyle(.stack)
    }

    private func infoCard(title: String, body: String) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(title)
                .font(.headline)
                .foregroundColor(BrandColors.primaryInk)
            Text(body)
                .font(.callout)
                .foregroundColor(BrandColors.primaryInk.opacity(0.75))
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(BrandColors.primarySurface)
        .clipShape(RoundedRectangle(cornerRadius: 12))
    }
}
