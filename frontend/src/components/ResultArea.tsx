"use client";

import { useEffect, useRef } from "react";
import { useLanguage } from "@/lib/i18n";
import type { CheckState } from "@/lib/useCheck";
import { ResultView } from "./ResultView";

/** Shows what is happening to a check: waiting, waking the server, a problem, or the result. */
export function ResultArea({ check, onReset }: { check: CheckState; onReset: () => void }) {
  const { t } = useLanguage();
  const heading = useRef<HTMLHeadingElement>(null);
  const resultId = check.status === "done" ? check.result.analysis_id : null;

  // Move keyboard and screen-reader users to the answer, which appears below the form.
  useEffect(() => {
    if (resultId) heading.current?.focus();
  }, [resultId]);

  return (
    <>
      <div role="status" className="mt-4">
        {check.status === "loading" && (
          <div className="card flex items-start gap-3 p-4">
            <span aria-hidden="true" className="mt-1 size-5 shrink-0 animate-spin rounded-full border-3 border-line border-t-ink" />
            <p>{check.waking ? t.checker.waking : `${t.checker.checking}…`}</p>
          </div>
        )}
      </div>
      {check.status === "error" && (
        <div role="alert" className="mt-4 rounded-card border-2 border-caution bg-caution-soft p-4">
          <p className="font-semibold">{t.errors[check.problem]}</p>
          <p className="mt-1">{t.errors.urgent}</p>
        </div>
      )}
      {check.status === "done" && (
        <section className="mt-10">
          <h2 ref={heading} tabIndex={-1} className="mb-3 scroll-mt-4 text-xl font-bold outline-none">
            {t.result.heading}
          </h2>
          <ResultView key={check.result.analysis_id} result={check.result} text={check.text} onReset={onReset} />
        </section>
      )}
    </>
  );
}
