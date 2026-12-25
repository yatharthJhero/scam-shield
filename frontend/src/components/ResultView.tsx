"use client";

import { useLanguage } from "@/lib/i18n";
import type { Analysis, Reason, UpiInfo, UrlInfo } from "@/lib/types";
import { Feedback } from "./Feedback";
import { HighlightedMessage } from "./HighlightedMessage";
import { RiskBanner } from "./RiskBanner";

const severityDots = { strong: 3, medium: 2, weak: 1 };

function ReasonItem({ reason, number }: { reason: Reason; number: number }) {
  const { t } = useLanguage();
  return (
    <li id={`reason-${number}`} className="flex gap-3 border-t border-line py-4 first:border-t-0 target:bg-marker-soft">
      <span aria-hidden="true" className="grid size-7 shrink-0 place-items-center rounded-full bg-ink font-bold text-white">
        {number}
      </span>
      <div>
        <h4 className="text-lg leading-snug font-bold">{reason.title}</h4>
        <p className="mt-1">{reason.explanation}</p>
        <p className="mt-1 flex items-center gap-2 text-base text-muted">
          <span aria-hidden="true" className="flex gap-1">
            {[1, 2, 3].map((dot) => (
              <span key={dot} className={`size-2.5 rounded-full border border-ink ${dot <= severityDots[reason.severity] ? "bg-ink" : ""}`} />
            ))}
          </span>
          {t.result.severity[reason.severity]}
        </p>
      </div>
    </li>
  );
}

function Row({ name, children }: { name: string; children: React.ReactNode }) {
  return (
    <div className="border-t border-line py-2 sm:grid sm:grid-cols-[14rem_1fr] sm:gap-4">
      <dt className="text-muted">{name}</dt>
      <dd className="font-semibold break-all">{children}</dd>
    </div>
  );
}

function LinkDetails({ url, flagged }: { url: UrlInfo; flagged: boolean }) {
  const { t } = useLanguage();
  const about = url.destination_hidden ? t.result.hidden : url.known_site ? t.result.knownSite : flagged ? null : t.result.unknownSite;
  return (
    <div className="mt-3">
      {/* Shown as text on purpose. A checked link must never become clickable. */}
      <p className="break-all text-muted">{url.url}</p>
      <dl className="mt-1">
        <Row name={t.result.realSite}>{url.registered_domain || t.result.missing}</Row>
      </dl>
      {about && <p>{about}</p>}
    </div>
  );
}

function PaymentDetails({ upi }: { upi: UpiInfo }) {
  const { t } = useLanguage();
  if (upi.kind === "upi_id") {
    return (
      <dl className="mt-3">
        <Row name={t.result.payTo}>{upi.payee_address}</Row>
      </dl>
    );
  }
  const problems = upi.problems.map((p) =>
    p.startsWith("repeated_") ? t.result.problems.repeated : t.result.problems[p as keyof typeof t.result.problems],
  );
  return (
    <div className="mt-3 space-y-3">
      <p className="border-l-4 border-ink pl-3 text-lg font-bold">{t.result.upiPays}</p>
      <dl>
        <Row name={t.result.payTo}>{upi.payee_address ?? t.result.missing}</Row>
        <Row name={t.result.name}>{upi.payee_name ?? t.result.missing}</Row>
        <Row name={t.result.amount}>{upi.amount ? `${upi.currency && upi.currency !== "INR" ? upi.currency : "₹"} ${upi.amount}` : t.result.amountOpen}</Row>
        {upi.note && <Row name={t.result.note}>{upi.note}</Row>}
      </dl>
      {problems.length > 0 && (
        <ul className="list-disc pl-5">
          {[...new Set(problems)].map((p) => (
            <li key={p}>{p}</li>
          ))}
        </ul>
      )}
      <p>
        {t.result.upiName} {t.result.upiValid}
      </p>
    </div>
  );
}

export function ResultView({ result, text, onReset }: { result: Analysis; text: string; onReset: () => void }) {
  const { t } = useLanguage();
  const { urls, upi } = result.extracted;
  const warned = result.risk_level === "high" || result.risk_level === "suspicious";
  const heading = "text-xl font-bold sm:text-2xl";

  return (
    <div className="space-y-8">
      <RiskBanner level={result.risk_level} label={t.result.levels[result.risk_level]} summary={result.summary} />

      <section aria-labelledby="do-now">
        <h3 id="do-now" className={heading}>
          {t.result.doNow}
        </h3>
        <ol className="mt-3 list-decimal space-y-2 pl-6 text-lg marker:font-bold">
          {result.next_steps.map((step) => (
            <li key={step}>{step}</li>
          ))}
        </ol>
      </section>

      <section aria-labelledby="why">
        <h3 id="why" className={heading}>
          {warned ? t.result.why : t.result.alsoNoticed}
        </h3>
        {result.reasons.length === 0 ? (
          <p className="mt-2">{t.result.noReasons}</p>
        ) : (
          <div className="mt-3 grid gap-6 lg:grid-cols-2">
            <div className="lg:sticky lg:top-4 lg:self-start">
              <p className="mb-2 text-muted">
                <span className="font-bold text-ink">{t.result.yourMessage}.</span> {t.result.markerHint}
              </p>
              <HighlightedMessage text={text} reasons={result.reasons} label={t.result.yourMessage} />
            </div>
            <ol className="card px-4 sm:px-6">
              {result.reasons.map((reason, index) => (
                <ReasonItem key={reason.id} reason={reason} number={index + 1} />
              ))}
            </ol>
          </div>
        )}
      </section>

      {urls.length > 0 && (
        <section aria-labelledby="links" className="card p-4 sm:p-6">
          <h3 id="links" className="text-xl font-bold">
            {t.result.links}
          </h3>
          {urls.map((url) => (
            <LinkDetails key={url.url} url={url} flagged={result.reasons.some((r) => r.id.startsWith("url_"))} />
          ))}
        </section>
      )}
      {upi.length > 0 && (
        <section aria-labelledby="payment" className="card p-4 sm:p-6">
          <h3 id="payment" className="text-xl font-bold">
            {t.result.upi}
          </h3>
          {upi.map((item, index) => (
            <PaymentDetails key={index} upi={item} />
          ))}
        </section>
      )}

      {result.risk_level !== "not_enough_info" && <Feedback analysisId={result.analysis_id} message={text} />}

      <section aria-labelledby="limits" className="text-muted">
        <h3 id="limits" className="font-bold text-ink">
          {t.result.limits}
        </h3>
        <p>{result.limitations}</p>
      </section>

      <button type="button" className="button button-quiet" onClick={onReset}>
        {t.result.another}
      </button>
    </div>
  );
}
