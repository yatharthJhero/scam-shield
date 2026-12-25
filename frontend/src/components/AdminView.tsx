"use client";

import { useCallback, useEffect, useState } from "react";
import { adminFeedback, adminLogin, adminLogout, adminMe, adminSetStatus, ApiError } from "@/lib/api";
import type { FeedbackItem, FeedbackPage } from "@/lib/types";
import { PageTitle } from "./PageTitle";

/* English only: this page is used by the site owner. */
const PAGE_SIZE = 20;
const messageFor = (error: unknown): string =>
  error instanceof ApiError && error.problem === "busy"
    ? "Too many tries. Wait a minute."
    : error instanceof ApiError && error.problem === "login"
      ? "That did not work. Check the username and password."
      : "The server could not be reached.";

export function AdminView() {
  const [user, setUser] = useState<string | null | undefined>(undefined);

  useEffect(() => {
    adminMe().then((me) => setUser(me.username), () => setUser(null));
  }, []);

  if (user === undefined) return <p role="status">Loading</p>;
  if (user === null) return <Login onLogin={setUser} />;
  return <Review user={user} onLeave={() => setUser(null)} />;
}

function Login({ onLogin }: { onLogin: (name: string) => void }) {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setBusy(true);
    setError("");
    try {
      onLogin((await adminLogin(String(form.get("username")), String(form.get("password")))).username);
    } catch (problem) {
      setError(messageFor(problem));
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto max-w-sm">
      <PageTitle title="Admin" />
      <form onSubmit={submit} className="card space-y-4 p-5">
        <label className="block font-semibold">
          Username
          <input name="username" autoComplete="username" required className="field mt-1 font-normal" />
        </label>
        <label className="block font-semibold">
          Password
          <input name="password" type="password" autoComplete="current-password" required className="field mt-1 font-normal" />
        </label>
        {error && <p role="alert" className="text-danger">{error}</p>}
        <button className="button w-full" disabled={busy}>{busy ? "Logging in" : "Log in"}</button>
      </form>
    </div>
  );
}

function Review({ user, onLeave }: { user: string; onLeave: () => void }) {
  const [filters, setFilters] = useState({ page: 1, status: "new", verdict: "" });
  const [data, setData] = useState<FeedbackPage | null>(null);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    const params = new URLSearchParams({ page: String(filters.page), page_size: String(PAGE_SIZE) });
    if (filters.status) params.set("status", filters.status);
    if (filters.verdict) params.set("verdict", filters.verdict);
    try {
      setData(await adminFeedback(params));
      setError("");
    } catch (problem) {
      if (problem instanceof ApiError && problem.problem === "login") onLeave();
      else setError("The list could not be loaded.");
    }
  }, [filters, onLeave]);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- the state changes only after the request ends
    void load();
  }, [load]);

  async function mark(item: FeedbackItem, status: FeedbackItem["status"]) {
    try {
      await adminSetStatus(item.id, status);
      await load();
    } catch {
      setError("That could not be saved. Reload the page and try again.");
    }
  }

  async function leave() {
    try {
      await adminLogout();
      onLeave();
    } catch {
      setError("Logging out failed. Try again.");
    }
  }

  const pages = Math.max(1, Math.ceil((data?.total ?? 0) / PAGE_SIZE));
  return (
    <>
      <PageTitle title="Feedback to review" />
      <div className="mb-4 flex flex-wrap items-end gap-3">
        <Choice label="Status" value={filters.status} options={["new", "reviewed", "dismissed"]} onChange={(status) => setFilters({ ...filters, status, page: 1 })} />
        <Choice label="Verdict" value={filters.verdict} options={["correct", "incorrect"]} onChange={(verdict) => setFilters({ ...filters, verdict, page: 1 })} />
        <p className="ml-auto text-muted">Logged in as {user}</p>
        <button type="button" className="button button-quiet" onClick={() => void leave()}>Log out</button>
      </div>
      {error && <p role="alert" className="mb-3 text-danger">{error}</p>}
      {data && data.items.length === 0 && <p className="card p-5">Nothing here.</p>}
      <ul className="space-y-3">
        {data?.items.map((item) => (
          <li key={item.id} className="card p-4">
            <p>
              <strong>{item.verdict === "correct" ? "Said correct" : "Said incorrect"}</strong>
              {`: we answered ${item.risk_level.replaceAll("_", " ")}`}
              {item.scam_type && ` (${item.scam_type.replaceAll("_", " ")})`}
            </p>
            <p className="text-muted">
              {new Date(item.created_at).toLocaleString("en-IN")}. Rules: {item.rule_ids.join(", ") || "none"}
            </p>
            {item.redacted_text && <blockquote className="my-2 rounded-md bg-ground p-3 whitespace-pre-wrap wrap-anywhere">{item.redacted_text}</blockquote>}
            <div className="mt-2 flex flex-wrap gap-2">
              {(["reviewed", "dismissed", "new"] as const).filter((s) => s !== item.status).map((status) => (
                <button key={status} type="button" className="button button-quiet" onClick={() => void mark(item, status)}>
                  {{ reviewed: "Mark reviewed", dismissed: "Dismiss", new: "Move back to new" }[status]}
                </button>
              ))}
            </div>
          </li>
        ))}
      </ul>
      {pages > 1 && (
        <nav aria-label="Pages" className="mt-4 flex items-center gap-3">
          <button type="button" className="button button-quiet" disabled={filters.page === 1} onClick={() => setFilters({ ...filters, page: filters.page - 1 })}>Previous</button>
          <span>{filters.page} of {pages}</span>
          <button type="button" className="button button-quiet" disabled={filters.page >= pages} onClick={() => setFilters({ ...filters, page: filters.page + 1 })}>Next</button>
        </nav>
      )}
    </>
  );
}

function Choice({ label, value, options, onChange }: { label: string; value: string; options: string[]; onChange: (value: string) => void }) {
  return (
    <label className="font-semibold">
      {label}
      <select value={value} onChange={(e) => onChange(e.target.value)} className="field mt-1 min-w-36 font-normal">
        <option value="">All</option>
        {options.map((option) => <option key={option}>{option}</option>)}
      </select>
    </label>
  );
}
