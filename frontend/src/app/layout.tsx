import type { Metadata, Viewport } from "next";
import { Mukta } from "next/font/google";
import { Footer } from "@/components/Footer";
import { Header } from "@/components/Header";
import { SkipLink } from "@/components/SkipLink";
import { strings } from "@/content/strings";
import { LanguageProvider } from "@/lib/i18n";
import "./globals.css";

// Mukta was drawn for Devanagari and Latin together, so Hindi and English match.
// "subsets" only decides what is loaded first. The browser fetches the Hindi files when Hindi
// text appears, which saves English readers about 130 KB before the first text.
const mukta = Mukta({
  subsets: ["latin"],
  weight: ["400", "600", "700"],
  variable: "--font-mukta",
  display: "swap",
});

export const metadata: Metadata = {
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000"),
  title: { default: strings.en.home.metaTitle, template: "%s | Scam Shield" },
  description: "Paste a message, link, QR code or screenshot and see which words are warning signs, why, and what to do next. In English and Hindi.",
  openGraph: { siteName: "Scam Shield", type: "website" },
};

export const viewport: Viewport = { themeColor: "#16213a" };

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={mukta.variable}>
      <body className="flex min-h-dvh flex-col font-sans antialiased">
        <LanguageProvider>
          <SkipLink />
          <Header />
          <main id="main" tabIndex={-1} className="mx-auto w-full max-w-5xl flex-1 px-4 py-8 outline-none sm:py-12">
            {children}
          </main>
          <Footer />
        </LanguageProvider>
      </body>
    </html>
  );
}
