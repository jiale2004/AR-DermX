import Foundation

/// Mirrors `backend/app/schemas/scan.py::HeatmapSummary`.
struct HeatmapSummary: Decodable {
    let shape: [Int]
    let minValue: Double
    let maxValue: Double
    let meanValue: Double
}

/// Mirrors `backend/app/schemas/scan.py::ScanVerifyResponse`.
///
/// Note: the backend serializes confidence with the alias `confidence (%)`,
/// already on a 0–100 scale. The custom `CodingKeys` reflects that exactly.
struct ScanVerifyResponse: Decodable {
    let status: String
    let filename: String
    let predictedLabel: String
    let confidencePercent: Double
    let modelReady: Bool
    let preprocessing: String
    let heatmapSummary: HeatmapSummary

    enum CodingKeys: String, CodingKey {
        case status
        case filename
        case predictedLabel = "predicted_label"
        case confidencePercent = "confidence (%)"
        case modelReady = "model_ready"
        case preprocessing
        case heatmapSummary = "heatmap_summary"
    }
}
