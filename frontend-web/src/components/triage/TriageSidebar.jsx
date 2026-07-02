import TriageStatusBadge from "./TriageStatusBadge.jsx";

/**
 * @typedef {import('../../data/triagePatients.js').Patient} Patient
 */

/**
 * @param {{
 *   patients: Patient[],
 *   selectedPatientId: string | null,
 *   onSelectPatient: (id: string) => void,
 *   isOpen: boolean,
 *   onClose: () => void,
 * }} props
 */
export default function TriageSidebar({
  patients,
  selectedPatientId,
  onSelectPatient,
  isOpen,
  onClose,
}) {
  return (
    <>
      {isOpen ? (
        <button
          type="button"
          aria-label="Close patient list"
          className="fixed inset-0 z-30 bg-clinical-ink/40 md:hidden"
          onClick={onClose}
        />
      ) : null}

      <aside
        id="triage-sidebar"
        aria-label="Patient triage list"
        className={
          "fixed inset-y-0 left-0 z-40 flex w-72 flex-col border-r border-clinical-border " +
          "bg-clinical-base shadow-lg transition-transform duration-200 ease-out " +
          "md:static md:z-auto md:translate-x-0 md:shadow-none " +
          (isOpen ? "translate-x-0" : "-translate-x-full md:translate-x-0")
        }
      >
        <div className="border-b border-clinical-border px-4 py-4 md:px-5">
          <h2 className="font-heading text-lg text-clinical-ink">Triage Queue</h2>
          <p className="mt-0.5 font-body text-sm text-clinical-muted">
            {patients.length} patient{patients.length === 1 ? "" : "s"} waiting
          </p>
        </div>

        <ul className="flex-1 overflow-y-auto p-2" role="list">
          {patients.map((patient) => {
            const isSelected = patient.id === selectedPatientId;
            return (
              <li key={patient.id}>
                <button
                  type="button"
                  onClick={() => {
                    onSelectPatient(patient.id);
                    onClose();
                  }}
                  aria-current={isSelected ? "true" : undefined}
                  className={
                    "mb-1 flex w-full min-h-[3.25rem] flex-col gap-2 rounded-lg border px-3 py-3 " +
                    "text-left transition focus:outline-none focus:ring-2 focus:ring-clinical-accent " +
                    (isSelected
                      ? "border-clinical-accent/40 bg-clinical-accent/[0.06]"
                      : "border-transparent hover:border-clinical-border hover:bg-primary-50")
                  }
                >
                  <div className="flex items-start justify-between gap-2">
                    <span className="font-body text-sm font-semibold text-clinical-ink">
                      {patient.name}
                    </span>
                    <TriageStatusBadge level={patient.level} />
                  </div>
                  <span className="line-clamp-1 font-body text-xs text-clinical-muted">
                    {patient.chiefComplaint}
                  </span>
                </button>
              </li>
            );
          })}
        </ul>
      </aside>
    </>
  );
}
