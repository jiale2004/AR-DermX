/**
 * @typedef {'red' | 'orange' | 'green'} TriageLevel
 */

const LEVEL_CONFIG = {
  red: {
    label: "Immediate",
    textClass: "text-[#D32F2F]",
    bgClass: "bg-[#D32F2F]/10",
    borderClass: "border-[#D32F2F]/25",
    dotClass: "bg-[#D32F2F]",
  },
  orange: {
    label: "Urgent",
    textClass: "text-[#F57C00]",
    bgClass: "bg-[#F57C00]/10",
    borderClass: "border-[#F57C00]/25",
    dotClass: "bg-[#F57C00]",
  },
  green: {
    label: "Minor",
    textClass: "text-[#388E3C]",
    bgClass: "bg-[#388E3C]/10",
    borderClass: "border-[#388E3C]/25",
    dotClass: "bg-[#388E3C]",
  },
};

/**
 * @param {{ level: TriageLevel, className?: string, showDot?: boolean }} props
 */
export default function TriageStatusBadge({
  level,
  className = "",
  showDot = true,
}) {
  const config = LEVEL_CONFIG[level];

  return (
    <span
      className={
        "inline-flex min-h-7 items-center gap-1.5 rounded-full border px-2.5 py-0.5 " +
        "font-body text-xs font-semibold uppercase tracking-wide " +
        `${config.bgClass} ${config.borderClass} ${config.textClass} ${className}`
      }
    >
      {showDot ? (
        <span
          className={`h-2 w-2 shrink-0 rounded-full ${config.dotClass}`}
          aria-hidden="true"
        />
      ) : null}
      {config.label}
    </span>
  );
}
