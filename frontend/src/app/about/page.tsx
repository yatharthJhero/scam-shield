import type { Metadata } from "next";
import { AboutView } from "@/components/AboutView";

export const metadata: Metadata = {
  title: "How Scam Shield works",
  description: "What is checked, what is stored, how often it is right, and what it cannot do.",
};

export default function Page() {
  return <AboutView />;
}
