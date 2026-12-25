import type { Stats } from "./types";

export type Day = Stats["daily"][number];

/** The API leaves out days without checks. Add them back so that the time axis is honest. */
export function fillDays(daily: Day[], today: Date, count = 30): Day[] {
  const known = new Map(daily.map((day) => [day.date, day]));
  return Array.from({ length: count }, (_, index) => {
    const day = new Date(today);
    day.setUTCDate(day.getUTCDate() - (count - 1 - index));
    const date = day.toISOString().slice(0, 10);
    return known.get(date) ?? { date, total: 0, warned: 0 };
  });
}

/** A round number at or above the largest value, for the top of the axis. */
export function niceTop(value: number): number {
  if (value <= 4) return 4;
  const size = 10 ** Math.floor(Math.log10(value));
  return [1, 2, 4, 5, 10].map((step) => step * size).find((top) => top >= value) ?? value;
}
