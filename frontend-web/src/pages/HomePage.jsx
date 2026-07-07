import { Link } from "react-router-dom";
import { useEffect } from "react";

import AppFooter from "../components/AppFooter.jsx";
import HomeScanDemo from "../components/HomeScanDemo.jsx";
import MarketingShell from "../components/MarketingShell.jsx";

export default function HomePage() {
  useEffect(() => {
    document.title = "AR-DermX — Skin screening with AR";
  }, []);

  return (
    <MarketingShell className="text-primary-ink">
      <header className="site-header-dark">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4 md:px-8">
          <Link to="/" className="font-heading text-xl text-secondary-ink">
            AR-DermX
          </Link>
          <nav aria-label="Site" className="flex items-center gap-4 md:gap-6">
            <Link
              to="/login"
              className="inline-flex min-h-11 items-center font-body text-sm font-semibold text-secondary-ink/85 transition hover:text-secondary-ink"
            >
              Sign in
            </Link>
            <Link
              to="/register"
              className="btn-accent px-4 py-2 text-sm"
            >
              Create account
            </Link>
          </nav>
        </div>
      </header>

      <main className="flex flex-1 flex-col">
        <section
          aria-labelledby="hero-heading"
          className="mx-auto flex w-full max-w-6xl flex-1 items-center justify-center px-4 py-16 md:px-8 md:py-24"
        >
          <div className="home-hero-panel mx-auto w-full max-w-3xl p-6 md:p-8">
            <p className="font-body text-sm font-semibold uppercase tracking-widest text-accent">
              Screening & triage
            </p>
            <h1
              id="hero-heading"
              className="mt-4 font-heading text-4xl leading-tight text-secondary-900 md:text-5xl"
            >
              AR-assisted skin screening for earlier awareness
            </h1>
            <p className="mt-6 max-w-2xl font-body text-lg text-secondary-700">
              AR-DermX combines efficient on-device capture guidance with
              model-assisted triage for conditions including acne, eczema,
              psoriasis, and melanoma—supporting follow-up with a clinician, not
              replacing one.
            </p>
            <div className="mt-10 flex flex-col gap-4 sm:flex-row sm:items-center">
              <a
                href="#try-scan"
                className="btn-accent inline-flex justify-center px-6 py-3 text-center"
              >
                Try sample scans
              </a>
              <a
                href="https://apps.apple.com/"
                rel="noopener noreferrer"
                target="_blank"
                className="inline-flex min-h-11 items-center justify-center rounded-md border border-secondary-100 bg-primary-surface px-6 py-3 font-body font-semibold text-secondary-800 shadow-sm transition hover:border-accent hover:text-accent"
              >
                Download for iOS
              </a>
              <Link
                to="/register"
                className="inline-flex min-h-11 items-center justify-center rounded-md border border-secondary-100 bg-primary-surface px-6 py-3 font-body font-semibold text-secondary-800 shadow-sm transition hover:border-accent hover:text-accent"
              >
                View past results on the web
              </Link>
            </div>
            <p className="mt-6 max-w-2xl font-body text-sm text-secondary-600">
              Try four library photos on this page with no sign-in, or create an
              account to upload your own images and review history.
            </p>
          </div>
        </section>

        <HomeScanDemo />

        <section
          aria-labelledby="how-heading"
          className="border-y border-secondary-100 bg-primary-surface/80 py-16 md:py-20"
        >
          <div className="mx-auto max-w-6xl px-4 md:px-8">
            <h2
              id="how-heading"
              className="font-subheading text-2xl text-secondary-900 md:text-3xl"
            >
              How it fits together
            </h2>
            <ul className="mt-8 grid gap-6 md:grid-cols-3">
              {[
                {
                  title: "Capture on iPhone",
                  body: "Use AR Foundation–based guidance in the Unity iOS app to align distance and framing before submitting a scan.",
                },
                {
                  title: "Screening signal",
                  body: "EfficientNet-B0 classification with Grad-CAM explainability supports transparent, reviewable outputs.",
                },
                {
                  title: "Your web account",
                  body: "Sign up to revisit past results, reset your password, and stay organized alongside your care journey.",
                },
              ].map((item) => (
                <li key={item.title} className="home-feature-card p-6">
                  <h3 className="font-subheading text-lg text-secondary-900">
                    {item.title}
                  </h3>
                  <p className="mt-2 font-body text-sm text-secondary-600">
                    {item.body}
                  </p>
                </li>
              ))}
            </ul>
          </div>
        </section>

      </main>
      <AppFooter />
    </MarketingShell>
  );
}
