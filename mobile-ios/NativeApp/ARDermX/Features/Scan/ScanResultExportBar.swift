import SwiftUI

/// Export actions for a completed screening result.
struct ScanResultExportBar: View {

    let content: ScanReportContent

    @State private var shareItems: [Any] = []
    @State private var isSharePresented = false
    @State private var errorMessage: String?

    private let exporter = ScanReportExporter()

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("Export report")
                .font(.subheadline)
                .fontWeight(.semibold)
                .foregroundColor(BrandColors.primaryInk)

            HStack(spacing: 12) {
                Button(action: exportPdf) {
                    Label("PDF", systemImage: "doc.richtext")
                        .font(.footnote.weight(.semibold))
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 10)
                }
                .buttonStyle(.borderedProminent)
                .tint(BrandColors.accent)

                Button(action: exportImage) {
                    Label("Image", systemImage: "photo")
                        .font(.footnote.weight(.semibold))
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 10)
                }
                .buttonStyle(.bordered)
                .tint(BrandColors.primaryInk)
            }

            if let errorMessage {
                Text(errorMessage)
                    .font(.caption)
                    .foregroundColor(.red)
            }
        }
        .sheet(isPresented: $isSharePresented) {
            ShareSheet(items: shareItems)
        }
    }

    private func exportPdf() {
        errorMessage = nil
        let data = exporter.makePdfData(from: content)
        guard let url = writeTemporaryFile(data: data, fileExtension: "pdf") else {
            errorMessage = "Could not create the PDF report."
            return
        }
        shareItems = [url]
        isSharePresented = true
    }

    private func exportImage() {
        errorMessage = nil
        guard let data = exporter.makePngData(from: content) else {
            errorMessage = "Could not create the image report."
            return
        }
        guard let url = writeTemporaryFile(data: data, fileExtension: "jpg") else {
            errorMessage = "Could not save the image report."
            return
        }
        shareItems = [url]
        isSharePresented = true
    }

    private func writeTemporaryFile(data: Data, fileExtension: String) -> URL? {
        let filename = "\(content.exportFilenameStem).\(fileExtension)"
        let url = FileManager.default.temporaryDirectory.appendingPathComponent(filename)
        do {
            try data.write(to: url, options: .atomic)
            return url
        } catch {
            return nil
        }
    }
}
