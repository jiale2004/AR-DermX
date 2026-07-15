import { useEffect } from "react";
import { Link } from "react-router-dom";

import AppFooter from "../components/AppFooter.jsx";
import HomeScanDemo from "../components/HomeScanDemo.jsx";
import MarketingHeader from "../components/MarketingHeader.jsx";
import MarketingShell from "../components/MarketingShell.jsx";

export default function HomePage() {
  useEffect(() => {
    document.title = "AR-DermX — Skin screening with AR";
  }, []);

  return (
    <MarketingShell>
      <MarketingHeader />

      <main className="flex flex-1 flex-col">
        <section
          aria-labelledby="hero-heading"
          className="mx-auto flex w-full max-w-6xl flex-col items-center justify-center px-4 py-16 md:px-8 md:py-20"
        >
          <div className="home-hero-panel mx-auto w-full max-w-3xl text-center md:text-left">
            <p className="font-body text-xs font-semibold uppercase tracking-widest text-figma-cyan">
              Screening & triage
            </p>
            <h1
              id="hero-heading"
              className="mt-4 font-heading text-4xl font-bold leading-tight text-figma-navy md:text-[44px]"
            >
              AR-assisted skin screening for earlier awareness
            </h1>
            <p className="mt-6 max-w-2xl font-body text-lg text-figma-lavender">
              EfficientNet-B0 classification with Grad-CAM explainability
              supports transparent outputs — not a diagnosis.
            </p>
            <div className="mt-10 flex flex-col gap-4 sm:flex-row sm:flex-wrap sm:items-center sm:justify-center md:justify-start">
              <a
                href="https://apps.apple.com/"
                rel="noopener noreferrer"
                target="_blank"
                className="btn-accent inline-flex justify-center px-6 py-3 text-center sm:min-w-[17rem]"
              >
                Download for iOS
              </a>
              <Link
                to="/login"
                className="btn-figma-secondary inline-flex min-h-12 justify-center px-6 py-3 text-center sm:min-w-[17rem]"
              >
                View past results on the web
              </Link>
            </div>
          </div>
        </section>

        <HomeScanDemo />

        <section
          aria-labelledby="how-heading"
          className="figma-feature-band"
        >
          <div className="mx-auto max-w-6xl px-4 md:px-8">
            <h2
              id="how-heading"
              className="font-heading text-2xl font-bold text-figma-navy md:text-[28px]"
            >
              How it fits together
            </h2>
            <ul className="mt-8 grid gap-6 md:grid-cols-3">
              {[
                {
                  title: "Capture on iPhone",
                  body: "AR Foundation guidance in the iOS app.",
                },
                {
                  title: "Screening signal",
                  body: "EfficientNet-B0 with Grad-CAM explainability.",
                },
                {
                  title: "Your web account",
                  body: "Review past results and manage password.",
                },
              ].map((item) => (
                <li key={item.title} className="home-feature-card">
                  <h3 className="font-subheading text-lg font-semibold text-figma-navy">
                    {item.title}
                  </h3>
                  <p className="mt-2 font-body text-sm text-figma-lavender">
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
