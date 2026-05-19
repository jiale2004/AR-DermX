import SwiftUI

/// Lists `/me/scans` for the signed-in user.
struct ScanHistoryView: View {

    @EnvironmentObject private var environment: AppEnvironment
    @State private var scans: [UserScan] = []
    @State private var errorMessage: String?
    @State private var isLoading: Bool = false

    var body: some View {
        NavigationView {
            ZStack {
                BrandColors.primary.ignoresSafeArea()
                content
            }
            .navigationTitle("History")
            .task { await load() }
            .refreshable { await load() }
        }
        .navigationViewStyle(.stack)
    }

    @ViewBuilder
    private var content: some View {
        if isLoading && scans.isEmpty {
            ProgressView()
        } else if let error = errorMessage {
            VStack(alignment: .leading, spacing: 8) {
                Text("Couldn't load history.")
                    .font(.system(size: 17, weight: .bold))
                Text(error).font(.footnote).foregroundColor(.red)
            }
            .padding()
        } else if scans.isEmpty {
            Text("No scans yet. Use the Scan tab to capture your first one.")
                .padding()
                .foregroundColor(BrandColors.primaryInk.opacity(0.7))
        } else {
            List(scans) { scan in
                HStack {
                    VStack(alignment: .leading) {
                        Text(scan.diseaseName)
                            .font(.system(size: 17, weight: .bold))
                        Text(scan.diseaseCode)
                            .font(.footnote)
                            .foregroundColor(BrandColors.primaryInk.opacity(0.6))
                    }
                    Spacer()
                    Text(String(format: "%.1f%%", scan.confidenceScore * 100))
                        .foregroundColor(BrandColors.accent)
                }
            }
            .listStyle(.plain)
            .background(BrandColors.primary)
        }
    }

    private func load() async {
        isLoading = true
        errorMessage = nil
        defer { isLoading = false }
        do {
            let response: [UserScan] = try await environment.apiClient.send(
                .get,
                path: "me/scans",
                authenticated: true
            )
            scans = response
        } catch {
            errorMessage = error.localizedDescription
        }
    }
}
