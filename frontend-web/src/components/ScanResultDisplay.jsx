import ScanResultExportActions from "./ScanResultExportActions.jsx";
import TriageStatusBadge from "./triage/TriageStatusBadge.jsx";

function formatPercent(value) {
  if (typeof value !== "number" || Number.isNaN(value)) return "—";
  return `${value.toFixed(1)}%`;
}

function readPredictionConfidence(item) {
  if (!item || typeof item !== "object") return 0;
  return Number(item["confidence (%)"] ?? item.confidence_percent ?? item.confidence ?? 0);
}

function normalizeTriageLevel(level) {
  if (level === "red" || level === "green" || level === "orange") {
    return level;
  }
  return "orange";
}

export default function ScanResultDisplay({ result, subtitle, previewUrl }) {
  if (!result) {
    return null;
  }

  const displayLabel = result.rawPredictedLabel || result.predictedLabel || "—";
  const displayConfidence =
    result.rawConfidencePercent ?? result.confidencePercent ?? 0;
  const triageLevel = normalizeTriageLevel(result.triageLevel);

  return (
    <div className="space-y-6">
      <header>
        <h3 className="font-subheading text-lg font-semibold text-figma-navy">
          Screening result
        </h3>
        <p className="mt-1 font-body text-sm text-figma-lavender">
          {result.filename ? `File: ${result.filename}` : null}
          {subtitle ? ` · ${subtitle}` : " · Raw model output"}
        </p>
      </header>

      {result.lowConfidence ? (
        <p
          role="status"
          className="rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 font-body text-sm text-amber-900"
        >
          Low confidence — arrange professional review. This screening output is
          not a diagnosis.
        </p>
      ) : (
        <p className="rounded-lg border border-figma-lavender bg-white/70 px-4 py-3 font-body text-sm text-figma-navy">
          Screening aid only — not a diagnosis. Consult a clinician for medical
          decisions.
        </p>
      )}

      <div className="figma-panel p-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <p className="font-body text-xs font-semibold uppercase tracking-wide text-figma-lavender">
            Model prediction
          </p>
          <TriageStatusBadge level={triageLevel} />
        </div>
        <p className="mt-2 font-heading text-2xl font-bold text-figma-navy">
          {displayLabel}
        </p>
        <p className="mt-1 font-body text-sm text-figma-lavender">
          Confidence: {formatPercent(displayConfidence)}
        </p>
        {result.clinicalAdvice ? (
          <p className="mt-4 rounded-lg border border-figma-lavender/50 bg-white/70 px-3 py-2 font-body text-sm text-figma-navy">
            <span className="font-semibold">Advice: </span>
            {result.clinicalAdvice}
          </p>
        ) : null}
      </div>

      {result.topPredictions.length > 0 ? (
        <div>
          <h4 className="font-subheading text-base font-semibold text-figma-navy">
            Other possibilities
          </h4>
          <ul className="mt-3 space-y-2 font-body text-sm text-figma-navy">
            {result.topPredictions.map((item) => (
              <li
                key={item.label}
                className="flex items-center justify-between rounded-lg border border-figma-lavender bg-white/80 px-3 py-2"
              >
                <span>{item.label}</span>
                <span className="tabular-nums text-figma-lavender">
                  {formatPercent(readPredictionConfidence(item))}
                </span>
              </li>
            ))}
          </ul>
        </div>
      ) : null}

      {result.gradcamBase64 ? (
        <div>
          <h4 className="font-subheading text-base font-semibold text-figma-navy">
            Grad-CAM explainability
          </h4>
          <p className="mt-1 font-body text-sm text-figma-lavender">
            Highlighted regions influenced the model&apos;s top prediction.
          </p>
          <img
            src={`data:image/jpeg;base64,${result.gradcamBase64}`}
            alt="Grad-CAM heatmap overlay on the scan"
            className="mt-4 max-w-full rounded-lg border border-figma-lavender"
          />
        </div>
      ) : null}

      {!result.modelReady ? (
        <p className="font-body text-sm text-red-800">
          Model weights were not loaded on the server. Contact the administrator.
        </p>
      ) : null}

      <ScanResultExportActions
        result={result}
        previewUrl={previewUrl}
        subtitle={subtitle}
        gradcamUrl={
          result.gradcamBase64
            ? `data:image/jpeg;base64,${result.gradcamBase64}`
            : null
        }
      />
    </div>
  );
}
