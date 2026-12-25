"use client";

import { help, RBI_RULES } from "@/content/help";
import { useLanguage } from "@/lib/i18n";
import { PageTitle } from "./PageTitle";

function StepNumber({ value }: { value: number }) {
  return (
    <span aria-hidden="true" className="grid size-9 shrink-0 place-items-center rounded-full bg-ink font-bold text-white">
      {value}
    </span>
  );
}

export function HelpView() {
  const { lang } = useLanguage();
  const h = help[lang];
  return (
    <>
      <PageTitle title={h.title} intro={h.intro} />
      <section className="card border-l-8 border-l-danger p-5 sm:flex sm:items-center sm:justify-between sm:gap-6">
        <div className="flex gap-4">
          <StepNumber value={1} />
          <div>
            <h2 className="text-2xl font-bold">{h.callTitle}</h2>
            <p className="mt-1 max-w-xl">{h.callText}</p>
          </div>
        </div>
        <a href="tel:1930" className="button mt-4 w-full shrink-0 text-xl sm:mt-0 sm:w-auto">
          {h.callButton}
        </a>
      </section>

      <div className="mt-8 grid gap-8 lg:grid-cols-[3fr_2fr]">
        <section className="card self-start p-5 lg:order-2">
          <h2 className="text-xl font-bold">{h.readyTitle}</h2>
          <ul className="mt-2 list-disc space-y-1 pl-5">
            {h.ready.map((item) => <li key={item}>{item}</li>)}
          </ul>
        </section>
        <ol className="space-y-5" start={2}>
          {h.steps.map((step, index) => (
            <li key={step.title} className="flex gap-4">
              <StepNumber value={index + 2} />
              <div>
                <h2 className="text-xl font-bold">{step.title}</h2>
                <p>{step.text}</p>
                {step.link && (
                  <p className="mt-1">
                    <a href={step.link.href} target="_blank" rel="noreferrer">{step.link.label}</a>
                  </p>
                )}
              </div>
            </li>
          ))}
        </ol>
      </div>

      <p className="mt-8 max-w-3xl rounded-card bg-calm-soft p-4 text-lg">{h.blame}</p>

      <h2 className="mt-10 mb-3 text-2xl font-bold">{h.otherTitle}</h2>
      <div className="space-y-2">
        {h.other.map((item) => (
          <details key={item.title} className="card">
            <summary className="min-h-12 cursor-pointer px-4 py-3 text-lg font-semibold">{item.title}</summary>
            <ol className="list-decimal space-y-1 px-4 pb-4 pl-10">
              {item.steps.map((step) => <li key={step}>{step}</li>)}
            </ol>
            {item.link && (
              <p className="px-4 pb-4 pl-10">
                <a href={item.link.href} target="_blank" rel="noreferrer">{item.link.label}</a>
              </p>
            )}
          </details>
        ))}
      </div>

      <div className="mt-10 grid gap-8 md:grid-cols-2">
        <section>
          <h2 className="mb-2 text-2xl font-bold">{h.rightsTitle}</h2>
          <ul className="list-disc space-y-2 pl-5">
            {h.rights.map((item) => <li key={item}>{item}</li>)}
          </ul>
          <p className="mt-2">
            <a href={RBI_RULES} target="_blank" rel="noreferrer">{h.rightsLink}</a>
          </p>
        </section>
        <section>
          <h2 className="mb-2 text-2xl font-bold">{h.againTitle}</h2>
          <p>{h.again}</p>
        </section>
      </div>
    </>
  );
}
