"use client";

import { useState } from "react";
import { ApiError, sendFeedback, type Problem } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";

type Verdict = "correct" | "incorrect";

export function Feedback({ analysisId, message }: { analysisId: string; message: string }) {
  const { t } = useLanguage();
  const [verdict, setVerdict] = useState<Verdict | null>(null);
  const [share, setShare] = useState(false);
  const [sending, setSending] = useState(false);
  const [problem, setProblem] = useState<Problem | null>(null);
  const [saved, setSaved] = useState<{ stored: string | null } | null>(null);

  async function send() {
    if (!verdict) return;
    setSending(true);
    setProblem(null);
    try {
      const answer = await sendFeedback(analysisId, verdict, share ? message : undefined);
      setSaved({ stored: answer.stored_text });
    } catch (error) {
      setProblem(error instanceof ApiError ? error.problem : "server");
    } finally {
      setSending(false);
    }
  }

  return (
    <section aria-labelledby="feedback-title" className="card p-4 sm:p-6">
      <h3 id="feedback-title" className="text-xl font-bold">
        {t.feedback.title}
      </h3>
      <div aria-live="polite">
        {saved && (
          <div className="mt-2">
            <p>{t.feedback.thanks}</p>
            {saved.stored && (
              <>
                <p className="mt-2 text-muted">{t.feedback.stored}</p>
                <p className="mt-1 rounded border border-line bg-ground p-3 break-words whitespace-pre-wrap">{saved.stored}</p>
              </>
            )}
          </div>
        )}
      </div>
      {!saved && (
        <>
          <div className="mt-3 flex gap-3" role="group" aria-labelledby="feedback-title">
            {(["correct", "incorrect"] as const).map((value) => (
              <button
                key={value}
                type="button"
                aria-pressed={verdict === value}
                onClick={() => setVerdict(value)}
                className="button button-quiet min-w-24 aria-pressed:bg-ink aria-pressed:text-white"
              >
                {value === "correct" ? t.feedback.yes : t.feedback.no}
              </button>
            ))}
          </div>
          {verdict && (
            <div className="mt-4 space-y-3">
              <label className="flex cursor-pointer gap-3">
                <input type="checkbox" checked={share} onChange={(e) => setShare(e.target.checked)} className="mt-1 size-5 shrink-0 accent-ink" />
                <span>
                  {t.feedback.share}
                  <span className="block text-base text-muted">{t.feedback.shareNote}</span>
                </span>
              </label>
              <button type="button" className="button" onClick={send} disabled={sending}>
                {t.feedback.send}
              </button>
            </div>
          )}
          {problem && (
            <p role="alert" className="mt-3 text-danger">
              {t.errors[problem]}
            </p>
          )}
        </>
      )}
    </section>
  );
}
