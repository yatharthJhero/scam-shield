import type { Metadata } from "next";
import { LearnView } from "@/components/LearnView";

export const metadata: Metadata = {
  title: "Learn the signs of a scam",
  description: "How common scams in India work, with made-up examples and the signs to notice.",
};

export default function Page() {
  return <LearnView />;
}
