function formatPercent(value) {
  if (typeof value !== "number" || Number.isNaN(value)) return "—";
  return `${value.toFixed(1)}%`;
}

function readPredictionConfidence(item) {
  if (!item || typeof item !== "object") return 0;
  return Number(item["confidence (%)"] ?? item.confidence_percent ?? item.confidence ?? 0);
}

function loadImage(src) {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.onload = () => resolve(image);
    image.onerror = () => reject(new Error("Could not load image for export."));
    image.src = src;
  });
}

function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.rel = "noopener";
  anchor.click();
  URL.revokeObjectURL(url);
}

function buildExportStem(result) {
  const base = result.filename?.replace(/\.[^.]+$/, "") || "scan-report";
  const sanitized = base.replace(/[^a-zA-Z0-9-_]+/g, "-").replace(/-+/g, "-");
  return `ardermx-${sanitized}`;
}

function buildReportLines(result, subtitle) {
  const displayLabel = result.rawPredictedLabel || result.predictedLabel || "—";
  const displayConfidence = result.rawConfidencePercent ?? result.confidencePercent ?? 0;
  const exportedAt = new Date().toLocaleString();

  const lines = [
    "AR-DermX Screening Report",
    `Exported ${exportedAt}`,
    "",
    "Screening result (not a diagnosis)",
    displayLabel,
    `Confidence: ${formatPercent(displayConfidence)}`,
  ];

  if (subtitle) {
    lines.push(`Context: ${subtitle}`);
  }

  if (result.lowConfidence) {
    lines.push("", "Low confidence — arrange professional review.");
  }

  if (result.anatomicalPriorApplied && result.predictedLabel) {
    lines.push(
      "",
      "With body area:",
      `${result.predictedLabel} — ${formatPercent(result.confidencePercent)}`,
    );
  }

  if (Array.isArray(result.topPredictions) && result.topPredictions.length > 1) {
    lines.push("", "Other possibilities:");
    result.topPredictions.slice(1).forEach((item) => {
      lines.push(`${item.label} — ${formatPercent(readPredictionConfidence(item))}`);
    });
  }

  lines.push(
    "",
    "AR-DermX is a screening tool and can make mistakes. Use at your own risk and consult a healthcare professional for diagnosis or treatment.",
  );

  return lines;
}

function wrapText(ctx, text, x, y, maxWidth, lineHeight) {
  const words = text.split(/\s+/);
  let line = "";
  let cursorY = y;

  for (const word of words) {
    const candidate = line ? `${line} ${word}` : word;
    if (ctx.measureText(candidate).width > maxWidth && line) {
      ctx.fillText(line, x, cursorY);
      line = word;
      cursorY += lineHeight;
    } else {
      line = candidate;
    }
  }

  if (line) {
    ctx.fillText(line, x, cursorY);
    cursorY += lineHeight;
  }

  return cursorY;
}

function drawImageSection(ctx, title, image, x, y, maxWidth, maxHeight, lineHeight) {
  ctx.font = "600 16px system-ui, sans-serif";
  ctx.fillStyle = "#1e293b";
  let cursorY = y;
  cursorY = wrapText(ctx, title, x, cursorY, maxWidth, lineHeight) + 8;

  const scale = Math.min(maxWidth / image.width, maxHeight / image.height, 1);
  const drawWidth = image.width * scale;
  const drawHeight = image.height * scale;
  ctx.drawImage(image, x, cursorY, drawWidth, drawHeight);

  return cursorY + drawHeight;
}

function estimateCanvasHeight(lines, hasPreview, hasGradcam) {
  let height = 120 + lines.length * 22;
  if (hasPreview) height += 280;
  if (hasGradcam) height += 280;
  return Math.max(height, 640);
}

/**
 * Builds downloadable PDF and PNG reports from parsed scan results.
 */
export class ScanReportExporter {
  constructor(result, options = {}) {
    this.result = result;
    this.previewUrl = options.previewUrl ?? null;
    this.gradcamUrl = options.gradcamUrl ?? null;
    this.subtitle = options.subtitle ?? null;
  }

  resolveGradcamSource() {
    if (this.gradcamUrl) return this.gradcamUrl;
    if (this.result.gradcamBase64) {
      return `data:image/jpeg;base64,${this.result.gradcamBase64}`;
    }
    return null;
  }

  buildFilename(extensionName) {
    return `${buildExportStem(this.result)}.${extensionName}`;
  }

  async exportPng() {
    const canvas = await this.buildCanvas();
    const blob = await new Promise((resolve) => {
      canvas.toBlob((value) => resolve(value), "image/jpeg", 0.92);
    });
    if (!blob) {
      throw new Error("Could not create the image report.");
    }
    downloadBlob(blob, this.buildFilename("jpg"));
  }

  async exportPdf() {
    const { jsPDF } = await import("jspdf");
    const lines = buildReportLines(this.result, this.subtitle);
    const doc = new jsPDF({ unit: "pt", format: "letter" });

    const margin = 40;
    const maxWidth = 532;
    let y = margin;

    doc.setFont("helvetica", "bold");
    doc.setFontSize(18);
    doc.text("AR-DermX Screening Report", margin, y);
    y += 24;

    doc.setFont("helvetica", "normal");
    doc.setFontSize(10);
    const wrappedIntro = doc.splitTextToSize(lines.slice(1, 5).join("\n"), maxWidth);
    doc.text(wrappedIntro, margin, y);
    y += wrappedIntro.length * 14 + 8;

    doc.setFont("helvetica", "bold");
    doc.setFontSize(14);
    const label = this.result.rawPredictedLabel || this.result.predictedLabel || "—";
    doc.text(label, margin, y);
    y += 18;

    doc.setFont("helvetica", "normal");
    doc.setFontSize(12);
    const confidence = formatPercent(
      this.result.rawConfidencePercent ?? this.result.confidencePercent ?? 0,
    );
    doc.text(`Confidence: ${confidence}`, margin, y);
    y += 20;

    if (this.result.lowConfidence) {
      doc.setTextColor(180, 83, 9);
      doc.text("Low confidence — arrange professional review.", margin, y);
      doc.setTextColor(0, 0, 0);
      y += 18;
    }

    const detailLines = lines.slice(5);
    doc.setFontSize(10);
    const wrappedDetails = doc.splitTextToSize(detailLines.join("\n"), maxWidth);
    doc.text(wrappedDetails, margin, y);
    y += wrappedDetails.length * 12 + 16;

    if (this.previewUrl) {
      try {
        const preview = await loadImage(this.previewUrl);
        y = await this.drawPdfImage(doc, preview, "Original scan", margin, y, maxWidth);
      } catch {
        // Skip missing preview images during export.
      }
    }

    const gradcamSource = this.resolveGradcamSource();
    if (gradcamSource) {
      try {
        const gradcam = await loadImage(gradcamSource);
        y = await this.drawPdfImage(doc, gradcam, "Grad-CAM explainability", margin, y, maxWidth);
      } catch {
        // Skip missing Grad-CAM during export.
      }
    }

    doc.save(this.buildFilename("pdf"));
  }

  async drawPdfImage(doc, image, title, margin, startY, maxWidth) {
    const pageHeight = doc.internal.pageSize.getHeight();
    let y = startY;

    if (y > pageHeight - 220) {
      doc.addPage();
      y = margin;
    }

    doc.setFont("helvetica", "bold");
    doc.setFontSize(11);
    doc.text(title, margin, y);
    y += 14;

    const maxHeight = 180;
    const scale = Math.min(maxWidth / image.width, maxHeight / image.height, 1);
    const drawWidth = image.width * scale;
    const drawHeight = image.height * scale;

    doc.addImage(image, "JPEG", margin, y, drawWidth, drawHeight);
    return y + drawHeight + 16;
  }

  async buildCanvas() {
    const lines = buildReportLines(this.result, this.subtitle);
    const hasPreview = Boolean(this.previewUrl);
    const gradcamSource = this.resolveGradcamSource();
    const hasGradcam = Boolean(gradcamSource);
    const width = 800;
    const height = estimateCanvasHeight(lines, hasPreview, hasGradcam);
    const canvas = document.createElement("canvas");
    canvas.width = width;
    canvas.height = height;

    const ctx = canvas.getContext("2d");
    if (!ctx) {
      throw new Error("Canvas is not available in this browser.");
    }

    const margin = 40;
    const maxWidth = width - margin * 2;
    const lineHeight = 22;

    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, width, height);

    ctx.fillStyle = "#1e293b";
    ctx.font = "700 24px system-ui, sans-serif";
    ctx.fillText("AR-DermX Screening Report", margin, 48);

    ctx.font = "400 14px system-ui, sans-serif";
    ctx.fillStyle = "#475569";
    let cursorY = 78;

    for (const line of lines.slice(1)) {
      if (!line) {
        cursorY += 8;
        continue;
      }

      if (line.startsWith("Screening result")) {
        ctx.font = "600 14px system-ui, sans-serif";
        ctx.fillStyle = "#64748b";
      } else if (line === this.result.rawPredictedLabel || line === this.result.predictedLabel) {
        ctx.font = "700 22px system-ui, sans-serif";
        ctx.fillStyle = "#1e293b";
      } else if (line.startsWith("Confidence:")) {
        ctx.font = "500 16px system-ui, sans-serif";
        ctx.fillStyle = "#0e7490";
      } else if (line.startsWith("Low confidence")) {
        ctx.font = "600 14px system-ui, sans-serif";
        ctx.fillStyle = "#b45309";
      } else if (line.startsWith("AR-DermX is a screening tool")) {
        ctx.font = "italic 12px system-ui, sans-serif";
        ctx.fillStyle = "#64748b";
        cursorY = wrapText(ctx, line, margin, cursorY, maxWidth, 18);
        continue;
      } else {
        ctx.font = "400 14px system-ui, sans-serif";
        ctx.fillStyle = "#334155";
      }

      if (line.length > 64) {
        cursorY = wrapText(ctx, line, margin, cursorY, maxWidth, lineHeight);
      } else {
        ctx.fillText(line, margin, cursorY);
        cursorY += lineHeight;
      }
    }

    if (hasPreview) {
      try {
        const preview = await loadImage(this.previewUrl);
        cursorY += 12;
        cursorY = drawImageSection(
          ctx,
          "Original scan",
          preview,
          margin,
          cursorY,
          maxWidth,
          220,
          lineHeight,
        );
      } catch {
        // Skip missing preview images during export.
      }
    }

    if (hasGradcam) {
      try {
        const gradcam = await loadImage(gradcamSource);
        cursorY += 12;
        drawImageSection(
          ctx,
          "Grad-CAM explainability",
          gradcam,
          margin,
          cursorY,
          maxWidth,
          220,
          lineHeight,
        );
      } catch {
        // Skip missing Grad-CAM during export.
      }
    }

    return canvas;
  }
}
