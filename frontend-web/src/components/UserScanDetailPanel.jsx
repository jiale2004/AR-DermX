import { useEffect, useState } from "react";

import { api } from "../lib/api.js";
import ScanResultExportActions from "./ScanResultExportActions.jsx";

function formatConfidence(value) {
  if (typeof value !== "number" || Number.isNaN(value)) return "—";
  return `${value.toFixed(1)}%`;
}

function scanModeLabel(scanMode) {
  if (scanMode === "live_ar") return "Live AR Scan";
  if (scanMode === "static_capture") return "Photo Capture";
  return "Scan";
}

export default function UserScanDetailPanel({ token, scan, onClose }) {
  const [originalUrl, setOriginalUrl] = useState("");
  const [gradcamUrl, setGradcamUrl] = useState("");
  const [status, setStatus] = useState("idle");
  const [errorMessage, setErrorMessage] = useState("");

  useEffect(() => {
    let cancelled = false;
    const objectUrls = [];

    async function loadMedia() {
      if (!token || !scan) return;

      setStatus("loading");
      setErrorMessage("");
      setOriginalUrl("");
      setGradcamUrl("");

      try {
        if (scan.has_original_image) {
          const blob = await api.getMyScanOriginalBlob(token, scan.id);
          if (!cancelled) {
            const url = URL.createObjectURL(blob);
            objectUrls.push(url);
            setOriginalUrl(url);
          }
        }
        if (scan.has_gradcam) {
          const blob = await api.getMyScanGradcamBlob(token, scan.id);
          if (!cancelled) {
            const url = URL.createObjectURL(blob);
            objectUrls.push(url);
            setGradcamUrl(url);
          }
        }
        if (!cancelled) {
          setStatus("ready");
        }
      } catch (error) {
        if (!cancelled) {
          setErrorMessage(error.message || "Unable to load saved scan media.");
          setStatus("error");
        }
      }
    }

    loadMedia();

    return () => {
      cancelled = true;
      objectUrls.forEach((url) => URL.revokeObjectURL(url));
    };
  }, [token, scan]);

  if (!scan) return null;

  const exportResult = {
    predictedLabel: scan.disease_name,
    confidencePercent: Number(scan.confidence_score),
    rawPredictedLabel: scan.disease_name,
    rawConfidencePercent: Number(scan.confidence_score),
    anatomicalPriorApplied: false,
    lowConfidence: false,
    bodyPart: "unspecified",
    topPredictions: [],
    gradcamBase64: null,
    modelReady: true,
    filename: `scan-${scan.id}`,
  };

  return (
    <section
      aria-labelledby={`scan-detail-${scan.id}`}
      className="figma-panel mt-6 p-6"
    >
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h3
            id={`scan-detail-${scan.id}`}
            className="font-subheading text-lg font-semibold text-figma-navy"
          >
            Scan #{scan.id}
          </h3>
          <p className="mt-1 font-body text-sm text-figma-lavender">
            {scan.disease_name} · {formatConfidence(scan.confidence_score)} ·{" "}
            {scanModeLabel(scan.scan_mode)}
          </p>
        </div>
        <button
          type="button"
          className="btn-figma-secondary min-h-9 px-4"
          onClick={onClose}
        >
          Close
        </button>
      </div>

      <p className="mt-4 rounded-lg border border-figma-lavender bg-white/70 px-4 py-3 font-body text-sm text-figma-navy">
        Screening aid only — not a diagnosis. Consult a clinician for medical
        decisions.
      </p>

      {status === "loading" ? (
        <p className="mt-4 font-body text-sm text-figma-lavender">
          Loading saved media…
        </p>
      ) : null}

      {errorMessage ? (
        <p role="alert" className="mt-4 font-body text-sm text-red-800">
          {errorMessage}
        </p>
      ) : null}

      <div className="mt-4 grid gap-4 md:grid-cols-2">
        {originalUrl ? (
          <figure>
            <figcaption className="font-body text-sm font-semibold text-figma-navy">
              Original scan
            </figcaption>
            <img
              src={originalUrl}
              alt={`Original image for scan ${scan.id}`}
              className="mt-2 max-h-72 w-full rounded-lg border border-figma-lavender object-contain"
            />
          </figure>
        ) : null}
        {gradcamUrl ? (
          <figure>
            <figcaption className="font-body text-sm font-semibold text-figma-navy">
              Grad-CAM explainability
            </figcaption>
            <img
              src={gradcamUrl}
              alt={`Grad-CAM overlay for scan ${scan.id}`}
              className="mt-2 max-h-72 w-full rounded-lg border border-figma-lavender object-contain"
            />
          </figure>
        ) : null}
      </div>

      {!scan.has_original_image && !scan.has_gradcam ? (
        <p className="mt-4 font-body text-sm text-figma-lavender">
          {scan.scan_mode === "live_ar"
            ? "Live AR sessions store the screening label only. No photo or Grad-CAM was saved."
            : "No saved media is available for this scan. New authenticated photo captures store the original image and Grad-CAM."}
        </p>
      ) : null}

      <div className="mt-6">
        <ScanResultExportActions
          result={exportResult}
          previewUrl={originalUrl || null}
          gradcamUrl={gradcamUrl || null}
          subtitle={`History scan #${scan.id}`}
        />
      </div>
    </section>
  );
}
