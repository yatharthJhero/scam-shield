import { expect, it } from "vitest";
import { fillDays, niceTop } from "@/lib/days";

it("shows days without checks as zero, ending today", () => {
  const days = fillDays([{ date: "2027-01-01", total: 5, warned: 2 }], new Date("2027-01-02T03:00:00Z"), 4);
  expect(days.map((d) => [d.date, d.total])).toEqual([["2026-12-30", 0], ["2026-12-31", 0], ["2027-01-01", 5], ["2027-01-02", 0]]);
});

it.each([[0, 4], [3, 4], [7, 10], [18, 20], [41, 50], [130, 200]])("rounds the axis for %i up to %i", (value, top) => {
  expect(niceTop(value)).toBe(top);
});
