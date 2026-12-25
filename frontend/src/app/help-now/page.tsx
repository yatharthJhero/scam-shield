import type { Metadata } from "next";
import { HelpView } from "@/components/HelpView";

export const metadata: Metadata = {
  title: "Lost money to a scam? What to do now",
  description: "Call 1930, tell your bank and file a complaint. Clear steps in English and Hindi.",
};

export default function Page() {
  return <HelpView />;
}
