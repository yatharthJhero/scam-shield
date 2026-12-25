"use client";

import { useState } from "react";
import { analyzeJob } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";
import { useCheck } from "@/lib/useCheck";
import { MAX_LENGTH } from "./Checker";
import { PageTitle } from "./PageTitle";
import { ResultArea } from "./ResultArea";

const EMPTY = { text: "", company: "", email: "", salary: "", fee: "" };
type FieldName = keyof typeof EMPTY;

const rupees = (value: string): number | undefined => {
  const digits = value.replace(/\D/g, "").slice(0, 8);
  return digits ? Number(digits) : undefined;
};

export function JobChecker() {
  const { t } = useLanguage();
  const { check, run, reset } = useCheck();
  const [form, setForm] = useState(EMPTY);
  const [empty, setEmpty] = useState(false);
  const tooLong = Array.from(form.text).length - MAX_LENGTH;

  const set = (name: FieldName) => (event: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) =>
    setForm((old) => ({ ...old, [name]: event.target.value }));

  function submit(event: React.FormEvent) {
    event.preventDefault();
    setEmpty(!form.text.trim());
    if (!form.text.trim()) return;
    const offer = {
      text: form.text,
      company: form.company.trim() || undefined,
      email: form.email.trim() || undefined,
      monthly_salary: rupees(form.salary),
      fee: rupees(form.fee),
    };
    void run((language) => analyzeJob(offer, language), form.text);
  }

  function startAgain() {
    reset();
    setForm(EMPTY);
    document.getElementById("job-text")?.focus();
  }

  const small = (name: Exclude<FieldName, "text">, props: React.InputHTMLAttributes<HTMLInputElement> = {}, hint?: string) => (
    <div>
      <label htmlFor={`job-${name}`} className="font-semibold">
        {t.job[name]} <span className="font-normal text-muted">({t.job.optional})</span>
      </label>
      <input id={`job-${name}`} className="field mt-1.5" maxLength={200} value={form[name]} onChange={set(name)} aria-describedby={hint ? `job-${name}-hint` : undefined} {...props} />
      {hint && (
        <p id={`job-${name}-hint`} className="text-base text-muted">
          {hint}
        </p>
      )}
    </div>
  );

  return (
    <>
      <PageTitle title={t.job.title} intro={t.job.intro} />
      <div className="grid items-start gap-8 lg:grid-cols-[1fr_19rem]">
        <form onSubmit={submit} className="card space-y-5 p-4 sm:p-6">
          <div>
            <label htmlFor="job-text" className="font-semibold">
              {t.job.text}
            </label>
            <textarea id="job-text" rows={7} className="field mt-1.5 block resize-y" value={form.text} onChange={set("text")} placeholder={t.job.textPlaceholder} aria-invalid={empty} aria-describedby="job-note" />
            <p id="job-note" className={tooLong > 0 ? "text-danger" : "text-base text-muted"}>
              {tooLong > 0 ? t.checker.tooLong(tooLong) : t.footer.privacy}
            </p>
          </div>
          <div className="grid items-start gap-5 sm:grid-cols-2">
            {small("company", { autoComplete: "off" })}
            {small("email", { inputMode: "email", autoCapitalize: "none", autoComplete: "off" })}
            {small("salary", { inputMode: "numeric" })}
            {small("fee", { inputMode: "numeric" }, t.job.feeHint)}
          </div>
          {empty && (
            <p role="alert" className="font-semibold text-danger">
              {t.checker.empty}
            </p>
          )}
          <button type="submit" className="button max-sm:w-full" disabled={check.status === "loading" || tooLong > 0}>
            {t.job.submit}
          </button>
        </form>
        <aside aria-labelledby="before-title">
          <h2 id="before-title" className="text-lg font-bold">
            {t.job.beforeTitle}
          </h2>
          <ul className="mt-2 space-y-3 border-t border-line pt-3">
            {t.job.before.map((item) => (
              <li key={item} className="border-l-4 border-marker pl-3">
                {item}
              </li>
            ))}
          </ul>
        </aside>
      </div>
      <ResultArea check={check} onReset={startAgain} />
    </>
  );
}
