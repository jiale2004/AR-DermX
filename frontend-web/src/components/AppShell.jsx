/**
 * Full-screen app wrapper with subtle clinical fluid background behind content.
 *
 * @param {{
 *   children: import("react").ReactNode,
 *   className?: string,
 * }} props
 */
export default function AppShell({ children, className = "" }) {
  return (
    <div
      className={`app-shell relative flex min-h-dvh flex-col text-primary-ink ${className}`}
    >
      <div className="app-fluid-background" aria-hidden="true" />
      <div className="relative z-[1] flex min-h-dvh flex-col">{children}</div>
    </div>
  );
}
