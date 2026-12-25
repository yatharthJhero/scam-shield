"use client";

import { useLanguage } from "@/lib/i18n";

export const REPOSITORY = "https://github.com/yatharthJhero/scam-shield";

export function Footer() {
  const { t } = useLanguage();
  return (
    <footer className="border-t border-line bg-paper">
      <div className="mx-auto max-w-5xl space-y-1 px-4 py-6 text-base text-muted">
        <p>{t.footer.privacy}</p>
        <p>{t.footer.note}</p>
        <p>
          <a href={REPOSITORY}>{t.footer.code}</a>
        </p>
      </div>
    </footer>
  );
}
