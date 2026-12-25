"use client";

import { useLanguage } from "@/lib/i18n";

export function SkipLink() {
  const { t } = useLanguage();
  return (
    <a href="#main" className="button sr-only focus:not-sr-only focus:absolute focus:left-3 focus:top-3 focus:z-10">
      {t.skip}
    </a>
  );
}
