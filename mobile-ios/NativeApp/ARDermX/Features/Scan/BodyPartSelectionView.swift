import SwiftUI
import UIKit

/// Shown after AR capture so the user can tag the anatomical zone of the scan.
///
/// Gated by `ScanFeatureFlags.isBodyPartSelectionEnabled` in `ScanCoordinator`.
/// When disabled, this view is not presented but remains available for re-enable.
///
/// The selected `BodyPart` is sent to the backend, which applies an anatomical
/// Bayesian prior to the raw model output (Approach 1 — anatomical prior
/// filtering). Tagging the body part reduces anatomically implausible
/// predictions (e.g. ringworm dominating a facial scan).
struct BodyPartSelectionView: View {

    let preview: UIImage?
    let imageCount: Int
    let onSelect: (BodyPart) -> Void

    init(
        preview: UIImage?,
        imageCount: Int = 1,
        onSelect: @escaping (BodyPart) -> Void
    ) {
        self.preview = preview
        self.imageCount = max(imageCount, 1)
        self.onSelect = onSelect
    }

    private let columns = [
        GridItem(.flexible(), spacing: 12),
        GridItem(.flexible(), spacing: 12),
    ]

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            Text("Where on the body is this?")
                .font(.system(size: 20, weight: .bold))
                .foregroundColor(BrandColors.primaryInk)

            if imageCount > 1 {
                VStack(alignment: .leading, spacing: 8) {
                    Text("\(imageCount) images selected. The same body area will apply to all uploads.")
                        .font(.footnote)
                        .foregroundColor(BrandColors.primaryInk.opacity(0.75))

                    HStack(alignment: .top, spacing: 8) {
                        Image(systemName: "clock")
                            .foregroundColor(BrandColors.accent)
                        Text("Uploading multiple images may take some time. Please keep the app open and wait.")
                            .font(.footnote)
                            .foregroundColor(BrandColors.primaryInk.opacity(0.8))
                    }
                    .padding(12)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(BrandColors.insetSurface)
                    .clipShape(RoundedRectangle(cornerRadius: 8))
                }
            } else {
                Text("This helps AR-DermX rule out conditions that are unlikely for that area. It does not change the photo.")
                    .font(.footnote)
                    .foregroundColor(BrandColors.primaryInk.opacity(0.75))
            }

            if let preview = preview {
                Image(uiImage: preview)
                    .resizable()
                    .scaledToFit()
                    .frame(maxHeight: 180)
                    .clipShape(RoundedRectangle(cornerRadius: 12))
            }

            LazyVGrid(columns: columns, spacing: 12) {
                ForEach(BodyPart.selectable) { bodyPart in
                    bodyPartButton(bodyPart)
                }
            }

            Button {
                onSelect(.unspecified)
            } label: {
                Text("Not sure — skip")
                    .font(.callout)
                    .foregroundColor(BrandColors.accent)
                    .frame(maxWidth: .infinity, alignment: .center)
                    .padding(.vertical, 10)
            }
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(BrandColors.primarySurface)
        .clipShape(RoundedRectangle(cornerRadius: 12))
    }

    private func bodyPartButton(_ bodyPart: BodyPart) -> some View {
        Button {
            onSelect(bodyPart)
        } label: {
            HStack(spacing: 8) {
                Image(systemName: bodyPart.systemImage)
                Text(bodyPart.displayName)
                    .font(.system(size: 15, weight: .semibold))
                Spacer()
            }
            .padding(.vertical, 14)
            .padding(.horizontal, 12)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(BrandColors.primary)
            .foregroundColor(BrandColors.primaryInk)
            .clipShape(RoundedRectangle(cornerRadius: 10))
        }
    }
}
