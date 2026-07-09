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
            ScrollView {
                VStack(alignment: .leading, spacing: 20) {
                    if let user = session.currentUser {
                        Text("Welcome back, \(user.greetingName).")
                            .font(.system(size: 14, weight: .semibold))
                            .foregroundColor(BrandColors.accent)
                    }
                    Text("AR-assisted skin screening")
                        .font(.system(size: 28, weight: .bold))
                        .foregroundColor(BrandColors.primaryInk)
                    Text("Use the Scan tab to capture a guided AR image of your skin. AR-DermX returns a model-assisted screening signal — it is not a diagnosis.")
                        .font(.body)
                        .foregroundColor(BrandColors.muted)

                    ClinicalLayerCard(title: "What AR-DermX is") {
                        Text("An AR-assisted screening companion across the eight supported skin condition categories. Results help you decide whether to seek a clinician.")
                            .font(.callout)
                            .foregroundColor(BrandColors.primaryInk.opacity(0.85))
                    }

                    ClinicalLayerCard(title: "Capture works best when", headerTint: BrandColors.insetSurface) {
                        VStack(alignment: .leading, spacing: 8) {
                            guidanceRow("Distance: 12–20 cm")
                            guidanceRow("Lighting: even, no harsh shadows")
                            guidanceRow("Hold still while the AR guide locks")
                        }
                    }
                }
                .padding(20)
            }
            .appScreenBackground()
            .navigationTitle("Home")
        }
        .navigationViewStyle(.stack)
    }

    private func guidanceRow(_ text: String) -> some View {
        HStack(spacing: 8) {
            Circle()
                .fill(BrandColors.accent)
                .frame(width: 6, height: 6)
            Text(text)
                .font(.callout)
                .foregroundColor(BrandColors.primaryInk.opacity(0.85))
        }
    }
}
