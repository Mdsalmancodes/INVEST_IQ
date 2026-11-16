import { defineConfig, devices } from "@playwright/test";

// NOTE (Category D — external tooling limitation, see docs/phase-1/known-issues.md):
// `pnpm start` requires a production build, and `next build`'s standalone-output
// file-tracing step fails on this Windows development machine (EPERM on symlink
// creation — requires Developer Mode/admin, not present here). Locally, the E2E
// webServer runs `next dev` instead, which exercises the same rendered page and
// verifies the Playwright test logic itself is correct. The authoritative
// production-build E2E path is the Docker container (Linux, no symlink
// limitation) — see docker-compose verification in the Phase 1 report.
const TEST_PORT = process.env.PLAYWRIGHT_PORT || "3005";
const TEST_BASE_URL = process.env.PLAYWRIGHT_TEST_BASE_URL || `http://localhost:${TEST_PORT}`;

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: true,
  workers: process.env.PLAYWRIGHT_WORKERS ? parseInt(process.env.PLAYWRIGHT_WORKERS, 10) : 2,
  retries: 0,
  reporter: "list",
  use: {
    baseURL: TEST_BASE_URL,
  },
  webServer: process.env.SKIP_WEBSERVER
    ? undefined
    : {
        command: process.env.CI
          ? `pnpm start -p ${TEST_PORT}`
          : `pnpm exec next dev -p ${TEST_PORT}`,
        url: TEST_BASE_URL,
        reuseExistingServer: !process.env.CI,
        timeout: 90_000,
        env: {
          PORT: TEST_PORT,
          NEXT_PUBLIC_API_BASE_URL: process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000",
          NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000",
          NEXTAUTH_URL: TEST_BASE_URL,
          NEXT_DIST_DIR: ".next-test",
        },
      },
  projects: [
    { name: "chromium", use: { ...devices["Desktop Chrome"] } },
  ],
});
