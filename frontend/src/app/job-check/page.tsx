import type { Metadata } from "next";
import { JobChecker } from "@/components/JobChecker";

export const metadata: Metadata = {
  title: "Check a job or internship offer",
  description: "See whether a job or internship offer has the signs of a scam, such as fees, free email addresses or no interview.",
};

export default function JobCheckPage() {
  return <JobChecker />;
}
