import Foundation

/// Runtime toggles for the static scan upload flow.
///
/// Anatomical prior selection UI (`BodyPartSelectionView`) and related upload
/// fields remain in the codebase; set `isBodyPartSelectionEnabled` to `true` to
/// restore the post-capture body-area picker and `body_part` multipart field.
enum ScanFeatureFlags {

    /// When `false`, uploads run with raw softmax only (no `body_part` field).
    static let isBodyPartSelectionEnabled = false
}
