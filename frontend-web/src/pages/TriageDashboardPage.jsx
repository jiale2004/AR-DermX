import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";

import TriageDashboardLayout from "../components/triage/TriageDashboardLayout.jsx";
import TriageMainContent from "../components/triage/TriageMainContent.jsx";
import TriageSidebar from "../components/triage/TriageSidebar.jsx";
import { TRIAGE_PATIENTS } from "../data/triagePatients.js";

export default function TriageDashboardPage() {
  const [selectedPatientId, setSelectedPatientId] = useState(
    TRIAGE_PATIENTS[0]?.id ?? null,
  );
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const selectedPatient = useMemo(
    () => TRIAGE_PATIENTS.find((patient) => patient.id === selectedPatientId) ?? null,
    [selectedPatientId],
  );

  useEffect(() => {
    document.title = "Medical Triage — AR-DermX";
  }, []);

  const header = (
    <div className="flex flex-1 items-center justify-between gap-4">
      <div>
        <p className="font-body text-xs font-semibold uppercase tracking-wide text-clinical-muted">
          AR-DermX
        </p>
        <p className="font-heading text-lg text-clinical-ink">Medical Triage</p>
      </div>
      <Link
        to="/"
        className="inline-flex min-h-11 items-center rounded-md px-3 font-body text-sm
          font-semibold text-clinical-accent underline-offset-2 hover:underline
          focus:outline-none focus:ring-2 focus:ring-clinical-accent"
      >
        Home
      </Link>
    </div>
  );

  return (
    <TriageDashboardLayout
      header={header}
      sidebarOpen={sidebarOpen}
      onToggleSidebar={() => setSidebarOpen((open) => !open)}
      sidebar={
        <TriageSidebar
          patients={TRIAGE_PATIENTS}
          selectedPatientId={selectedPatientId}
          onSelectPatient={setSelectedPatientId}
          isOpen={sidebarOpen}
          onClose={() => setSidebarOpen(false)}
        />
      }
    >
      <TriageMainContent patient={selectedPatient} />
    </TriageDashboardLayout>
  );
}
