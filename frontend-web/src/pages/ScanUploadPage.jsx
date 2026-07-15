import { useEffect, useId, useState } from "react";

import AppFooter from "../components/AppFooter.jsx";
import AppShell from "../components/AppShell.jsx";
import ScanConsentGate from "../components/ScanConsentGate.jsx";
import ScanResultDisplay from "../components/ScanResultDisplay.jsx";
import UserHeader from "../components/UserHeader.jsx";
import { api, parseVerifyScanResponse } from "../lib/api.js";
import { ConsentStore } from "../lib/consent.js";
import { useAuth } from "../lib/auth.jsx";

const MAX_FILE_BYTES = 10 * 1024 * 1024;

const UPLOAD_TIPS = [
  "Good lighting, lesion in focus",
  "Consent accepted before first scan",
  "Raw model output (no body-part prior)",
  "Results can be exported as PDF/PNG",
];

export default function ScanUploadPage() {
  const { token } = useAuth();
  const inputId = useId();
  const [hasConsent, setHasConsent] = useState(() => ConsentStore.hasAccepted());
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [result, setResult] = useState(null);

  useEffect(() => {
    document.title = result
      ? "AR-DermX — Screening result"
      : "AR-DermX — New scan";
  }, [result]);

  useEffect(() => {
    if (!file) {
      setPreviewUrl("");
      return undefined;
    }
    const url = URL.createObjectURL(file);
    setPreviewUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  function handleFileChange(event) {
    const selected = event.target.files?.[0] ?? null;
    setErrorMessage("");
    setResult(null);

    if (!selected) {
      setFile(null);
      return;
    }

    if (!selected.type.startsWith("image/")) {
      setErrorMessage("Please choose a JPEG or PNG image.");
      setFile(null);
      return;
    }

    if (selected.size > MAX_FILE_BYTES) {
      setErrorMessage("Image must be 10 MB or smaller.");
      setFile(null);
      return;
    }

    setFile(selected);
  }

  function handleReset() {
    setFile(null);
    setResult(null);
    setErrorMessage("");
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setErrorMessage("");
    setResult(null);

    if (!file) {
      setErrorMessage("Choose an image to upload.");
      return;
    }
    if (!token) {
      setErrorMessage("You must be signed in to upload a scan.");
      return;
    }

    setSubmitting(true);
    try {
      const response = await api.verifyScan(token, file);
      const parsed = parseVerifyScanResponse(response);
      if (!parsed) {
        throw new Error("Unexpected response from the server.");
      }
      setResult(parsed);
    } catch (error) {
      setErrorMessage(error.message || "Unable to verify the image.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <AppShell className="min-h-screen">
      <UserHeader title={result ? "Screening result" : "New scan"} />

      <main className="figma-page-content mx-auto w-full max-w-6xl flex-1 px-4 py-8 md:px-8">
        {!hasConsent ? (
          <ScanConsentGate onAccepted={() => setHasConsent(true)} />
        ) : result ? (
          <section aria-labelledby="result-heading">
            <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
              <p
                id="result-heading"
                className="font-body text-sm text-figma-lavender"
              >
                Screening complete. Review the model output below.
              </p>
              <button
                type="button"
                onClick={handleReset}
                className="btn-figma-secondary min-h-10 px-5"
              >
                Upload another
              </button>
            </div>
            <ScanResultDisplay
              result={result}
              previewUrl={previewUrl}
              variant="figma"
            />
          </section>
        ) : (
          <section aria-labelledby="upload-heading">
            <p className="max-w-3xl font-body text-sm text-figma-lavender">
              Upload a clear JPEG or PNG (max 10 MB). Blurry or dark images are
              rejected. Screening aid only — not a diagnosis.
            </p>

            <form
              className="mt-8 grid gap-8 lg:grid-cols-[minmax(0,1fr)_360px]"
              onSubmit={handleSubmit}
            >
              <div className="space-y-6">
                <label htmlFor={inputId} className="scan-dropzone cursor-pointer">
                  <span className="font-subheading text-lg font-semibold text-figma-navy">
                    Choose a skin photo
                  </span>
                  <span className="mt-2 font-body text-sm text-figma-lavender">
                    JPEG or PNG · quality gate applied before inference
                  </span>
                  {file ? (
                    <span className="mt-4 font-body text-sm font-semibold text-accent">
                      {file.name}
                    </span>
                  ) : null}
                  <input
                    id={inputId}
                    name="scan-image"
                    type="file"
                    accept="image/jpeg,image/png,image/webp"
                    className="sr-only"
                    onChange={handleFileChange}
                  />
                </label>

                {previewUrl ? (
                  <img
                    src={previewUrl}
                    alt="Selected scan preview"
                    className="max-h-48 rounded-lg border border-figma-border object-contain"
                  />
                ) : null}

                {errorMessage ? (
                  <p
                    role="alert"
                    className="rounded-md bg-red-50 px-3 py-2 font-body text-sm text-red-800"
                  >
                    {errorMessage}
                  </p>
                ) : null}

                <button
                  type="submit"
                  disabled={submitting}
                  className="btn-accent min-h-12 px-8"
                >
                  {submitting ? "Analysing…" : "Analyse image"}
                </button>
              </div>

              <aside className="scan-tips-panel">
                <h2 className="font-subheading text-base font-semibold text-figma-navy">
                  Before you upload
                </h2>
                <ul className="mt-4 space-y-3 font-body text-sm text-figma-navy">
                  {UPLOAD_TIPS.map((tip) => (
                    <li key={tip} className="flex gap-2">
                      <span aria-hidden="true" className="text-accent">
                        •
                      </span>
                      <span>{tip}</span>
                    </li>
                  ))}
                </ul>
              </aside>
            </form>
          </section>
        )}
      </main>

      <AppFooter compact />
    </AppShell>
  );
}
