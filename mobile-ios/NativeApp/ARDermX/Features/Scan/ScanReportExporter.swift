import Foundation
import UIKit

/// Builds shareable PDF and PNG reports from screening results.
final class ScanReportExporter {

    private let pageSize = CGSize(width: 612, height: 792)
    private let margin: CGFloat = 40
    private let contentWidth: CGFloat = 532
    private let lineSpacing: CGFloat = 6
    private let sectionSpacing: CGFloat = 18

    func makePdfData(from content: ScanReportContent) -> Data {
        let renderer = UIGraphicsPDFRenderer(bounds: CGRect(origin: .zero, size: pageSize))
        return renderer.pdfData { context in
            var cursorY = self.margin
            context.beginPage()
            cursorY = self.drawReport(
                in: context.cgContext,
                content: content,
                startY: cursorY,
                pageHeight: self.pageSize.height,
                onNewPage: {
                    context.beginPage()
                    return self.margin
                }
            )
            _ = cursorY
        }
    }

    func makePngData(from content: ScanReportContent) -> Data? {
        let canvasWidth: CGFloat = 800
        let estimatedHeight = estimateReportHeight(content: content, width: canvasWidth - (margin * 2))
        let canvasSize = CGSize(width: canvasWidth, height: max(estimatedHeight, 600))

        let renderer = UIGraphicsImageRenderer(size: canvasSize)
        let image = renderer.image { context in
            UIColor.white.setFill()
            context.fill(CGRect(origin: .zero, size: canvasSize))

            _ = self.drawReport(
                in: context.cgContext,
                content: content,
                startY: self.margin,
                pageHeight: canvasSize.height,
                onNewPage: nil
            )
        }
        return image.jpegData(compressionQuality: 0.92)
    }

    // MARK: - Drawing

    @discardableResult
    private func drawReport(
        in context: CGContext,
        content: ScanReportContent,
        startY: CGFloat,
        pageHeight: CGFloat,
        onNewPage: (() -> CGFloat)?
    ) -> CGFloat {
        var y = startY

        y = drawText(
            "AR-DermX Screening Report",
            at: y,
            in: context,
            font: .boldSystemFont(ofSize: 22),
            color: UIColor(red: 0.12, green: 0.16, blue: 0.28, alpha: 1)
        )

        y = drawText(
            formattedExportDate(content.exportedAt),
            at: y,
            in: context,
            font: .systemFont(ofSize: 11),
            color: .darkGray
        )
        y += sectionSpacing

        y = drawText(
            "Screening result (not a diagnosis)",
            at: y,
            in: context,
            font: .boldSystemFont(ofSize: 14),
            color: .darkGray
        )

        y = drawText(
            content.predictedLabel,
            at: y,
            in: context,
            font: .boldSystemFont(ofSize: 20),
            color: UIColor(red: 0.12, green: 0.16, blue: 0.28, alpha: 1)
        )

        y = drawText(
            String(format: "Confidence: %.1f%%", content.confidencePercent),
            at: y,
            in: context,
            font: .systemFont(ofSize: 14),
            color: UIColor(red: 0.18, green: 0.55, blue: 0.62, alpha: 1)
        )

        if content.lowConfidence {
            y += lineSpacing
            y = drawText(
                "Low confidence — arrange professional review.",
                at: y,
                in: context,
                font: .boldSystemFont(ofSize: 12),
                color: .systemOrange
            )
        }

        if let rawLabel = content.rawPredictedLabel,
           let rawConfidence = content.rawConfidencePercent {
            y += sectionSpacing
            y = drawText(
                "Raw model (no body area)",
                at: y,
                in: context,
                font: .boldSystemFont(ofSize: 12),
                color: .darkGray
            )
            y = drawText(
                "\(rawLabel) — \(String(format: "%.1f%%", rawConfidence))",
                at: y,
                in: context,
                font: .systemFont(ofSize: 12),
                color: .darkGray
            )
        }

        if let bodyPart = content.bodyPartDisplayName {
            y += lineSpacing
            y = drawMetadataRow(label: "Body area", value: bodyPart, at: y, in: context)
        }

        if let scanMode = content.scanMode {
            y = drawMetadataRow(label: "Scan mode", value: scanMode, at: y, in: context)
        }

        if let scanId = content.scanId {
            y = drawMetadataRow(label: "Scan ID", value: "\(scanId)", at: y, in: context)
        }

        if let filename = content.filename, !filename.isEmpty {
            y = drawMetadataRow(label: "Filename", value: filename, at: y, in: context)
        }

        if content.topPredictions.count > 1 {
            y += sectionSpacing
            y = drawText(
                "Other possibilities",
                at: y,
                in: context,
                font: .boldSystemFont(ofSize: 13),
                color: UIColor(red: 0.12, green: 0.16, blue: 0.28, alpha: 1)
            )
            for item in content.topPredictions.dropFirst() {
                let line = "\(item.label) — \(String(format: "%.1f%%", item.confidencePercent))"
                y = drawText(line, at: y, in: context, font: .systemFont(ofSize: 11), color: .darkGray)
            }
        }

        if let original = content.originalImage {
            y += sectionSpacing
            (y, _) = drawImageSection(
                title: "Original scan",
                image: original,
                at: y,
                in: context,
                pageHeight: pageHeight,
                onNewPage: onNewPage
            )
        }

        if let gradcam = content.gradcamImage {
            y += sectionSpacing
            (y, _) = drawImageSection(
                title: "Grad-CAM explainability",
                image: gradcam,
                at: y,
                in: context,
                pageHeight: pageHeight,
                onNewPage: onNewPage
            )
        }

        y += sectionSpacing
        y = drawText(
            "AR-DermX is a screening tool and can make mistakes. Use at your own risk and consult a healthcare professional for diagnosis or treatment.",
            at: y,
            in: context,
            font: .italicSystemFont(ofSize: 10),
            color: .darkGray
        )

        return y
    }

    private func drawImageSection(
        title: String,
        image: UIImage,
        at startY: CGFloat,
        in context: CGContext,
        pageHeight: CGFloat,
        onNewPage: (() -> CGFloat)?
    ) -> (CGFloat, Bool) {
        var y = startY
        let titleHeight = measureText(title, font: .boldSystemFont(ofSize: 13), width: contentWidth)
        let imageHeight = scaledImageHeight(for: image, maxWidth: contentWidth, maxHeight: 240)
        let blockHeight = titleHeight + lineSpacing + imageHeight + sectionSpacing

        if y + blockHeight > pageHeight - margin, let onNewPage {
            y = onNewPage()
        }

        y = drawText(
            title,
            at: y,
            in: context,
            font: .boldSystemFont(ofSize: 13),
            color: UIColor(red: 0.12, green: 0.16, blue: 0.28, alpha: 1)
        )

        let drawRect = CGRect(x: margin, y: y, width: contentWidth, height: imageHeight)
        drawAspectFit(image: image, in: drawRect, context: context)
        y += imageHeight

        return (y, true)
    }

    private func drawMetadataRow(
        label: String,
        value: String,
        at startY: CGFloat,
        in context: CGContext
    ) -> CGFloat {
        drawText(
            "\(label): \(value)",
            at: startY,
            in: context,
            font: .systemFont(ofSize: 11),
            color: .darkGray
        )
    }

    @discardableResult
    private func drawText(
        _ text: String,
        at startY: CGFloat,
        in context: CGContext,
        font: UIFont,
        color: UIColor
    ) -> CGFloat {
        let paragraph = NSMutableParagraphStyle()
        paragraph.lineBreakMode = .byWordWrapping

        let attributes: [NSAttributedString.Key: Any] = [
            .font: font,
            .foregroundColor: color,
            .paragraphStyle: paragraph
        ]

        let bounding = (text as NSString).boundingRect(
            with: CGSize(width: contentWidth, height: .greatestFiniteMagnitude),
            options: [.usesLineFragmentOrigin, .usesFontLeading],
            attributes: attributes,
            context: nil
        )

        let drawRect = CGRect(x: margin, y: startY, width: contentWidth, height: ceil(bounding.height))
        (text as NSString).draw(in: drawRect, withAttributes: attributes)
        return drawRect.maxY + lineSpacing
    }

    private func measureText(_ text: String, font: UIFont, width: CGFloat) -> CGFloat {
        let paragraph = NSMutableParagraphStyle()
        paragraph.lineBreakMode = .byWordWrapping
        let attributes: [NSAttributedString.Key: Any] = [
            .font: font,
            .paragraphStyle: paragraph
        ]
        let bounding = (text as NSString).boundingRect(
            with: CGSize(width: width, height: .greatestFiniteMagnitude),
            options: [.usesLineFragmentOrigin, .usesFontLeading],
            attributes: attributes,
            context: nil
        )
        return ceil(bounding.height)
    }

    private func scaledImageHeight(for image: UIImage, maxWidth: CGFloat, maxHeight: CGFloat) -> CGFloat {
        guard image.size.width > 0, image.size.height > 0 else { return maxHeight }
        let widthScale = maxWidth / image.size.width
        let heightScale = maxHeight / image.size.height
        return image.size.height * min(widthScale, heightScale, 1)
    }

    private func drawAspectFit(image: UIImage, in rect: CGRect, context: CGContext) {
        guard image.size.width > 0, image.size.height > 0 else { return }

        let widthScale = rect.width / image.size.width
        let heightScale = rect.height / image.size.height
        let scale = min(widthScale, heightScale)
        let drawSize = CGSize(width: image.size.width * scale, height: image.size.height * scale)
        let drawOrigin = CGPoint(
            x: rect.minX + (rect.width - drawSize.width) / 2,
            y: rect.minY
        )
        image.draw(in: CGRect(origin: drawOrigin, size: drawSize))
    }

    private func estimateReportHeight(content: ScanReportContent, width: CGFloat) -> CGFloat {
        var height = margin * 2
        height += 120
        if content.lowConfidence { height += 24 }
        if content.rawPredictedLabel != nil { height += 40 }
        height += CGFloat(max(0, content.topPredictions.count - 1)) * 18
        if content.originalImage != nil { height += 280 }
        if content.gradcamImage != nil { height += 280 }
        height += 60
        return height
    }

    private func formattedExportDate(_ date: Date) -> String {
        let formatter = DateFormatter()
        formatter.dateStyle = .medium
        formatter.timeStyle = .short
        return "Exported \(formatter.string(from: date))"
    }
}
