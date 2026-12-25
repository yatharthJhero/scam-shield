export type Lang = "en" | "hi";
export type RiskLevel = "high" | "suspicious" | "no_strong_signs" | "not_enough_info";
export type InputType = "message" | "link" | "qr" | "screenshot";

export interface Reason {
  id: string;
  title: string;
  explanation: string;
  severity: "strong" | "medium" | "weak";
  start: number | null;
  end: number | null;
}

export interface UrlInfo {
  url: string;
  host: string;
  registered_domain: string;
  known_site: boolean;
  destination_hidden: boolean;
}

export interface UpiInfo {
  kind: "payment_link" | "upi_id";
  payee_address: string | null;
  payee_name: string | null;
  amount: string | null;
  currency: string | null;
  note: string | null;
  problems: string[];
}

export interface Analysis {
  analysis_id: string;
  risk_level: RiskLevel;
  scam_type: string | null;
  summary: string;
  reasons: Reason[];
  extracted: { urls: UrlInfo[]; upi: UpiInfo[] };
  next_steps: string[];
  limitations: string;
  message_language: string;
  engine_version: string;
  model_version: string | null;
}

export interface JobOffer {
  text: string;
  company?: string;
  email?: string;
  monthly_salary?: number;
  fee?: number;
}

export interface Stats {
  total_checks: number;
  by_risk_level: Partial<Record<RiskLevel, number>>;
  by_scam_type: Record<string, number>;
  by_language: Record<string, number>;
  feedback: { correct?: number; incorrect?: number };
  daily: { date: string; total: number; warned: number }[];
}

export interface FeedbackItem {
  id: string;
  analysis_id: string;
  verdict: "correct" | "incorrect";
  redacted_text: string | null;
  status: "new" | "reviewed" | "dismissed";
  created_at: string;
  risk_level: RiskLevel;
  scam_type: string | null;
  rule_ids: string[];
}

export interface FeedbackPage {
  items: FeedbackItem[];
  page: number;
  page_size: number;
  total: number;
}
