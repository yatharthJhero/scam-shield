"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, wakeServer, type Problem } from "./api";
import { useLanguage } from "./i18n";
import type { Analysis, Lang } from "./types";

export type CheckState =
  | { status: "idle" }
  | { status: "loading"; waking: boolean }
  | { status: "error"; problem: Problem }
  | { status: "done"; result: Analysis; text: string };

type Send = (lang: Lang) => Promise<Analysis>;

const WAKING_AFTER_MS = 4000;

/** Runs a check and keeps its state. The newest request wins if several overlap. */
export function useCheck() {
  const { lang } = useLanguage();
  const [check, setCheck] = useState<CheckState>({ status: "idle" });
  const latest = useRef(0);
  const last = useRef<{ send: Send; text: string; lang: Lang } | null>(null);

  useEffect(wakeServer, []);

  const run = useCallback(
    async (send: Send, text: string, quiet = false) => {
      const id = ++latest.current;
      last.current = { send, text, lang };
      if (!quiet) setCheck({ status: "loading", waking: false });
      const timer = setTimeout(() => {
        if (id === latest.current && !quiet) setCheck({ status: "loading", waking: true });
      }, WAKING_AFTER_MS);
      try {
        const result = await send(lang);
        if (id === latest.current) setCheck({ status: "done", result, text });
      } catch (error) {
        if (id === latest.current) setCheck({ status: "error", problem: error instanceof ApiError ? error.problem : "server" });
      } finally {
        clearTimeout(timer);
      }
    },
    [lang],
  );

  // Explanations come from the server, so ask again when the language changes.
  useEffect(() => {
    const previous = last.current;
    if (previous && previous.lang !== lang) void run(previous.send, previous.text, true);
  }, [lang, run]);

  const reset = useCallback(() => {
    latest.current++;
    last.current = null;
    setCheck({ status: "idle" });
  }, []);

  return { check, run, reset };
}
