import SwiftUI

/// Progress UI shown while one or more scan images are uploaded and verified.
struct BatchUploadProgressView: View {

    let current: Int
    let total: Int

    private var progress: Double {
        guard total > 0 else { return 0 }
        return Double(current) / Double(total)
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            ProgressView(value: progress) {
                Text(uploadTitle)
                    .font(.system(size: 17, weight: .semibold))
                    .foregroundColor(BrandColors.primaryInk)
            }
            .tint(BrandColors.accent)

            Text(uploadDetail)
                .font(.callout)
                .foregroundColor(BrandColors.primaryInk.opacity(0.85))

            if total > 1 {
                waitNotice
            }
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(BrandColors.primarySurface)
        .clipShape(RoundedRectangle(cornerRadius: 12))
    }

    private var uploadTitle: String {
        if total <= 1 {
            return "Uploading…"
        }
        return "Uploading \(current) of \(total)…"
    }

    private var uploadDetail: String {
        if total <= 1 {
            return "Running AI screening on your image."
        }
        return "Each image is screened separately. Larger batches take longer."
    }

    private var waitNotice: some View {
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
}
