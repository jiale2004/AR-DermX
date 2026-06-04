import FilmGrainOverlay from "./FilmGrainOverlay.jsx";
import FluidBackground from "./FluidBackground.jsx";

export default function MarketingShell({ children, className = "" }) {
  return (
    <div className={`marketing-shell relative flex min-h-dvh flex-col ${className}`}>
      <FluidBackground />
      <FilmGrainOverlay />
      <div className="relative z-[1] flex min-h-dvh flex-col">{children}</div>
    </div>
  );
}
