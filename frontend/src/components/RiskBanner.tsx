import type { RiskLevel } from "@/lib/types";

const look: Record<RiskLevel, { box: string; icon: React.ReactNode }> = {
  high: {
    box: "border-danger bg-danger-soft text-danger",
    // An octagon, like a stop sign.
    icon: <path d="M9 2h10l7 7v10l-7 7H9l-7-7V9zM14 8v8M14 19.5v.5" />,
  },
  suspicious: {
    box: "border-caution bg-caution-soft text-caution",
    icon: <path d="M14 3 26 25H2zM14 11v7M14 21v.5" />,
  },
  // Not green and not a tick: finding nothing does not mean the message is honest.
  no_strong_signs: {
    box: "border-calm bg-calm-soft text-calm",
    icon: <path d="M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM18.5 18.5 26 26M8 12h8" />,
  },
  not_enough_info: {
    box: "border-calm bg-calm-soft text-calm",
    icon: <path d="M14 2a12 12 0 1 0 0 24 12 12 0 0 0 0-24zM10.5 11a3.5 3.5 0 1 1 5 3.2c-1 .5-1.5 1.1-1.5 2.3M14 20v.5" />,
  },
};

export function RiskBanner({ level, label, summary }: { level: RiskLevel; label: string; summary: string }) {
  const { box, icon } = look[level];
  return (
    <div className={`flex gap-4 rounded-card border-2 p-4 sm:p-6 ${box}`} data-level={level}>
      <svg viewBox="0 0 28 28" aria-hidden="true" className="mt-0.5 size-9 shrink-0 fill-none stroke-current stroke-[2.4] sm:size-11" strokeLinecap="round" strokeLinejoin="round">
        {icon}
      </svg>
      <div>
        <p className="text-2xl font-bold sm:text-3xl">{label}</p>
        <p className="mt-1 text-lg leading-snug text-ink">{summary}</p>
      </div>
    </div>
  );
}
