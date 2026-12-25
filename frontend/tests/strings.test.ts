import { describe, expect, it } from "vitest";
import { about, measured } from "@/content/about";
import { help } from "@/content/help";
import { learn } from "@/content/learn";
import { strings } from "@/content/strings";
import { readFileSync } from "node:fs";

/** The only places where the word may appear: none of them promises anything about a message. */
const ALLOWED = ["restart the phone in safe mode", "a “safe” or “RBI” account", "It never tells you that a message is safe"];

type Tree = { [key: string]: unknown };

function leaves(tree: Tree, path = ""): [string, unknown][] {
  return Object.entries(tree).flatMap(([key, value]) =>
    value !== null && typeof value === "object" ? leaves(value as Tree, `${path}${key}.`) : [[`${path}${key}`, value] as [string, unknown]],
  );
}

describe.each(Object.entries({ strings, help, learn, about }))("text in %s", (_, content) => {
  const en = leaves(content.en as unknown as Tree);
  const hi = new Map(leaves(content.hi as unknown as Tree));

  it("has the same keys in both languages", () => {
    expect([...hi.keys()].sort()).toEqual(en.map(([key]) => key).sort());
  });

  it("is really written in Hindi", () => {
    const untranslated = [...hi].filter(([key, value]) => typeof value === "string" && !/^siteName$|\.id$|\.href$|^ready$/.test(key) && !/[\u0900-\u097f]/.test(value));
    expect(untranslated).toEqual([]);
  });

  it("never promises that something is safe or verified", () => {
    for (const [key, value] of en) {
      if (typeof value === "string") expect(ALLOWED.reduce((text, phrase) => text.replace(phrase, ""), value), key).not.toMatch(/\bsafe\b|\bverified\b|100%/i);
    }
  });
});

describe("results shown on the About page", () => {
  it("are the measured ones", () => {
    const results = JSON.parse(readFileSync("../ml/reports/results.json", "utf-8"));
    const all = results.approaches["Rules + model"].confusion;
    const banks = Object.entries<{ confusion: { false_alarms: number; correctly_quiet: number } }>(results.genuine_by_source)
      .filter(([source]) => source.startsWith("bank_format"))
      .map(([, value]) => value.confusion);
    const sum = (list: number[]) => list.reduce((a, b) => a + b, 0);
    const hindi = results.by_language.hindi.confusion;
    expect(measured).toEqual({
      scams: all.caught + all.missed,
      scamsFlagged: all.caught,
      genuine: all.false_alarms + all.correctly_quiet,
      genuineFlagged: all.false_alarms,
      bank: sum(banks.map((b) => b.false_alarms + b.correctly_quiet)),
      bankFlagged: sum(banks.map((b) => b.false_alarms)),
      hindi: hindi.false_alarms + hindi.correctly_quiet,
      hindiFlagged: hindi.false_alarms,
    });
  });
});
