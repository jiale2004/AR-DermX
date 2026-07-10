import { useState } from "react";

import { ScanReportExporter } from "../lib/scanReportExport.js";

export default function ScanResultExportActions({
  result,
  previewUrl,
  gradcamUrl,
  subtitle,
}) {
  const [busyFormat, setBusyFormat] = useState("");
  const [errorMessage, setErrorMessage] = useState("");

  async function handleExport(format) {
    setBusyFormat(format);
    setErrorMessage("");

    try {
      const exporter = new ScanReportExporter(result, {
        previewUrl,
        gradcamUrl,
        subtitle,
      });
      if (format === "pdf") {
        await exporter.exportPdf();
      } else {
        await exporter.exportPng();
      }
    } catch (error) {
      setErrorMessage(error.message || "Could not export this report.");
    } finally {
      setBusyFormat("");
    }
  }

  return (
    <div className="border-t border-figma-lavender/40 pt-6">
      <h4 className="font-subheading text-base font-semibold text-figma-navy">
        Export report
      </h4>
      <p className="mt-1 font-body text-sm text-figma-lavender">
        Download this screening summary as a PDF or image file.
      </p>

      <div className="mt-4 flex flex-wrap gap-3">
        <button
          type="button"
          className="btn-accent min-h-10 px-5"
          disabled={Boolean(busyFormat)}
          onClick={() => handleExport("pdf")}
        >
          {busyFormat === "pdf" ? "Preparing PDF…" : "Download PDF"}
        </button>
        <button
          type="button"
          className="btn-figma-secondary min-h-10 px-5"
          disabled={Boolean(busyFormat)}
          onClick={() => handleExport("png")}
        >
          {busyFormat === "png" ? "Preparing image…" : "Download image"}
        </button>
      </div>

      {errorMessage ? (
        <p role="alert" className="mt-3 font-body text-sm text-red-800">
          {errorMessage}
        </p>
      ) : null}
    </div>
  );
}
