import SwiftUI
import UIKit

/// Displays screening results for a multi-image gallery upload.
struct BatchScanResultsView: View {

    let items: [ScanCoordinator.BatchScanResultItem]

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            Text("\(items.count) scans completed")
                .font(.system(size: 20, weight: .bold))
                .foregroundColor(BrandColors.primaryInk)

            ForEach(Array(items.enumerated()), id: \.element.id) { index, item in
                VStack(alignment: .leading, spacing: 8) {
                    Text("Image \(index + 1)")
                        .font(.subheadline)
                        .fontWeight(.semibold)
                        .foregroundColor(BrandColors.primaryInk.opacity(0.8))

                    ScanResultView(response: item.response, preview: item.preview)
                }
            }
        }
    }
}
