import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

const PAGES = ["/", "/job-check", "/learn", "/help-now", "/insights", "/about", "/admin", "/no-such-page"];

for (const path of PAGES) {
  for (const lang of ["en", "hi"]) {
    test(`${path} in ${lang}: no errors, fits the screen, accessible`, async ({ page }) => {
      const errors: string[] = [];
      page.on("pageerror", (error) => errors.push(error.message));
      page.on("console", (message) => {
        // A 401 on /admin and the 404 page are expected answers, not faults.
        if (message.type() === "error" && !/40[14]/.test(message.text())) errors.push(message.text());
      });
      await page.addInitScript((value) => localStorage.setItem("scam-shield-language", value), lang);
      await page.goto(path);
      await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
      await page.waitForLoadState("networkidle");
      await page.locator("main details").evaluateAll((all) => all.forEach((d) => d.setAttribute("open", "")));
      expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(0);
      const { violations } = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]).analyze();
      expect(violations.map((v) => `${v.id}: ${v.nodes[0].html}`)).toEqual([]);
      expect(errors).toEqual([]);
    });
  }
}

test("the result page is accessible", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "“KYC expired” bank message" }).click();
  await expect(page.locator("[data-level]")).toBeVisible();
  const { violations } = await new AxeBuilder({ page }).analyze();
  expect(violations.map((v) => `${v.id}: ${v.nodes[0].html}`)).toEqual([]);
});

test("help is one tap away and starts a call to 1930", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("banner").getByRole("link", { name: "Lost money?" }).click();
  await expect(page.getByRole("link", { name: "Call 1930" })).toHaveAttribute("href", "tel:1930");
});

test("the keyboard alone is enough to check a message", async ({ page, isMobile }) => {
  test.skip(isMobile, "phones have no Tab key");
  await page.goto("/");
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Skip to main content" })).toBeFocused();
  await page.keyboard.press("Enter");
  const box = page.getByLabel("Paste the message");
  for (let i = 0; i < 6 && !(await box.evaluate((el) => el === document.activeElement)); i++) await page.keyboard.press("Tab");
  await page.keyboard.type("Share your OTP now to stop the block on your account");
  for (let i = 0; i < 6; i++) {
    await page.keyboard.press("Tab");
    if (await page.getByRole("button", { name: "Check now" }).evaluate((el) => el === document.activeElement)) break;
  }
  await page.keyboard.press("Enter");
  await expect(page.locator("[data-level=high]")).toBeVisible();
});

test("shared feedback is redacted, reviewed by the admin, and logging out works", async ({ page }, info) => {
  const mark = `note ${info.project.name} ${Date.now().toString(36)}`;
  await page.goto("/");
  await page.getByLabel("Paste the message").fill(`${mark}: call me on 98765 43210 and share your OTP`);
  await page.getByRole("button", { name: "Check now" }).click();
  const feedback = page.locator("section", { has: page.getByRole("heading", { name: "Was this correct?" }) }).last();
  await feedback.getByRole("button", { name: "Yes" }).click();
  await feedback.getByRole("checkbox").check();
  await feedback.getByRole("button", { name: "Send" }).click();
  await expect(feedback).toContainText("[phone]");
  await expect(feedback).not.toContainText("43210");

  await page.goto("/insights");
  await expect(page.getByText("checks so far")).toBeVisible();

  await page.goto("/admin");
  await page.getByLabel("Username").fill("e2e-reviewer");
  await page.getByLabel("Password").fill("wrong-password");
  await page.getByRole("button", { name: "Log in" }).click();
  await expect(page.getByRole("main").getByRole("alert")).toContainText("Check the username");
  await page.getByLabel("Password").fill("e2e-only-password");
  await page.getByRole("button", { name: "Log in" }).click();
  const item = page.getByRole("listitem").filter({ hasText: mark });
  await expect(item).toContainText("[phone]");
  await item.getByRole("button", { name: "Mark reviewed" }).click();
  await expect(item).toHaveCount(0);

  const session = (await page.context().cookies()).find((cookie) => cookie.name === "ss_session");
  expect(session).toMatchObject({ httpOnly: true, sameSite: "Strict" });
  await page.getByRole("button", { name: "Log out" }).click();
  await expect(page.getByRole("button", { name: "Log in" })).toBeVisible();
  // The old cookie must be useless after logging out, not just missing from the browser.
  await page.context().addCookies([session!]);
  await page.reload();
  await expect(page.getByRole("button", { name: "Log in" })).toBeVisible();
});
