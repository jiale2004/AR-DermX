import { useState } from "react";
import { Link } from "react-router-dom";

import { HOME_SAMPLE_SCANS, sampleScanUrl } from "../data/sampleScans.js";
import { api, parseVerifyScanResponse } from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";
import ScanResultDisplay from "./ScanResultDisplay.jsx";

async function fetchSampleFile(filename) {
  const response = await fetch(sampleScanUrl(filename));
  if (!response.ok) {
    throw new Error(`Could not load sample image (${response.status}).`);
  }
  const blob = await response.blob();
  return new File([blob], filename, { type: blob.type || "image/png" });
}

export default function HomeScanDemo() {
  const { token } = useAuth();
  const [activeId, setActiveId] = useState(null);
  const [loadingId, setLoadingId] = useState(null);
  const [errorMessage, setErrorMessage] = useState("");
  const [result, setResult] = useState(null);
  const [activeSample, setActiveSample] = useState(null);

  async function handleTrySample(sample) {
    setActiveId(sample.id);
    setActiveSample(sample);
    setLoadingId(sample.id);
    setErrorMessage("");
    setResult(null);

    try {
      const file = await fetchSampleFile(sample.filename);
      const response = await api.verifyDemoScan(file);
      const parsed = parseVerifyScanResponse(response);
      if (!parsed) {
        throw new Error("Unexpected response from the server.");
      }
      setResult(parsed);
    } catch (error) {
      setErrorMessage(error.message || "Unable to analyse this sample.");
    } finally {
      setLoadingId(null);
    }
  }

  return (
    <section
      id="try-scan"
      aria-labelledby="try-scan-heading"
      className="border-y border-figma-border py-16 md:py-20"
    >
      <div className="mx-auto max-w-6xl px-4 md:px-8">
        <div className="max-w-3xl">
          <h2
            id="try-scan-heading"
            className="font-subheading text-2xl font-bold text-figma-navy md:text-3xl"
          >
            Try the screening model
          </h2>
          <p className="mt-3 font-body text-figma-lavender">
            Tap a sample photo to run the model on the live API. No
            sign-in required for demos; upload your own image after you create
            an account.
          </p>
          <p className="mt-2 font-body text-sm text-figma-navy/80">
            Screening aid only — sample outputs are not a medical diagnosis and
            are never saved to your account history.
          </p>
        </div>

        <ul className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {HOME_SAMPLE_SCANS.map((sample) => {
            const isLoading = loadingId === sample.id;
            const isActive = activeId === sample.id;
            return (
              <li key={sample.id} className="flex">
                <button
                  type="button"
                  onClick={() => handleTrySample(sample)}
                  disabled={Boolean(loadingId)}
                  className={
                    "home-feature-card flex h-full w-full flex-col overflow-hidden p-0 text-left transition " +
                    (isActive
                      ? "ring-2 ring-accent"
                      : "hover:border-accent/60")
                  }
                >
                  <img
                    src={sampleScanUrl(sample.filename)}
                    alt=""
                    className="h-36 w-full shrink-0 object-cover"
                  />
                  <div className="flex flex-1 flex-col p-4">
                    <p className="font-subheading text-sm font-semibold text-figma-navy">
                      {sample.title}
                    </p>
                    <p className="mt-1 min-h-[2.5rem] font-body text-xs leading-5 text-figma-lavender">
                      {sample.description}
                    </p>
                    <p className="mt-auto pt-3 font-body text-xs font-semibold text-figma-cyan">
                      {isLoading ? "Analysing…" : "Try this sample"}
                    </p>
                  </div>
                </button>
              </li>
            );
          })}
        </ul>

        {errorMessage ? (
          <p
            role="alert"
            className="mt-6 rounded-md bg-red-50 px-3 py-2 font-body text-sm text-red-800"
          >
            {errorMessage}
          </p>
        ) : null}

        {result && activeSample ? (
          <div className="card mt-8 p-6 md:p-8">
            <img
              src={sampleScanUrl(activeSample.filename)}
              alt={activeSample.title}
              className="mb-6 max-h-48 rounded-md border border-secondary-100 object-contain"
            />
            <ScanResultDisplay
              result={result}
              subtitle={`Sample: ${activeSample.title}`}
              previewUrl={sampleScanUrl(activeSample.filename)}
            />
          </div>
        ) : null}

        <div className="mt-8 flex flex-col gap-3 sm:flex-row sm:items-center">
          <Link
            to={token ? "/scan" : "/login"}
            state={token ? undefined : { from: { pathname: "/scan" } }}
            className="btn-accent inline-flex justify-center px-6 py-3"
          >
            Upload your own photo
          </Link>
          <Link
            to="/register"
            className="btn-figma-secondary inline-flex min-h-11 justify-center px-6 py-3"
          >
            Create account to save results
          </Link>
        </div>
        <p className="mt-4 font-body text-xs text-figma-lavender">
          Demo samples run against the live API with raw model output only
          (no body-area prior). Screening aid — not a diagnosis.
        </p>
      </div>
    </section>
  );
}
