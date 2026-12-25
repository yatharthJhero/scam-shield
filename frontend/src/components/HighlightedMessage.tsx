import { toSegments } from "@/lib/highlight";
import type { Reason } from "@/lib/types";

/** React inserts the message as plain text, so HTML inside it is shown and never run. */
export function HighlightedMessage({ text, reasons, label }: { text: string; reasons: Reason[]; label: string }) {
  return (
    <blockquote
      aria-label={label}
      className="max-h-96 overflow-y-auto rounded-card rounded-tl-none border border-line bg-paper p-4 leading-loose break-words whitespace-pre-wrap"
      tabIndex={0}
    >
      {toSegments(text, reasons).map((segment, index) =>
        segment.reasons.length === 0 ? (
          <span key={index}>{segment.text}</span>
        ) : (
          <mark key={index} className="bg-marker box-decoration-clone py-0.5 text-ink">
            {segment.text}
            {segment.endsHere.map((number) => (
              <a
                key={number}
                href={`#reason-${number}`}
                className="mx-0.5 inline-grid min-w-6 place-items-center rounded-full bg-ink px-1 align-text-top text-sm leading-6 font-bold text-white"
              >
                {number}
              </a>
            ))}
          </mark>
        ),
      )}
    </blockquote>
  );
}
