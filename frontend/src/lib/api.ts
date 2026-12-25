import type { Analysis, FeedbackItem, FeedbackPage, InputType, JobOffer, Lang, Stats } from "./types";

const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/$/, "");
const PUBLIC = `${API_URL}/api/v1`;
const ADMIN = "/backend/admin"; // goes through this site, see next.config.ts

// The free server sleeps when unused and needs about a minute to start.
const TIMEOUT_MS = 100_000;

export type Problem = "offline" | "timeout" | "busy" | "too_long" | "server" | "login" | "duplicate";

export class ApiError extends Error {
  constructor(readonly problem: Problem) {
    super(problem);
  }
}

function problemFor(status: number): Problem {
  if (status === 401 || status === 403) return "login";
  if (status === 409) return "duplicate";
  if (status === 413 || status === 422) return "too_long";
  if (status === 429) return "busy";
  return "server";
}

async function request<T>(url: string, init: RequestInit = {}): Promise<T> {
  let response: Response;
  try {
    response = await fetch(url, { ...init, signal: AbortSignal.timeout(TIMEOUT_MS) });
  } catch (error) {
    if (typeof navigator !== "undefined" && !navigator.onLine) throw new ApiError("offline");
    throw new ApiError(error instanceof DOMException && error.name === "TimeoutError" ? "timeout" : "server");
  }
  if (!response.ok) {
    await response.text().catch(() => undefined);
    throw new ApiError(problemFor(response.status));
  }
  return (response.status === 204 ? undefined : await response.json()) as T;
}

function post<T>(url: string, body: unknown, headers: Record<string, string> = {}): Promise<T> {
  return request<T>(url, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...headers },
    body: JSON.stringify(body),
  });
}

/** Ask the server to start as soon as the page opens, so it is ready when the user is. */
export function wakeServer(): void {
  // The answer is read, although unused, so that the browser can close the request.
  void fetch(`${PUBLIC}/health`)
    .then((response) => response.text())
    .catch(() => undefined);
}

export const analyze = (text: string, inputType: InputType, language: Lang) =>
  post<Analysis>(`${PUBLIC}/analyze`, { text, input_type: inputType, language });

export const analyzeJob = (offer: JobOffer, language: Lang) =>
  post<Analysis>(`${PUBLIC}/analyze/job`, { ...offer, language });

export const sendFeedback = (analysisId: string, verdict: "correct" | "incorrect", message?: string) =>
  post<{ stored_text: string | null }>(`${PUBLIC}/feedback`, {
    analysis_id: analysisId,
    verdict,
    consent: Boolean(message),
    message,
  });

export const getStats = () => request<Stats>(`${PUBLIC}/stats`);

// --- admin -------------------------------------------------------------------
function csrfHeader(): Record<string, string> {
  const token = document.cookie.match(/(?:^|; )ss_csrf=([^;]+)/)?.[1];
  return token ? { "X-CSRF-Token": decodeURIComponent(token) } : {};
}

export const adminLogin = (username: string, password: string) =>
  post<{ username: string }>(`${ADMIN}/login`, { username, password });
export const adminLogout = () => post<void>(`${ADMIN}/logout`, {}, csrfHeader());
export const adminMe = () => request<{ username: string }>(`${ADMIN}/me`);
export const adminFeedback = (params: URLSearchParams) => request<FeedbackPage>(`${ADMIN}/feedback?${params}`);
export const adminSetStatus = (id: string, status: FeedbackItem["status"]) =>
  request<FeedbackItem>(`${ADMIN}/feedback/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json", ...csrfHeader() },
    body: JSON.stringify({ status }),
  });
