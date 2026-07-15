import { useEffect } from "react";
import { Link } from "react-router-dom";

import AppFooter from "../components/AppFooter.jsx";
import FigmaLandingShell from "../components/FigmaLandingShell.jsx";
import HomeScanDemo from "../components/HomeScanDemo.jsx";
import MarketingHeader from "../components/MarketingHeader.jsx";

const FEATURE_ITEMS = [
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
];

/** Public landing page. The implemented web UI is the source of truth for Figma. */
export default function HomePage() {
  useEffect(() => {
    document.title = "AR-DermX — Skin screening with AR";
  }, []);

  return (
    <FigmaLandingShell>
      <MarketingHeader />

      <main className="flex flex-1 flex-col">
        <section
          aria-labelledby="hero-heading"
          className="mx-auto w-full max-w-3xl px-4 pb-6 pt-12 md:px-8 md:pt-14"
        >
          <div className="home-hero-panel-figma">
            <p className="home-eyebrow">Screening & triage</p>
            <h1
              id="hero-heading"
              className="mt-4 font-heading text-[44px] font-bold leading-tight text-gray-900"
            >
              AR-assisted skin screening for earlier awareness
            </h1>
            <p className="mt-6 max-w-none font-body text-lg text-secondary-500">
              EfficientNet-B0 classification with Grad-CAM explainability
              supports transparent outputs — not a diagnosis.
            </p>
            <div className="mt-10 flex flex-col gap-4 sm:flex-row">
              <a
                href="https://apps.apple.com/"
                rel="noopener noreferrer"
                target="_blank"
                className="btn-marketing-primary sm:min-w-[17rem] sm:flex-1"
              >
                Download for iOS
              </a>
              <Link
                to="/login"
                className="btn-figma-secondary min-h-12 sm:min-w-[17rem] sm:flex-1"
              >
                View past results on the web
              </Link>
            </div>
          </div>
        </section>

        <HomeScanDemo />

        <section
          aria-labelledby="how-heading"
          className="figma-home-feature-band"
        >
          <div className="mx-auto w-full max-w-6xl px-4 md:px-8">
            <h2
              id="how-heading"
              className="font-heading text-[28px] font-bold text-gray-900"
            >
              How it fits together
            </h2>
            <ul className="mt-8 grid gap-6 md:grid-cols-3">
              {FEATURE_ITEMS.map((item) => (
                <li key={item.title} className="home-feature-card-figma">
                  <h3 className="font-subheading text-lg font-semibold text-gray-900">
                    {item.title}
                  </h3>
                  <p className="mt-2 font-body text-sm text-secondary-500">
                    {item.body}
                  </p>
                </li>
              ))}
            </ul>
          </div>
        </section>
      </main>

      <AppFooter landing />
    </FigmaLandingShell>
  );
}
