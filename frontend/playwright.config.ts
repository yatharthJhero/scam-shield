import { existsSync } from "node:fs";
import { defineConfig, devices } from "@playwright/test";

// Set E2E_BASE_URL to test a website that is already running (local or live).
const running = process.env.E2E_BASE_URL;
const inCI = Boolean(process.env.CI);
const python = existsSync("../backend/.venv/Scripts/python.exe") ? ".venv\\Scripts\\python" : "python";
const chrome = { ...devices["Desktop Chrome"], channel: inCI ? undefined : "chrome" };

export default defineConfig({
  testDir: "e2e",
  fullyParallel: true,
  workers: inCI ? 2 : 4,
  retries: inCI ? 1 : 0,
  timeout: 45_000,
  expect: { timeout: 15_000 },
  reporter: inCI ? [["github"], ["list"]] : "list",
  use: { baseURL: running ?? "http://localhost:3200", trace: "retain-on-failure" },
  projects: [
    { name: "desktop", use: chrome },
    { name: "phone", use: { ...chrome, viewport: { width: 360, height: 740 }, isMobile: true, hasTouch: true } },
  ],
  webServer: running
    ? undefined
    : [
        {
          command: `${python} -m alembic upgrade head && ${python} -m e2e_seed && ${python} -m uvicorn app.main:app --port 8200`,
          cwd: "../backend",
          url: "http://localhost:8200/api/v1/health",
          env: {
            DATABASE_URL: process.env.E2E_DATABASE_URL ?? "sqlite:///./e2e.db",
            ALLOWED_ORIGINS: "http://localhost:3200",
            ANALYZE_PER_MINUTE: "1000",
            LOGIN_PER_MINUTE: "100",
          },
        },
        // Needs `npm run build` first, with NEXT_PUBLIC_API_URL=http://localhost:8200
        { command: "npx next start -p 3200", url: "http://localhost:3200" },
      ],
});
