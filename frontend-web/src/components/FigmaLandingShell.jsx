/**
 * Flat clinical shell for Figma frame 01 Home / Landing (#F0F4F8, gray washes).
 */
export default function FigmaLandingShell({ children }) {
  return (
    <div className="marketing-landing-shell relative flex min-h-dvh flex-col text-primary-ink">
      <div className="marketing-landing-wash" aria-hidden="true" />
      <div className="relative z-[1] flex min-h-dvh flex-col">{children}</div>
    </div>
  );
}
