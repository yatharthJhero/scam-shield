"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef } from "react";
import { useLanguage } from "@/lib/i18n";

export function Header() {
  const { t, lang, setLang } = useLanguage();
  const path = usePathname();
  const nav = useRef<HTMLElement>(null);
  const other = lang === "en" ? "hi" : "en";
  const links: [string, string][] = [
    ["/", t.nav.check],
    ["/job-check", t.nav.job],
    ["/learn", t.nav.learn],
    ["/insights", t.nav.insights],
    ["/about", t.nav.about],
  ];

  // On a phone the menu is wider than the screen: bring the current page into view.
  useEffect(() => {
    const current = nav.current?.querySelector<HTMLElement>("[aria-current=page]");
    if (nav.current && current) nav.current.scrollLeft = current.offsetLeft - nav.current.offsetLeft - 16;
  }, [path, lang]);

  return (
    <header className="bg-ink text-white">
      <div className="mx-auto flex max-w-5xl flex-wrap items-center gap-x-2 gap-y-1 px-4 pt-3 sm:gap-x-4">
        <Link href="/" className="mr-auto py-1 text-xl font-bold tracking-tight focus-visible:outline-marker">
          {/* The highlighted word is the product idea: we mark the words that matter. */}
          Scam <span className="rounded-sm bg-marker px-1 text-ink">Shield</span>
        </Link>
        {/* One button that names the other language, so it fits beside the help link on a phone. */}
        <button
          type="button"
          lang={other}
          onClick={() => setLang(other)}
          className="min-h-11 cursor-pointer rounded-md border border-white/60 px-3 font-semibold hover:bg-white/10 focus-visible:outline-marker"
        >
          {other === "hi" ? "हिंदी" : "English"}
        </button>
        <Link
          href="/help-now"
          aria-current={path === "/help-now" ? "page" : undefined}
          className="inline-flex min-h-11 items-center rounded-md bg-marker px-3 font-bold text-ink focus-visible:outline-white"
        >
          {t.nav.help}
        </Link>
        <nav ref={nav} aria-label={t.menu} className="-mx-4 w-screen max-w-[calc(100%+2rem)] overflow-x-auto px-2">
          <ul className="flex whitespace-nowrap">
            {links.map(([href, label]) => (
              <li key={href}>
                <Link
                  href={href}
                  aria-current={path === href ? "page" : undefined}
                  className="inline-flex min-h-11 items-center border-b-4 border-transparent px-2 pt-1 focus-visible:-outline-offset-4 focus-visible:outline-marker aria-[current=page]:border-marker aria-[current=page]:font-bold"
                >
                  {label}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
      </div>
    </header>
  );
}
