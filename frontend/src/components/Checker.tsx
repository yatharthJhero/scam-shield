"use client";

import { useRef, useState } from "react";
import { samples } from "@/content/samples";
import { analyze } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";
import { ImageError, readQr, readText, type ImageProblem } from "@/lib/image";
import type { InputType } from "@/lib/types";
import { useCheck } from "@/lib/useCheck";
import { ImagePicker } from "./ImagePicker";
import { ResultArea } from "./ResultArea";

export const MAX_LENGTH = 5000; // the same limit as MAX_TEXT_LENGTH in the backend
const TABS: InputType[] = ["message", "link", "qr", "screenshot"];
const EMPTY: Record<InputType, string> = { message: "", link: "", qr: "", screenshot: "" };

export function Checker() {
  const { t, lang } = useLanguage();
  const { check, run, reset } = useCheck();
  const [tab, setTab] = useState<InputType>("message");
  const [texts, setTexts] = useState(EMPTY);
  const [problem, setProblem] = useState<ImageProblem | "empty" | null>(null);
  const [reading, setReading] = useState<number | null>(null);
  const tabRefs = useRef<Partial<Record<InputType, HTMLButtonElement | null>>>({});
  const box = useRef<HTMLDivElement>(null);

  const text = texts[tab];
  const length = Array.from(text).length;
  const hasImage = tab === "qr" || tab === "screenshot";
  const busy = check.status === "loading" || reading !== null;

  const setText = (value: string, type: InputType = tab) => setTexts((old) => ({ ...old, [type]: value }));

  function openTab(next: InputType) {
    setTab(next);
    setProblem(null);
    reset();
  }

  function onTabKey(event: React.KeyboardEvent) {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
    const next =
      event.key === "Home" ? TABS[0] : event.key === "End" ? TABS.at(-1)! : step ? TABS[(TABS.indexOf(tab) + step + TABS.length) % TABS.length] : null;
    if (!next) return;
    event.preventDefault();
    openTab(next);
    tabRefs.current[next]?.focus();
  }

  function submit(value = text, type = tab) {
    if (!value.trim()) {
      setProblem("empty");
      return;
    }
    setProblem(null);
    void run((language) => analyze(value, type, language), value);
  }

  async function pickImage(file: File) {
    reset();
    setProblem(null);
    setText("");
    setReading(0);
    try {
      if (tab === "qr") {
        const content = await readQr(file);
        setText(content);
        submit(content, "qr");
      } else {
        // Reading words is never perfect, so the user corrects them before the check.
        setText(await readText(file, setReading));
      }
    } catch (error) {
      setProblem(error instanceof ImageError ? error.problem : "unreadable");
    } finally {
      setReading(null);
    }
  }

  function trySample(index: number) {
    const sample = samples[index];
    setTab(sample.type);
    setText(sample.text, sample.type);
    submit(sample.text, sample.type);
  }

  function startAgain() {
    reset();
    setTexts(EMPTY);
    setProblem(null);
    box.current?.scrollIntoView({ block: "start" });
    tabRefs.current[tab]?.focus({ preventScroll: true });
  }

  const labels = {
    message: t.checker.messageLabel,
    link: t.checker.linkLabel,
    qr: t.checker.qrFound,
    screenshot: t.checker.shotEdit,
  };
  const problemText = problem === "empty" ? t.checker.empty : problem ? t.errors[problem] : null;
  const showText = !hasImage || text !== "";

  return (
    <div>
      <div className="grid items-start gap-6 lg:grid-cols-[1fr_19rem]">
        <div ref={box} className="card scroll-mt-4 overflow-hidden">
          <div role="tablist" aria-label={t.tabs.label} onKeyDown={onTabKey} className="grid grid-cols-4 border-b border-line bg-ground">
            {TABS.map((name) => (
              <button
                key={name}
                ref={(element) => {
                  tabRefs.current[name] = element;
                }}
                type="button"
                role="tab"
                id={`tab-${name}`}
                aria-selected={tab === name}
                aria-controls="check-panel"
                tabIndex={tab === name ? 0 : -1}
                onClick={() => openTab(name)}
                className="min-h-13 cursor-pointer border-b-4 border-transparent px-1 text-[0.95rem] leading-tight -outline-offset-4 hover:bg-calm-soft aria-selected:border-ink aria-selected:bg-paper aria-selected:font-bold sm:text-[1.0625rem]"
              >
                {t.tabs[name]}
              </button>
            ))}
          </div>

          <form
            id="check-panel"
            role="tabpanel"
            aria-labelledby={`tab-${tab}`}
            className="space-y-4 p-4 sm:p-6"
            onSubmit={(event) => {
              event.preventDefault();
              submit();
            }}
          >
            {hasImage && (
              <ImagePicker
                key={tab}
                label={tab === "qr" ? t.checker.qrLabel : t.checker.shotLabel}
                hint={tab === "qr" ? t.checker.qrHint : t.checker.shotHint}
                button={text ? t.checker.chooseOther : t.checker.choose}
                busy={busy}
                onPick={pickImage}
              />
            )}
            {reading !== null && tab === "screenshot" && (
              <div role="status">
                <p>{t.checker.shotReading}…</p>
                <progress className="mt-1 h-3 w-full accent-ink" value={reading || undefined} max={1} aria-label={t.checker.shotReading} />
              </div>
            )}

            {showText && (
              <div>
                <label htmlFor="check-text" className="font-semibold">
                  {labels[tab]}
                </label>
                {tab === "link" ? (
                  <input
                    id="check-text"
                    type="text"
                    inputMode="url"
                    autoCapitalize="none"
                    autoCorrect="off"
                    spellCheck={false}
                    className="field mt-1.5"
                    value={text}
                    placeholder={t.checker.linkPlaceholder}
                    aria-describedby="check-note"
                    aria-invalid={problem === "empty"}
                    onChange={(event) => setText(event.target.value)}
                  />
                ) : (
                  <textarea
                    id="check-text"
                    rows={tab === "qr" ? 3 : 7}
                    className="field mt-1.5 block resize-y"
                    value={text}
                    readOnly={tab === "qr"}
                    placeholder={t.checker.messagePlaceholder}
                    aria-describedby="check-note"
                    aria-invalid={problem === "empty"}
                    onChange={(event) => setText(event.target.value)}
                  />
                )}
                <p id="check-note" className={length > MAX_LENGTH ? "text-danger" : "text-base text-muted"}>
                  {length > MAX_LENGTH
                    ? t.checker.tooLong(length - MAX_LENGTH)
                    : length > MAX_LENGTH - 500
                      ? t.checker.left(MAX_LENGTH - length)
                      : tab === "link"
                        ? t.checker.linkHint
                        : t.footer.privacy}
                </p>
              </div>
            )}
            {problemText && (
              <p role="alert" className="font-semibold text-danger">
                {problemText}
              </p>
            )}
            {showText && (
              <div className="flex flex-wrap gap-3">
                <button type="submit" className="button max-sm:grow" disabled={busy || length > MAX_LENGTH}>
                  {t.checker.submit}
                </button>
                {text && (
                  <button type="button" className="button button-quiet" onClick={startAgain}>
                    {t.checker.clear}
                  </button>
                )}
              </div>
            )}
          </form>
        </div>

        <aside aria-labelledby="samples-title">
          <h2 id="samples-title" className="font-bold">
            {t.samples.title}
          </h2>
          <ul className="mt-2 border-t border-line">
            {samples.map((sample, index) => (
              <li key={sample.label.en} className="border-b border-line">
                <button
                  type="button"
                  disabled={busy}
                  onClick={() => trySample(index)}
                  className="min-h-12 w-full cursor-pointer py-2 text-left text-link underline decoration-1 underline-offset-4 hover:decoration-2 disabled:text-muted"
                >
                  {sample.label[lang]}
                </button>
              </li>
            ))}
          </ul>
          <p className="mt-2 text-base text-muted">{t.samples.note}</p>
        </aside>
      </div>

      <ResultArea check={check} onReset={startAgain} />
    </div>
  );
}
