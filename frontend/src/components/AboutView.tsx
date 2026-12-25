"use client";

import { about } from "@/content/about";
import { useLanguage } from "@/lib/i18n";
import { REPOSITORY } from "./Footer";
import { PageTitle } from "./PageTitle";

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="mt-10 max-w-3xl">
      <h2 className="mb-3 text-2xl font-bold">{title}</h2>
      {children}
    </section>
  );
}

const List = ({ items }: { items: string[] }) => (
  <ul className="list-disc space-y-2 pl-5">{items.map((item) => <li key={item}>{item}</li>)}</ul>
);

export function AboutView() {
  const { lang } = useLanguage();
  const a = about[lang];
  return (
    <>
      <PageTitle title={a.title} intro={a.intro} />
      <Section title={a.stepsTitle}>
        <ol className="space-y-4 border-l-4 border-marker pl-5">
          {a.steps.map((step) => (
            <li key={step.title}>
              <h3 className="text-lg font-bold">{step.title}</h3>
              <p>{step.text}</p>
            </li>
          ))}
        </ol>
      </Section>
      <Section title={a.privacyTitle}>
        <List items={a.privacy} />
      </Section>
      <Section title={a.accuracyTitle}>
        <p>{a.accuracyIntro}</p>
        <dl className="card my-4 divide-y divide-line">
          {a.accuracy.map((row) => (
            <div key={row.value} className="px-4 py-3 sm:grid sm:grid-cols-[11rem_1fr] sm:gap-4">
              <dt className="text-lg font-bold">{row.value}</dt>
              <dd>{row.text}</dd>
            </div>
          ))}
        </dl>
        <p className="text-muted">{a.accuracyNote}</p>
      </Section>
      <Section title={a.limitsTitle}>
        <List items={a.limits} />
      </Section>
      <Section title={a.whoTitle}>
        <p>{a.who}</p>
        <p className="mt-2">
          <a href={REPOSITORY}>{a.code}</a>
        </p>
      </Section>
    </>
  );
}
