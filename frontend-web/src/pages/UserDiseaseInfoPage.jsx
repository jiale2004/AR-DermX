import { useEffect } from "react";

import AppFooter from "../components/AppFooter.jsx";
import AppShell from "../components/AppShell.jsx";
import DiseaseEncyclopedia from "../components/DiseaseEncyclopedia.jsx";
import UserHeader from "../components/UserHeader.jsx";

export default function UserDiseaseInfoPage() {
  useEffect(() => {
    document.title = "AR-DermX — Disease info";
  }, []);

  return (
    <AppShell className="min-h-screen">
      <UserHeader title="Disease info" />

      <main className="figma-page-content mx-auto w-full max-w-6xl flex-1 px-4 py-8 md:px-8">
        <section aria-labelledby="disease-info-heading">
          <h2
            id="disease-info-heading"
            className="font-subheading text-2xl font-bold text-figma-navy"
          >
            Supported condition encyclopedia
          </h2>
          <p className="mt-1 font-body text-sm text-figma-lavender">
            Learn about the skin condition categories AR-DermX can screen for.
            This reference is educational and does not replace medical advice.
          </p>
          <DiseaseEncyclopedia />
        </section>
      </main>

      <AppFooter compact />
    </AppShell>
  );
}
