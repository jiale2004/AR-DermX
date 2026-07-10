import { useState } from "react";
import { Link } from "react-router-dom";

import { ConsentStore } from "../lib/consent.js";

/**
 * FR-02 gate shown before the first web scan upload in a browser.
 */
export default function ScanConsentGate({ onAccepted }) {
  const [acceptedTerms, setAcceptedTerms] = useState(false);
  const [acceptedCamera, setAcceptedCamera] = useState(false);

  function handleContinue() {
    ConsentStore.accept();
    onAccepted();
  }

  const canContinue = acceptedTerms && acceptedCamera;

  return (
    <section
      aria-labelledby="consent-heading"
      className="figma-panel p-6 md:p-8"
    >
      <h2
        id="consent-heading"
        className="font-subheading text-xl font-bold text-figma-navy"
      >
        Consent required
      </h2>
      <p className="mt-2 font-body text-sm text-figma-lavender">
        Before uploading a skin photo, please review and accept the Terms of
        Service and Privacy Policy. Uploaded images may be stored with your
        account for history and export.
      </p>

      <div className="mt-4 flex flex-wrap gap-3">
        <Link to="/terms" className="font-body text-sm font-semibold text-accent hover:underline">
          Terms of Service
        </Link>
        <Link to="/privacy" className="font-body text-sm font-semibold text-accent hover:underline">
          Privacy Policy
        </Link>
      </div>

      <label className="mt-6 flex items-start gap-3 font-body text-sm text-figma-navy">
        <input
          type="checkbox"
          className="mt-1"
          checked={acceptedTerms}
          onChange={(event) => setAcceptedTerms(event.target.checked)}
        />
        <span>I have read and agree to the Terms of Service and Privacy Policy.</span>
      </label>

      <label className="mt-3 flex items-start gap-3 font-body text-sm text-figma-navy">
        <input
          type="checkbox"
          className="mt-1"
          checked={acceptedCamera}
          onChange={(event) => setAcceptedCamera(event.target.checked)}
        />
        <span>
          I consent to uploading skin images for AI-assisted screening (not a
          medical diagnosis).
        </span>
      </label>

      <button
        type="button"
        className="btn-accent mt-6 min-h-11 px-6"
        disabled={!canContinue}
        onClick={handleContinue}
      >
        Continue to upload
      </button>
    </section>
  );
}
