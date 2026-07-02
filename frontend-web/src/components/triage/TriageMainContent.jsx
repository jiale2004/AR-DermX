import TriageStatusBadge from "./TriageStatusBadge.jsx";

/**
 * @typedef {import('../../data/triagePatients.js').Patient} Patient
 */

function formatArrivalTime(isoString) {
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(isoString));
}

function formatConfidence(value) {
  if (typeof value !== "number" || Number.isNaN(value)) return "—";
  return `${(value * 100).toFixed(0)}%`;
}

/**
 * @param {{ patient: Patient | null }} props
 */
export default function TriageMainContent({ patient }) {
  if (!patient) {
    return (
      <div className="flex flex-1 items-center justify-center p-6">
        <div className="triage-card max-w-md p-8 text-center">
          <p className="font-body text-sm text-clinical-muted">
            Select a patient from the triage queue to review clinical details.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 space-y-4 p-4 md:p-6 lg:p-8">
      <header className="triage-card p-5 md:p-6">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <p className="font-body text-xs font-semibold uppercase tracking-wide text-clinical-muted">
              Active case
            </p>
            <h1 className="mt-1 font-heading text-2xl text-clinical-ink md:text-3xl">
              {patient.name}
            </h1>
            <p className="mt-2 font-body text-base text-clinical-ink">
              {patient.chiefComplaint}
            </p>
          </div>
          <TriageStatusBadge level={patient.level} className="self-start text-sm" />
        </div>
      </header>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <section aria-labelledby="encounter-heading" className="triage-card p-5 md:p-6">
          <h2
            id="encounter-heading"
            className="font-heading text-lg text-clinical-ink"
          >
            Encounter
          </h2>
          <dl className="mt-4 space-y-4">
            <div>
              <dt className="font-body text-xs font-semibold uppercase tracking-wide text-clinical-muted">
                Arrival
              </dt>
              <dd className="mt-1 font-body text-sm text-clinical-ink">
                {formatArrivalTime(patient.arrivalTime)}
              </dd>
            </div>
            <div>
              <dt className="font-body text-xs font-semibold uppercase tracking-wide text-clinical-muted">
                Location
              </dt>
              <dd className="mt-1 font-body text-sm text-clinical-ink">
                {patient.room}
              </dd>
            </div>
            <div>
              <dt className="font-body text-xs font-semibold uppercase tracking-wide text-clinical-muted">
                Clinical notes
              </dt>
              <dd className="mt-1 font-body text-sm leading-relaxed text-clinical-ink">
                {patient.notes}
              </dd>
            </div>
          </dl>
        </section>

        <section aria-labelledby="finding-heading" className="triage-card p-5 md:p-6">
          <h2
            id="finding-heading"
            className="font-heading text-lg text-clinical-ink"
          >
            Skin finding
          </h2>
          <p className="mt-4 font-body text-sm leading-relaxed text-clinical-ink">
            {patient.skinFinding}
          </p>
          <div className="mt-6 rounded-md border border-clinical-border bg-primary-50 p-4">
            <p className="font-body text-xs font-semibold uppercase tracking-wide text-clinical-muted">
              Model confidence
            </p>
            <p className="mt-1 font-heading text-2xl tabular-nums text-clinical-ink">
              {formatConfidence(patient.confidence)}
            </p>
            <p className="mt-1 font-body text-xs text-clinical-muted">
              Screening aid only — not a diagnosis.
            </p>
          </div>
        </section>
      </div>

      <section aria-labelledby="actions-heading" className="triage-card p-5 md:p-6">
        <h2 id="actions-heading" className="font-heading text-lg text-clinical-ink">
          Actions
        </h2>
        <div className="mt-4 flex flex-col gap-3 sm:flex-row sm:flex-wrap">
          <button type="button" className="triage-btn-primary">
            Open scan review
          </button>
          <button
            type="button"
            className="inline-flex min-h-11 min-w-[2.75rem] items-center justify-center rounded-md
              border border-clinical-border bg-clinical-base px-4 py-2.5 font-body text-sm
              font-semibold text-clinical-accent transition hover:bg-[#F0F6FC]
              focus:outline-none focus:ring-2 focus:ring-clinical-accent focus:ring-offset-2"
          >
            Assign clinician
          </button>
          <button
            type="button"
            className="inline-flex min-h-11 min-w-[2.75rem] items-center justify-center rounded-md
              border border-clinical-border bg-clinical-base px-4 py-2.5 font-body text-sm
              font-semibold text-clinical-ink transition hover:bg-primary-50
              focus:outline-none focus:ring-2 focus:ring-clinical-accent focus:ring-offset-2"
          >
            Mark complete
          </button>
        </div>
      </section>
    </div>
  );
}
