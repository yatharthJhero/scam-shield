import { describe, expect, it } from "vitest";
import { strings } from "@/content/strings";

type Tree = { [key: string]: unknown };

function leaves(tree: Tree, path = ""): [string, unknown][] {
  return Object.entries(tree).flatMap(([key, value]) =>
    value !== null && typeof value === "object" ? leaves(value as Tree, `${path}${key}.`) : [[`${path}${key}`, value] as [string, unknown]],
  );
}

describe("interface text", () => {
  const en = leaves(strings.en);
  const hi = new Map(leaves(strings.hi));

  it("has the same keys in both languages", () => {
    expect([...hi.keys()].sort()).toEqual(en.map(([key]) => key).sort());
  });

  it("is really written in Hindi", () => {
    const untranslated = [...hi].filter(([key, value]) => typeof value === "string" && key !== "siteName" && !/[\u0900-\u097f]/.test(value));
    expect(untranslated).toEqual([]);
  });

  it("never promises that something is safe or verified", () => {
    for (const [key, value] of en) {
      if (typeof value === "string") expect(value, key).not.toMatch(/\bsafe\b|\bverified\b|100%/i);
    }
  });
});
