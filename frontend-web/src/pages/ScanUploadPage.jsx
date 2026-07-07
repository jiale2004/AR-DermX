import { useEffect, useState } from "react";

import AppFooter from "../components/AppFooter.jsx";
import AppShell from "../components/AppShell.jsx";
import ScanResultDisplay from "../components/ScanResultDisplay.jsx";
import UserHeader from "../components/UserHeader.jsx";
import { api, parseVerifyScanResponse } from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";

const MAX_FILE_BYTES = 10 * 1024 * 1024;

export default function ScanUploadPage() {
  const { token } = useAuth();
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [result, setResult] = useState(null);

  useEffect(() => {
    document.title = "AR-DermX — New scan";
  }, []);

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
      <UserHeader title="New scan" />

      <main className="mx-auto w-full max-w-5xl flex-1 px-4 py-8 md:px-8">
        <section aria-labelledby="upload-heading" className="card p-6 md:p-8">
          <h2
            id="upload-heading"
            className="font-subheading text-xl text-secondary-900"
          >
            Upload a skin photo
          </h2>
          <p className="mt-2 font-body text-sm text-secondary-600">
            Submit a clear photo for Run 004 triage screening. The model
            classifies the image directly with no body-area adjustment. This
            tool does not provide a clinical diagnosis.
          </p>

          <form className="mt-6 space-y-5" onSubmit={handleSubmit}>
            <div>
              <label
                htmlFor="scan-image"
                className="block font-body text-sm font-semibold text-secondary-800"
              >
                Image file
              </label>
              <input
                id="scan-image"
                name="scan-image"
                type="file"
                accept="image/jpeg,image/png,image/webp"
                className="mt-2 block w-full font-body text-sm text-secondary-700 file:mr-4 file:rounded-md file:border-0 file:bg-primary-50 file:px-4 file:py-2 file:font-semibold file:text-secondary-800 hover:file:bg-primary-200"
                onChange={handleFileChange}
              />
              {previewUrl ? (
                <img
                  src={previewUrl}
                  alt="Selected scan preview"
                  className="mt-4 max-h-64 rounded-md border border-secondary-100 object-contain"
                />
              ) : null}
            </div>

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
              className="btn-accent w-full sm:w-auto"
            >
              {submitting ? "Analysing…" : "Analyse image"}
            </button>
          </form>
        </section>

        {result ? (
          <section className="card mt-8 p-6 md:p-8">
            <ScanResultDisplay result={result} />
          </section>
        ) : null}
      </main>

      <AppFooter compact />
    </AppShell>
  );
}
