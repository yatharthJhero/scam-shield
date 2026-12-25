import { describe, expect, it } from "vitest";
import { toSegments } from "@/lib/highlight";
import type { Reason } from "@/lib/types";

const reason = (start: number | null, end: number | null): Reason => ({
  id: "x", title: "", explanation: "", severity: "weak", start, end,
});
const marked = (text: string, reasons: Reason[]) => toSegments(text, reasons).filter((s) => s.reasons.length).map((s) => s.text);

describe("toSegments", () => {
  it("keeps the whole text when nothing is highlighted", () => {
    expect(toSegments("hello", [reason(null, null)])).toEqual([{ text: "hello", reasons: [], endsHere: [] }]);
  });

  it("is not shifted by emoji, which JavaScript counts as two units", () => {
    expect(marked("😀😡 share OTP", [reason(3, 12)])).toEqual(["share OTP"]);
  });

  it("handles overlapping highlights", () => {
    const segments = toSegments("abcdef", [reason(0, 4), reason(2, 6)]);
    expect(segments.map((s) => [s.text, s.reasons, s.endsHere])).toEqual([
      ["ab", [1], []],
      ["cd", [1, 2], [1]],
      ["ef", [2], [2]],
    ]);
  });

  it("never loses or repeats a character", () => {
    const text = "नमस्ते 👨‍👩‍👧 <b>x</b>";
    expect(toSegments(text, [reason(2, 9), reason(0, 99)]).map((s) => s.text).join("")).toBe(text);
  });
});
