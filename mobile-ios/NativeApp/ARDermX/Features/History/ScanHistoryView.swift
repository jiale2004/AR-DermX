import SwiftUI
import UIKit

/// Lists `/me/scans` for the signed-in user.
struct ScanHistoryView: View {

    @EnvironmentObject private var environment: AppEnvironment
    @State private var scans: [UserScan] = []
    @State private var errorMessage: String?
    @State private var isLoading: Bool = false

    var body: some View {
        NavigationView {
            content
                .appScreenBackground()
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
            ScrollView {
                LazyVStack(spacing: 12) {
                    ForEach(scans) { scan in
                        NavigationLink {
                            UserScanDetailView(scan: scan)
                        } label: {
                            UserScanRow(scan: scan)
                                .padding(.horizontal, 16)
                                .padding(.vertical, 12)
                                .frame(maxWidth: .infinity, alignment: .leading)
                                .background(BrandColors.primarySurface)
                                .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
                                .overlay(
                                    RoundedRectangle(cornerRadius: 12, style: .continuous)
                                        .stroke(BrandColors.secondaryNeutral, lineWidth: 1)
                                )
                        }
                        .buttonStyle(.plain)
                    }
                }
                .padding(20)
            }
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

private struct UserScanRow: View {

    let scan: UserScan

    var body: some View {
        HStack {
            VStack(alignment: .leading, spacing: 2) {
                Text(scan.diseaseName)
                    .font(.system(size: 17, weight: .bold))
                Text(scan.diseaseCode)
                    .font(.footnote)
                    .foregroundColor(BrandColors.primaryInk.opacity(0.6))
                Text(scan.scanModeDisplayName)
                    .font(.caption)
                    .foregroundColor(BrandColors.primaryInk.opacity(0.55))
            }
            Spacer()
            Text(String(format: "%.1f%%", scan.confidenceScore * 100))
                .foregroundColor(BrandColors.accent)
        }
        .padding(.vertical, 4)
    }
}

private struct UserScanDetailView: View {

    @EnvironmentObject private var environment: AppEnvironment

    let scan: UserScan

    @State private var originalImage: UIImage?
    @State private var gradcamImage: UIImage?
    @State private var isLoadingMedia = false
    @State private var mediaError: String?

    var body: some View {
        ZStack {
            BrandColors.primary.ignoresSafeArea()
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    headerCard
                    mediaCard
                    detailCard
                    ScanResultExportBar(
                        content: ScanReportContent.fromHistory(
                            scan: scan,
                            originalImage: originalImage,
                            gradcamImage: gradcamImage
                        )
                    )
                    disclaimerCard
                }
                .padding(16)
            }
        }
        .navigationTitle("Scan Result")
        .navigationBarTitleDisplayMode(.inline)
        .task { await loadMedia() }
    }

    private var headerCard: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text(scan.diseaseName)
                .font(.system(size: 24, weight: .bold))
                .foregroundColor(BrandColors.primaryInk)

            Text(String(format: "Confidence %.1f%%", scan.confidenceScore * 100))
                .font(.headline)
                .foregroundColor(BrandColors.accent)
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(BrandColors.primarySurface)
        .clipShape(RoundedRectangle(cornerRadius: 14))
    }

    @ViewBuilder
    private var mediaCard: some View {
        VStack(alignment: .leading, spacing: 12) {
            if isLoadingMedia {
                ProgressView("Loading saved media…")
            } else if let mediaError {
                Text(mediaError)
                    .font(.footnote)
                    .foregroundColor(.red)
            }

            if let originalImage {
                scanImageSection(title: "Original scan", image: originalImage)
            }

            if let gradcamImage {
                scanImageSection(title: "Grad-CAM explainability", image: gradcamImage)
            }

            if !isLoadingMedia,
               mediaError == nil,
               originalImage == nil,
               gradcamImage == nil {
                Text(mediaUnavailableMessage)
                    .font(.footnote)
                    .foregroundColor(BrandColors.primaryInk.opacity(0.7))
            }
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(BrandColors.primarySurface)
        .clipShape(RoundedRectangle(cornerRadius: 14))
    }

    private var detailCard: some View {
        VStack(alignment: .leading, spacing: 12) {
            metadataRow(label: "Scan ID", value: "\(scan.id)")
            metadataRow(label: "Scan mode", value: scan.scanModeDisplayName)
            metadataRow(label: "Disease code", value: scan.diseaseCode)
            metadataRow(
                label: "Confidence score",
                value: String(format: "%.4f", scan.confidenceScore)
            )
            metadataRow(
                label: "Original image",
                value: scan.canExportOriginalImage ? "Available" : "Not stored"
            )
            metadataRow(
                label: "Grad-CAM",
                value: scan.canExportGradcam ? "Available" : "Not stored"
            )
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(BrandColors.primarySurface)
        .clipShape(RoundedRectangle(cornerRadius: 14))
    }

    private var disclaimerCard: some View {
        HStack(alignment: .top, spacing: 10) {
            Image(systemName: "exclamationmark.triangle.fill")
                .foregroundColor(.orange)
            Text("AR-DermX is a screening tool and can make mistakes. Use at your own risk and consult a healthcare professional for diagnosis or treatment.")
                .font(.footnote)
                .foregroundColor(BrandColors.primaryInk)
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(Color.orange.opacity(0.15))
        .clipShape(RoundedRectangle(cornerRadius: 14))
    }

    private var mediaUnavailableMessage: String {
        if scan.scanMode == "live_ar" {
            return "Live AR sessions store the screening label only. No photo or Grad-CAM was saved for this result."
        }
        return "No saved media is available for this scan. New authenticated photo captures store the original image and Grad-CAM for history and export."
    }

    private func scanImageSection(title: String, image: UIImage) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(title)
                .font(.subheadline)
                .fontWeight(.semibold)
                .foregroundColor(BrandColors.primaryInk)
            Image(uiImage: image)
                .resizable()
                .scaledToFit()
                .clipShape(RoundedRectangle(cornerRadius: 12))
        }
    }

    private func metadataRow(label: String, value: String) -> some View {
        HStack(alignment: .top) {
            Text(label)
                .font(.footnote)
                .foregroundColor(BrandColors.primaryInk.opacity(0.7))
            Spacer(minLength: 16)
            Text(value)
                .font(.footnote)
                .multilineTextAlignment(.trailing)
                .foregroundColor(BrandColors.primaryInk)
        }
    }

    private func loadMedia() async {
        guard scan.canExportOriginalImage || scan.canExportGradcam else { return }

        isLoadingMedia = true
        mediaError = nil
        defer { isLoadingMedia = false }

        do {
            if scan.canExportOriginalImage {
                let data = try await environment.apiClient.downloadData(
                    path: "me/scans/\(scan.id)/original",
                    authenticated: true
                )
                originalImage = UIImage(data: data)
            }
            if scan.canExportGradcam {
                let data = try await environment.apiClient.downloadData(
                    path: "me/scans/\(scan.id)/gradcam",
                    authenticated: true
                )
                gradcamImage = UIImage(data: data)
            }
        } catch {
            mediaError = error.localizedDescription
        }
    }
}
