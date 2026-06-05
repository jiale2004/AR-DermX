import { Link } from "react-router-dom";
import { useEffect } from "react";

import AppFooter from "../components/AppFooter.jsx";
import MarketingShell from "../components/MarketingShell.jsx";

export default function HomePage() {
  useEffect(() => {
    document.title = "AR-DermX — Skin screening with AR";
  }, []);

  return (
    <MarketingShell className="text-primary-ink">
      <header className="sticky top-0 z-10 border-b border-accent/30 bg-primary-surface/85 backdrop-blur-sm">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4 md:px-8">
          <Link to="/" className="font-heading text-xl text-secondary-900">
            AR-DermX
          </Link>
          <nav aria-label="Site" className="flex items-center gap-4 md:gap-6">
            <Link
              to="/login"
              className="font-body text-sm text-secondary-700 transition hover:text-accent-600"
            >
              Sign in
            </Link>
            <Link
              to="/register"
              className="btn-accent py-2 text-sm px-4"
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
            <p className="font-body text-sm font-medium uppercase tracking-widest text-accent-700">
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
                href="https://apps.apple.com/"
                rel="noopener noreferrer"
                target="_blank"
                className="btn-accent inline-flex justify-center px-6 py-3 text-center"
              >
                Download for iOS
              </a>
              <Link
                to="/register"
                className="inline-flex justify-center rounded-md border border-accent/40 bg-primary-surface/90 px-6 py-3 font-body font-medium text-secondary-800 shadow-sm transition hover:border-accent-500 hover:bg-primary-surface hover:text-accent-700"
              >
                View past results on the web
              </Link>
            </div>
            <p className="mt-6 max-w-2xl font-body text-sm text-secondary-600">
              The AR-DermX mobile app is the primary capture experience. Create
              an account here to review history and manage your password.
            </p>
          </div>
        </section>

        <section
          aria-labelledby="how-heading"
          className="border-y border-accent/25 bg-secondary-200/45 py-16 backdrop-blur-[1px] md:py-20"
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
