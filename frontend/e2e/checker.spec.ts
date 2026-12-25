import { expect, test } from "@playwright/test";
import QRCode from "qrcode";

const qr = async (text: string) => ({ name: "qr.png", mimeType: "image/png", buffer: await QRCode.toBuffer(text, { width: 400 }) });

test("a message is explained from start to finish", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Paste the message").fill("😀 Your KYC has expired. Account will be blocked today. Update: http://sbi-kyc-update.example/login");
  await page.getByRole("button", { name: "Check now" }).click();
  await expect(page.locator("[data-level=high]")).toContainText("High risk");
  await expect(page.getByRole("heading", { name: "Result" })).toBeFocused();
  await expect(page.locator("mark").first()).toContainText("KYC has expired");
  await expect(page.locator('a[href*="sbi-kyc-update"]')).toHaveCount(0);
});

test("a link can be checked", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("tab", { name: "Link" }).click();
  await page.getByLabel("Paste the link").fill("https://paytm.rewards-claim.example/login");
  await page.getByLabel("Paste the link").press("Enter");
  await expect(page.locator("[data-level]")).toBeVisible();
  await expect(page.getByText("rewards-claim.example", { exact: true })).toBeVisible();
});

test("a payment QR code is read in the browser and explained", async ({ page }) => {
  const uploads: string[] = [];
  page.on("request", (r) => r.method() === "POST" && uploads.push(r.postData() ?? ""));
  await page.goto("/");
  await page.getByRole("tab", { name: "QR code" }).click();
  await page.locator("input[type=file]").setInputFiles(await qr("upi://pay?pa=shop@okaxis&pn=Sharma%20Stores&am=250&cu=INR"));
  await expect(page.getByText("This code takes money FROM your account.")).toBeVisible();
  await expect(page.getByText("Sharma Stores", { exact: true })).toBeVisible();
  expect(uploads).toHaveLength(1);
  expect(uploads[0]).not.toContain("PNG"); // the picture itself never leaves the browser
});

test("a picture without a QR code gets a helpful message", async ({ page }) => {
  await page.goto("/");
  const plain = await page.screenshot();
  await page.getByRole("tab", { name: "QR code" }).click();
  await page.locator("input[type=file]").setInputFiles({ name: "a.png", mimeType: "image/png", buffer: plain });
  await expect(page.getByText("No QR code was found.")).toBeVisible();
});

test("words are read from a screenshot and can be corrected first", async ({ page, context }) => {
  test.slow(); // the first read loads about 10 MB
  const other = await context.newPage();
  await other.setContent('<p style="font:28px Arial;width:600px;padding:30px;background:#fff">Your electricity will be disconnected tonight. Call 9876543210 immediately.</p>');
  const picture = await other.locator("p").screenshot();
  await other.close();

  await page.goto("/");
  await page.getByRole("tab", { name: "Screenshot" }).click();
  await page.locator("input[type=file]").setInputFiles({ name: "shot.png", mimeType: "image/png", buffer: picture });
  const box = page.getByLabel("Check that the words were read correctly");
  await expect(box).toHaveValue(/electricity will be disconnected tonight/i, { timeout: 60_000 });
  await expect(page.locator("[data-level]")).toHaveCount(0); // waits for the user
  await page.getByRole("button", { name: "Check now" }).click();
  await expect(page.locator("[data-level]")).toBeVisible();
});

test("the language can be changed after a check, and is remembered", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Internship with a fee" }).click();
  await expect(page.getByText("High risk", { exact: true })).toBeVisible();
  await page.getByRole("button", { name: "हिंदी" }).click();
  await expect(page.getByText("ज़्यादा खतरा", { exact: true })).toBeVisible();
  await expect(page.getByText("नौकरी के बदले पैसे की माँग")).toBeVisible();
  await expect(page.locator("html")).toHaveAttribute("lang", "hi");
  await page.reload();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("किसी संदेश पर शक है?");
});

test("a sleeping server is explained and the text is kept", async ({ page }) => {
  await page.route("**/api/v1/analyze", async (route) => {
    await new Promise((resolve) => setTimeout(resolve, 6000));
    await route.continue();
  });
  await page.goto("/");
  await page.getByRole("button", { name: "A genuine bank OTP" }).click();
  await expect(page.getByText("Our free server was asleep")).toBeVisible();
  await expect(page.getByText("No strong warning signs found")).toBeVisible();
});

test("a job offer with a fee is flagged", async ({ page }) => {
  await page.goto("/job-check");
  await page.getByLabel("The offer message or email").fill("We are happy to offer you the role of data entry operator at our office.");
  await page.getByLabel("Money you were asked to pay").fill("1,500");
  await page.getByRole("button", { name: "Check this offer" }).click();
  await expect(page.locator("[data-level]")).toContainText("job or internship scam");
});
