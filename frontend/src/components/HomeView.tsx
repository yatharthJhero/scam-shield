"use client";

import { useLanguage } from "@/lib/i18n";
import { Checker } from "./Checker";
import { PageTitle } from "./PageTitle";

export function HomeView() {
  const { t } = useLanguage();
  return (
    <>
      <PageTitle title={t.home.title} intro={t.home.intro} />
      <Checker />
    </>
  );
}
