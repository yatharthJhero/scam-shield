import type { Reason } from "./types";

export interface Segment {
  text: string;
  /** Numbers of the reasons (starting at 1) that point at this piece of text. */
  reasons: number[];
  /** Reasons whose highlight ends here, where the small number is shown. */
  endsHere: number[];
}

/**
 * Cut a message into plain and highlighted pieces. Highlights may overlap.
 *
 * The API counts Unicode characters, but JavaScript counts an emoji as two units, so
 * the text is split with Array.from. Without this, every highlight after an emoji
 * would be shifted.
 */
export function toSegments(text: string, reasons: Reason[]): Segment[] {
  const characters = Array.from(text);
  const spans = reasons.flatMap((reason, index) =>
    reason.start !== null && reason.end !== null && reason.end > reason.start
      ? [{ number: index + 1, start: reason.start, end: Math.min(reason.end, characters.length) }]
      : [],
  );
  const cuts = [...new Set([0, characters.length, ...spans.flatMap((s) => [s.start, s.end])])].sort((a, b) => a - b);

  return cuts.slice(0, -1).map((start, i) => {
    const end = cuts[i + 1];
    return {
      text: characters.slice(start, end).join(""),
      reasons: spans.filter((s) => s.start <= start && s.end >= end).map((s) => s.number),
      endsHere: spans.filter((s) => s.end === end && s.start < end).map((s) => s.number),
    };
  });
}
