import Foundation
import UIKit

/// Normalized scan report payload for PDF and image export.
struct ScanReportContent {

    let predictedLabel: String
    let confidencePercent: Double
    let rawPredictedLabel: String?
    let rawConfidencePercent: Double?
    let lowConfidence: Bool
    let topPredictions: [(label: String, confidencePercent: Double)]
    let filename: String?
    let scanMode: String?
    let scanId: Int?
    let exportedAt: Date
    let originalImage: UIImage?
    let gradcamImage: UIImage?
    let anatomicalPriorApplied: Bool
    let bodyPartDisplayName: String?

    static func from(
        response: ScanVerifyResponse,
        preview: UIImage?
    ) -> ScanReportContent {
        let gradcamImage: UIImage?
        if let encoded = response.gradcamImageBase64,
           let data = Data(base64Encoded: encoded) {
            gradcamImage = UIImage(data: data)
        } else {
            gradcamImage = nil
        }

        let bodyPartName = BodyPart(rawValue: response.bodyPart)?.displayName
            ?? response.bodyPart.capitalized

        return ScanReportContent(
            predictedLabel: response.predictedLabel,
            confidencePercent: response.confidencePercent,
            rawPredictedLabel: response.anatomicalPriorApplied ? response.rawPredictedLabel : nil,
            rawConfidencePercent: response.anatomicalPriorApplied ? response.rawConfidencePercent : nil,
            lowConfidence: response.lowConfidence,
            topPredictions: response.topPredictions.map { ($0.label, $0.confidencePercent) },
            filename: response.filename,
            scanMode: nil,
            scanId: nil,
            exportedAt: Date(),
            originalImage: preview,
            gradcamImage: gradcamImage,
            anatomicalPriorApplied: response.anatomicalPriorApplied,
            bodyPartDisplayName: response.anatomicalPriorApplied ? bodyPartName : nil
        )
    }

    static func fromHistory(
        scan: UserScan,
        originalImage: UIImage? = nil,
        gradcamImage: UIImage? = nil
    ) -> ScanReportContent {
        ScanReportContent(
            predictedLabel: scan.diseaseName,
            confidencePercent: scan.confidenceScore * 100,
            rawPredictedLabel: nil,
            rawConfidencePercent: nil,
            lowConfidence: false,
            topPredictions: [],
            filename: nil,
            scanMode: scan.scanModeDisplayName,
            scanId: scan.id,
            exportedAt: Date(),
            originalImage: originalImage,
            gradcamImage: gradcamImage,
            anatomicalPriorApplied: false,
            bodyPartDisplayName: nil
        )
    }

    var exportFilenameStem: String {
        if let scanId {
            return "ardermx-scan-\(scanId)"
        }
        let sanitized = (filename ?? "report")
            .replacingOccurrences(of: ".", with: "-")
            .replacingOccurrences(of: " ", with: "-")
        return "ardermx-\(sanitized)"
    }
}
