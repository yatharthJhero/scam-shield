"use client";

import { useState } from "react";
import { fillDays, niceTop, type Day } from "@/lib/days";
import { useLanguage } from "@/lib/i18n";

/** Horizontal bars with the number written beside each one, so colour carries no meaning. */
export function Bars({ rows, total }: { rows: [string, number][]; total: number }) {
  const largest = Math.max(1, ...rows.map(([, n]) => n));
  return (
    <dl className="space-y-3">
      {rows.map(([label, count]) => (
        <div key={label} className="grid grid-cols-[1fr_auto] gap-x-4">
          <dt>{label}</dt>
          <dd className="font-semibold tabular-nums">
            {count.toLocaleString("en-IN")} <span className="font-normal text-muted">({Math.round((100 * count) / Math.max(1, total))}%)</span>
          </dd>
          <dd aria-hidden="true" className="col-span-2 h-2.5 rounded-r-[4px] bg-link" style={{ width: `${(100 * count) / largest}%`, minWidth: count ? 3 : 0 }} />
        </div>
      ))}
    </dl>
  );
}

const WIDTH = 600;
const HEIGHT = 180;

export function DailyChart({ daily, today }: { daily: Day[]; today: Date }) {
  const { t, lang } = useLanguage();
  const [active, setActive] = useState<number | null>(null);
  const days = fillDays(daily, today);
  const top = niceTop(Math.max(...days.map((d) => d.total)));
  const step = WIDTH / days.length;
  const name = (date: string) =>
    new Date(`${date}T00:00:00Z`).toLocaleDateString(lang === "hi" ? "hi-IN" : "en-IN", { day: "numeric", month: "short", timeZone: "UTC" });
  const shown = active === null ? null : days[active];

  return (
    <div>
      <p className="min-h-7 text-muted" aria-hidden="true">
        {shown && (
          <>
            {name(shown.date)}: <strong className="text-ink">{shown.total}</strong> {t.insights.checks.toLowerCase()}, {shown.warned} {t.insights.warned}
          </>
        )}
      </p>
      <div className="flex gap-2" aria-hidden="true">
        <div className="flex h-[180px] w-6 flex-col justify-between text-right text-sm leading-none text-muted tabular-nums">
          <span>{top}</span>
          <span>{top / 2}</span>
          <span>0</span>
        </div>
        <svg viewBox={`0 0 ${WIDTH} ${HEIGHT}`} preserveAspectRatio="none" className="h-[180px] w-full" onPointerLeave={() => setActive(null)}>
          {[0, 0.5, 1].map((part) => (
            <line key={part} x1="0" x2={WIDTH} y1={HEIGHT * part} y2={HEIGHT * part} stroke="var(--color-line)" strokeWidth="1" vectorEffect="non-scaling-stroke" />
          ))}
          {days.map((day, index) => {
            const height = (day.total / top) * HEIGHT;
            return (
              <g key={day.date} onPointerEnter={() => setActive(index)} onPointerDown={() => setActive(index)}>
                <rect x={index * step} y="0" width={step} height={HEIGHT} fill={active === index ? "var(--color-calm-soft)" : "transparent"} />
                <rect x={index * step + step * 0.15} y={HEIGHT - height} width={step * 0.7} height={height} fill="var(--color-link)" />
              </g>
            );
          })}
        </svg>
      </div>
      <div className="flex justify-between pl-8 text-sm text-muted" aria-hidden="true">
        <span>{name(days[0].date)}</span>
        <span>{name(days[days.length - 1].date)}</span>
      </div>
      <details className="mt-2">
        <summary className="min-h-11 cursor-pointer py-2">{t.insights.table}</summary>
        <table className="w-full text-left tabular-nums">
          <thead>
            <tr className="border-b border-line">
              <th className="py-1">{t.insights.date}</th>
              <th>{t.insights.checks}</th>
              <th>{t.insights.warnedShort}</th>
            </tr>
          </thead>
          <tbody>
            {days.filter((d) => d.total > 0).map((day) => (
              <tr key={day.date} className="border-b border-line">
                <td className="py-1">{name(day.date)}</td>
                <td>{day.total}</td>
                <td>{day.warned}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </div>
  );
}
