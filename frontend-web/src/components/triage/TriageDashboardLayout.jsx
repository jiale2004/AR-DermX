import AppShell from "../AppShell.jsx";

/**
 * @param {{
 *   children: import('react').ReactNode,
 *   header?: import('react').ReactNode,
 *   sidebar: import('react').ReactNode,
 *   onToggleSidebar?: () => void,
 *   sidebarOpen?: boolean,
 * }} props
 */
export default function TriageDashboardLayout({
  children,
  header,
  sidebar,
  onToggleSidebar,
  sidebarOpen = false,
}) {
  return (
    <AppShell className="min-h-screen text-clinical-ink">
      <header className="sticky top-0 z-20 border-b border-clinical-border bg-clinical-base/95 backdrop-blur-sm">
        <div className="flex min-h-14 items-center gap-3 px-4 md:px-6">
          {onToggleSidebar ? (
            <button
              type="button"
              onClick={onToggleSidebar}
              aria-expanded={sidebarOpen}
              aria-controls="triage-sidebar"
              className="inline-flex min-h-11 min-w-11 items-center justify-center rounded-md
                border border-clinical-border text-clinical-ink transition hover:bg-primary-50
                focus:outline-none focus:ring-2 focus:ring-clinical-accent md:hidden"
            >
              <span className="sr-only">Toggle patient list</span>
              <svg
                xmlns="http://www.w3.org/2000/svg"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                className="h-5 w-5"
                aria-hidden="true"
              >
                <path d="M4 6h16M4 12h16M4 18h16" />
              </svg>
            </button>
          ) : null}

          {header ?? (
            <div className="flex flex-1 items-center justify-between gap-4">
              <div>
                <p className="font-body text-xs font-semibold uppercase tracking-wide text-clinical-muted">
                  AR-DermX
                </p>
                <p className="font-heading text-lg text-clinical-ink">
                  Medical Triage
                </p>
              </div>
            </div>
          )}
        </div>
      </header>

      <div className="flex min-h-0 flex-1 overflow-hidden">
        {sidebar}
        <main
          id="triage-main"
          className="flex min-w-0 flex-1 flex-col overflow-y-auto bg-transparent"
        >
          {children}
        </main>
      </div>
    </AppShell>
  );
}
