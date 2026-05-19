import SwiftUI
import UIKit

/// Displays the model output for a single completed scan.
struct ScanResultView: View {

    let response: ScanVerifyResponse
    let preview: UIImage?

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            if let preview = preview {
                Image(uiImage: preview)
                    .resizable()
                    .scaledToFit()
                    .clipShape(RoundedRectangle(cornerRadius: 12))
            }

            Text(response.predictedLabel)
                .font(.system(size: 22, weight: .bold))
                .foregroundColor(BrandColors.primaryInk)
            Text(String(format: "Confidence %.1f%%", response.confidencePercent))
                .font(.callout)
                .foregroundColor(BrandColors.accent)

            metadataRow(label: "Model ready", value: response.modelReady ? "Yes" : "No")
            metadataRow(label: "Preprocessing", value: response.preprocessing)
            metadataRow(
                label: "Heatmap shape",
                value: response.heatmapSummary.shape.map(String.init).joined(separator: " × ")
            )

            Text("AR-DermX is just a tool and can make mistakes. Use at your own risk.")
                .font(.footnote)
                .foregroundColor(BrandColors.primaryInk.opacity(0.7))
                .padding(.top, 8)
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(BrandColors.primarySurface)
        .clipShape(RoundedRectangle(cornerRadius: 12))
    }

    private func metadataRow(label: String, value: String) -> some View {
        HStack {
            Text(label).font(.footnote).foregroundColor(BrandColors.primaryInk.opacity(0.7))
            Spacer()
            Text(value).font(.footnote).foregroundColor(BrandColors.primaryInk)
        }
    }
}
