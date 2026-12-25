import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { Checker } from "@/components/Checker";
import { LanguageProvider } from "@/lib/i18n";
import type { Analysis } from "@/lib/types";

const TEXT = "<img src=x onerror=alert(1)> share your OTP";
const answer: Analysis = {
  analysis_id: "id-1",
  risk_level: "high",
  scam_type: "bank_kyc",
  summary: "Do not act on it.",
  reasons: [{ id: "ask_secret", title: "Asks for a secret code", explanation: "Never needed.", severity: "strong", start: 29, end: 43 }],
  extracted: {
    urls: [{ url: "http://a.example/x", host: "a.example", registered_domain: "a.example", known_site: false, destination_hidden: false }],
    upi: [],
  },
  next_steps: ["Do not reply."],
  limitations: "Text only.",
  message_language: "english",
  engine_version: "1",
  model_version: null,
};

let respond: () => Promise<Response>;
const calls: { url: string; body: Record<string, unknown> }[] = [];

beforeEach(() => {
  calls.length = 0;
  respond = async () => Response.json(answer);
  vi.stubGlobal("fetch", (url: string, init?: RequestInit) => {
    if (url.endsWith("/health")) return Promise.resolve(Response.json({}));
    calls.push({ url, body: JSON.parse(String(init?.body)) });
    return respond();
  });
  render(<LanguageProvider><Checker /></LanguageProvider>);
});

const check = async (text = TEXT) => {
  const user = userEvent.setup();
  if (text) await user.type(screen.getByLabelText("Paste the message"), text);
  await user.click(screen.getByRole("button", { name: "Check now" }));
  return user;
};

describe("Checker", () => {
  it("shows the result in the promised order", async () => {
    await check();
    await screen.findByText("High risk");
    const titles = screen.getAllByRole("heading", { level: 3 }).map((h) => h.textContent);
    expect(titles).toEqual(["What to do now", "Why we say this", "About the link", "Was this correct?", "What this check cannot do"]);
  });

  it("shows HTML in a message as text and never makes the checked link clickable", async () => {
    await check();
    const quote = await screen.findByLabelText("Your message");
    expect(quote).toHaveTextContent("<img src=x onerror=alert(1)>");
    expect(quote.querySelector("img")).toBeNull();
    expect(quote.querySelector("mark")).toHaveTextContent("share your OTP");
    expect(screen.queryByRole("link", { name: /a\.example/ })).toBeNull();
  });

  it("asks for text instead of sending an empty check", async () => {
    await check("");
    expect(screen.getByRole("alert")).toHaveTextContent("Paste something to check first.");
    expect(calls).toHaveLength(0);
  });

  it.each([
    [429, "Too many checks"],
    [500, "could not reach the server"],
  ])("explains a %i error and keeps the text", async (status, message) => {
    respond = async () => new Response("{}", { status });
    await check();
    expect(await screen.findByRole("alert")).toHaveTextContent(message);
    expect(screen.getByLabelText("Paste the message")).toHaveValue(TEXT);
  });

  it("explains being offline", async () => {
    vi.spyOn(navigator, "onLine", "get").mockReturnValue(false);
    respond = () => Promise.reject(new TypeError("Failed to fetch"));
    await check();
    expect(await screen.findByRole("alert")).toHaveTextContent("You are offline");
    vi.restoreAllMocks();
  });

  it("moves between tabs with the arrow keys", async () => {
    const user = userEvent.setup();
    screen.getByRole("tab", { name: "Message" }).focus();
    await user.keyboard("{ArrowRight}");
    expect(screen.getByRole("tab", { name: "Link" })).toHaveFocus();
    expect(screen.getByRole("tab", { name: "Link" })).toHaveAttribute("aria-selected", "true");
    await user.keyboard("{End}");
    expect(screen.getByRole("tab", { name: "Screenshot" })).toHaveFocus();
  });

  it("sends the message with feedback only when the user agrees", async () => {
    const user = await check();
    const section = (await screen.findByText("Was this correct?")).closest("section")!;
    respond = async () => Response.json({ id: "f", stored_text: null });
    await user.click(within(section).getByRole("button", { name: "No" }));
    await user.click(within(section).getByRole("button", { name: "Send" }));
    await waitFor(() => expect(section).toHaveTextContent("Thank you"));
    expect(calls.at(-1)!.body).toEqual({ analysis_id: "id-1", verdict: "incorrect", consent: false });
  });
});
