import Foundation

/// Mirrors `backend/app/schemas/scan.py::HeatmapSummary`.
struct HeatmapSummary: Decodable {
    let shape: [Int]
    let minValue: Double
    let maxValue: Double
    let meanValue: Double
}

/// User-selectable anatomical zone, mirrors `backend` `BodyPart` enum values.
///
/// The backend applies a Bayesian prior to the raw softmax based on this zone
/// (e.g. favouring acne on the face, ringworm/cellulitis on the legs).
enum BodyPart: String, CaseIterable, Identifiable {
    case face
    case scalp
    case trunk
    case armsHands = "arms_hands"
    case legsFeet = "legs_feet"
    case groin
    case unspecified

    var id: String { rawValue }

    /// Human-readable label for the picker UI.
    var displayName: String {
        switch self {
        case .face: return "Face"
        case .scalp: return "Scalp"
        case .trunk: return "Trunk"
        case .armsHands: return "Arms / Hands"
        case .legsFeet: return "Legs / Feet"
        case .groin: return "Groin"
        case .unspecified: return "Not sure"
        }
    }

    var systemImage: String {
        switch self {
        case .face: return "face.smiling"
        case .scalp: return "person.crop.circle"
        case .trunk: return "figure.stand"
        case .armsHands: return "hand.raised"
        case .legsFeet: return "figure.walk"
        case .groin: return "figure.dress.line.vertical.figure"
        case .unspecified: return "questionmark.circle"
        }
    }

    /// Zones offered in the picker (excludes the implicit `unspecified`).
    static var selectable: [BodyPart] {
        allCases.filter { $0 != .unspecified }
    }
}

/// A single ranked class probability, mirrors `PredictionItem` in the backend.
struct PredictionItem: Decodable, Identifiable {
    let label: String
    let confidencePercent: Double

    var id: String { label }

    enum CodingKeys: String, CodingKey {
        case label
        case confidencePercent = "confidence (%)"
    }
}

/// Mirrors `backend/app/schemas/scan.py::ScanVerifyResponse`.
///
/// Note: the backend serializes confidence with the alias `confidence (%)`,
/// already on a 0–100 scale. The custom `CodingKeys` reflects that exactly.
struct ScanVerifyResponse: Decodable {
    let status: String
    let filename: String
    let predictedLabel: String
    /// Top-class probability after anatomical prior (0–100). Same as raw when no zone selected.
    let confidencePercent: Double
    /// Top-class raw softmax probability before anatomical prior (0–100).
    let rawConfidencePercent: Double
    let modelReady: Bool
    let preprocessing: String
    let bodyPart: String
    let anatomicalPriorApplied: Bool
    let rawPredictedLabel: String
    let lowConfidence: Bool
    /// Stable disease_info code when the predicted label maps to a seeded disease.
    let diseaseCode: String?
    /// Risk tier: red / orange / green (FR-06).
    let triageLevel: String?
    /// Actionable non-diagnostic advice for the predicted condition.
    let clinicalAdvice: String?
    let topPredictions: [PredictionItem]
    let heatmapSummary: HeatmapSummary
    /// JPEG overlay returned by the backend (`gradcam_image_base64`), if generated.
    let gradcamImageBase64: String?

    enum CodingKeys: String, CodingKey {
        case status
        case filename
        case predictedLabel
        case confidencePercent = "confidence (%)"
        case rawConfidencePercent = "raw confidence (%)"
        case modelReady
        case preprocessing
        case bodyPart
        case anatomicalPriorApplied
        case rawPredictedLabel
        case lowConfidence
        case diseaseCode
        case triageLevel
        case clinicalAdvice
        case topPredictions
        case heatmapSummary
        /// Must stay implicit: `APIClient` uses `convertFromSnakeCase`, which maps
        /// JSON `gradcam_image_base64` → `gradcamImageBase64` before key lookup.
        case gradcamImageBase64
    }
}
