import SwiftUI
import UIKit

/// Displays the model output for a single completed scan.
struct ScanResultView: View {

    let response: ScanVerifyResponse
    let preview: UIImage?

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            if let preview = preview {
                scanImageSection(
                    title: "Original scan",
                    image: preview
                )
            }

            if let gradcam = gradcamImage {
                scanImageSection(
                    title: "Grad-CAM explainability",
                    image: gradcam
                )
            }

            screeningDisclaimerBanner

            diagnosisSection

            triageSection

            if response.lowConfidence {
                lowConfidenceBanner
            }

            if response.topPredictions.count > 1 {
                otherPossibilitiesSection
            }

            metadataRow(label: "Model ready", value: response.modelReady ? "Yes" : "No")
            if response.anatomicalPriorApplied {
                metadataRow(label: "Body area", value: bodyAreaDisplayName)
            }
            metadataRow(label: "Preprocessing", value: response.preprocessing)

            ScanResultExportBar(
                content: ScanReportContent.from(response: response, preview: preview)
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

    private var bodyAreaDisplayName: String {
        BodyPart(rawValue: response.bodyPart)?.displayName ?? response.bodyPart.capitalized
    }

    private var triageSection: some View {
        let level = TriageLevel.from(response.triageLevel)
        return VStack(alignment: .leading, spacing: 10) {
            HStack {
                Text("Triage risk")
                    .font(.footnote)
                    .fontWeight(.semibold)
                    .foregroundColor(BrandColors.primaryInk.opacity(0.7))
                Spacer()
                TriageStatusBadge(level: level)
            }

            if let advice = response.clinicalAdvice, !advice.isEmpty {
                Text(advice)
                    .font(.footnote)
                    .foregroundColor(BrandColors.primaryInk)
            }
        }
        .padding(12)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(level.tint.opacity(0.08))
        .clipShape(RoundedRectangle(cornerRadius: 10))
    }

    @ViewBuilder
    private var diagnosisSection: some View {
        if response.anatomicalPriorApplied {
            VStack(alignment: .leading, spacing: 10) {
                diagnosisCard(
                    title: "Screening result (with body area)",
                    disease: response.predictedLabel,
                    confidencePercent: response.confidencePercent,
                    emphasized: true
                )
                diagnosisCard(
                    title: "Raw model (no body area)",
                    disease: response.rawPredictedLabel,
                    confidencePercent: response.rawConfidencePercent,
                    emphasized: false
                )
            }
        } else {
            diagnosisCard(
                title: "Screening result",
                disease: response.predictedLabel,
                confidencePercent: response.confidencePercent,
                emphasized: true
            )
        }
    }

    private func diagnosisCard(
        title: String,
        disease: String,
        confidencePercent: Double,
        emphasized: Bool
    ) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(title)
                .font(.footnote)
                .fontWeight(.semibold)
                .foregroundColor(BrandColors.primaryInk.opacity(0.7))
            Text(disease)
                .font(.system(size: emphasized ? 22 : 17, weight: .bold))
                .foregroundColor(BrandColors.primaryInk)
            Text(String(format: "Confidence %.1f%%", confidencePercent))
                .font(emphasized ? .callout : .footnote)
                .foregroundColor(emphasized ? BrandColors.accent : BrandColors.primaryInk.opacity(0.75))
        }
        .padding(12)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(BrandColors.primary.opacity(0.35))
        .clipShape(RoundedRectangle(cornerRadius: 10))
    }

    private var screeningDisclaimerBanner: some View {
        Text("Screening aid only — not a diagnosis. Consult a clinician for medical decisions.")
            .font(.footnote)
            .foregroundColor(BrandColors.primaryInk)
            .padding(12)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(BrandColors.primary.opacity(0.45))
            .clipShape(RoundedRectangle(cornerRadius: 10))
    }

    private var lowConfidenceBanner: some View {
        HStack(alignment: .top, spacing: 8) {
            Image(systemName: "exclamationmark.triangle.fill")
                .foregroundColor(.orange)
            Text("Low confidence. This is not a diagnosis — please consult a healthcare professional.")
                .font(.footnote)
                .foregroundColor(BrandColors.primaryInk)
        }
        .padding(12)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(Color.orange.opacity(0.15))
        .clipShape(RoundedRectangle(cornerRadius: 10))
    }

    private var otherPossibilitiesSection: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text("Other possibilities")
                .font(.subheadline)
                .fontWeight(.semibold)
                .foregroundColor(BrandColors.primaryInk)
            ForEach(Array(response.topPredictions.dropFirst())) { item in
                HStack {
                    Text(item.label)
                        .font(.footnote)
                        .foregroundColor(BrandColors.primaryInk.opacity(0.85))
                    Spacer()
                    Text(String(format: "%.1f%%", item.confidencePercent))
                        .font(.footnote)
                        .foregroundColor(BrandColors.primaryInk.opacity(0.6))
                }
            }
        }
        .padding(.vertical, 4)
    }

    private var gradcamImage: UIImage? {
        guard let encoded = response.gradcamImageBase64,
              let data = Data(base64Encoded: encoded)
        else {
            return nil
        }
        return UIImage(data: data)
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
        HStack {
            Text(label).font(.footnote).foregroundColor(BrandColors.primaryInk.opacity(0.7))
            Spacer()
            Text(value).font(.footnote).foregroundColor(BrandColors.primaryInk)
        }
    }
}
