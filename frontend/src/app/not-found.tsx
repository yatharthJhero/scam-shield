"use client";

import Link from "next/link";
import { PageTitle } from "@/components/PageTitle";
import { useLanguage } from "@/lib/i18n";

export default function NotFound() {
  const { t } = useLanguage();
  return (
    <>
      <PageTitle title={t.notFound.title} intro={t.notFound.text} />
      <Link href="/" className="button">
        {t.notFound.action}
      </Link>
    </>
  );
}
