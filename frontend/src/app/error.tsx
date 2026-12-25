"use client";

import { PageTitle } from "@/components/PageTitle";
import { useLanguage } from "@/lib/i18n";

export default function ErrorPage({ reset }: { error: Error; reset: () => void }) {
  const { t } = useLanguage();
  return (
    <div role="alert">
      <PageTitle title={t.crash.title} intro={t.crash.text} />
      <button type="button" className="button" onClick={reset}>
        {t.errors.retry}
      </button>
    </div>
  );
}
