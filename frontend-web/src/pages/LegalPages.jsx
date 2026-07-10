import { useEffect } from "react";
import { Link } from "react-router-dom";

import AppFooter from "../components/AppFooter.jsx";
import MarketingShell from "../components/MarketingShell.jsx";
import { PRIVACY_POLICY, TERMS_OF_SERVICE } from "../lib/consent.js";

function LegalPage({ title, body }) {
  useEffect(() => {
    document.title = `AR-DermX — ${title}`;
  }, [title]);

  return (
    <MarketingShell>
      <main className="mx-auto w-full max-w-3xl flex-1 px-4 py-12 md:px-8">
        <article className="home-hero-panel p-6 md:p-8">
          <h1 className="font-heading text-3xl font-bold text-figma-navy">{title}</h1>
          <pre className="mt-6 whitespace-pre-wrap font-body text-sm leading-relaxed text-figma-navy">
            {body}
          </pre>
          <p className="mt-8">
            <Link to="/register" className="btn-figma-secondary inline-flex min-h-9 px-6">
              Back to register
            </Link>
          </p>
        </article>
      </main>
      <AppFooter compact />
    </MarketingShell>
  );
}

export function TermsPage() {
  return <LegalPage title="Terms of Service" body={TERMS_OF_SERVICE} />;
}

export function PrivacyPage() {
  return <LegalPage title="Privacy Policy" body={PRIVACY_POLICY} />;
}
