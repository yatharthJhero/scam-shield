import type { Metadata } from "next";
import { InsightsView } from "@/components/InsightsView";

export const metadata: Metadata = {
  title: "What people are checking",
  description: "Anonymous totals of the checks made on Scam Shield.",
};

export default function Page() {
  return <InsightsView />;
}
