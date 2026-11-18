import { existsSync, mkdirSync } from "node:fs";
import path from "node:path";
import { expect, test } from "@playwright/test";

const SCREENSHOT_DIR = path.join(__dirname, "../test-results/final-acceptance");
if (!existsSync(SCREENSHOT_DIR)) {
  mkdirSync(SCREENSHOT_DIR, { recursive: true });
}

test.describe("INVEST IQ V2.7.0 — Final End-to-End Acceptance & Responsive QA", () => {
  test.setTimeout(180_000);

  test("Landing page integrity, branding, anchors, legal links, and responsive layouts", async ({
    page,
  }) => {
    const consoleErrors: string[] = [];
    page.on("pageerror", (err) => consoleErrors.push(err.message));

    // Desktop 1440x900
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto("/");
    await page.waitForLoadState("domcontentloaded");

    await expect(page).toHaveTitle(/INVEST IQ TERMINAL V2\.7\.0/);
    await expect(page.getByText("TERMINAL V2.7.0").first()).toBeVisible({ timeout: 15_000 });
    await expect(page.getByText(/TERMINAL\s+V2\.[456]/i)).toHaveCount(0);
    await expect(page.getByText(/Zero guesswork/i)).toHaveCount(0);

    // Verify fixed anchors & legal links exist
    await expect(page.locator('a[href="#ml-models"]').first()).toBeVisible();
    await expect(page.locator('a[href="#why"]').first()).toBeVisible();
    await expect(page.locator('footer a[href="/terms"]')).toBeVisible();
    await expect(page.locator('footer a[href="/privacy"]')).toBeVisible();
    await expect(page.getByText(/ILLUSTRATIVE STATIC EXAMPLES/i)).toBeVisible();

    await page.screenshot({
      path: path.join(SCREENSHOT_DIR, "01_landing_desktop_1440.png"),
      fullPage: false,
    });

    // Tablet 768x1024
    await page.setViewportSize({ width: 768, height: 1024 });
    await page.waitForTimeout(300);
    await page.screenshot({
      path: path.join(SCREENSHOT_DIR, "02_landing_tablet_768.png"),
      fullPage: false,
    });

    // Mobile 390x844
    await page.setViewportSize({ width: 390, height: 844 });
    await page.waitForTimeout(300);
    await page.screenshot({
      path: path.join(SCREENSHOT_DIR, "03_landing_mobile_390.png"),
      fullPage: false,
    });

    // Check Legal Pages
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto("/terms");
    await expect(page.getByText("Effective Version 2.7.0")).toBeVisible();
    await page.goto("/privacy");
    await expect(page.getByText("Privacy v2.7.0")).toBeVisible();

    expect(consoleErrors).toEqual([]);
  });

  test("Authenticated full route QA: Dashboard, Markets canonical click, AI governance flag, Portfolios, Logout", async ({
    page,
  }) => {
    const pageErrors: string[] = [];
    page.on("pageerror", (err) => pageErrors.push(err.message));

    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto("/login");
    await page.waitForLoadState("domcontentloaded");
    await page.locator('form[data-hydrated="true"]').waitFor({ timeout: 15_000 });

    // Verify OAuth SSO is honestly labeled as Not Configured
    await expect(page.getByText(/OAuth SSO \(Not Configured\)/i)).toBeVisible();

    // Sign in as admin to inspect all modules including governance & admin telemetry
    await page.fill('input[type="email"], input[name="email"]', "mdsalman.codeson@gmail.com");
    await page.fill('input[type="password"], input[name="password"]', "Password123!");
    await page.getByRole("button", { name: /sign in|log in/i }).click();
    await page.waitForURL(/\/dashboard/, { timeout: 20_000 });

    // Dashboard checks
    await expect(page.getByText("INVEST IQ TERMINAL V2.7.0").first()).toBeVisible({
      timeout: 20_000,
    });
    await expect(page.getByText("Illustrative Composite").first()).toBeVisible();
    await page.screenshot({
      path: path.join(SCREENSHOT_DIR, "04_dashboard_v270.png"),
      fullPage: false,
    });

    // Markets canonical Indian stock click (RELIANCE -> /markets/RELIANCE.NS)
    await page.goto("/markets");
    await page.waitForLoadState("domcontentloaded");
    await expect(page.getByText("TERMINAL V2.7.0").first()).toBeVisible();
    await page.getByRole("button", { name: /RELIANCE/i }).first().click();
    await page.waitForURL(/\/markets\/RELIANCE\.NS/, { timeout: 20_000 });
    await expect(page.getByText("RELIANCE.NS").first()).toBeVisible({ timeout: 15_000 });
    await page.screenshot({
      path: path.join(SCREENSHOT_DIR, "05_markets_reliance_canonical.png"),
      fullPage: false,
    });

    // Return to Dashboard AI Insights and exercise full DashboardLayout SPA navbar
    await page.goto("/dashboard/ai");
    await page.waitForLoadState("domcontentloaded");
    await expect(page.getByText("Active Price Models: 4/4")).toBeVisible({ timeout: 30_000 });
    await expect(
      page.getByText(/Governance Flag: Below majority baseline/i).first()
    ).toBeVisible({ timeout: 20_000 });

    // Portfolios via navbar link (verify zero broken Unicode mojibake)
    await page.getByRole("link", { name: "Portfolios" }).first().click();
    await page.waitForURL(/\/dashboard\/portfolios/, { timeout: 15_000 });
    await expect(page.getByText("TERMINAL V2.7.0").first()).toBeVisible({ timeout: 15_000 });
    await expect(page.getByText(/â€”|â†’/)).toHaveCount(0);

    // Watchlists, Alerts, Notifications via navbar links
    for (const [label, pattern] of [
      ["Watchlists", /\/dashboard\/watchlists/],
      ["Alerts", /\/dashboard\/alerts/],
      ["Notifications", /\/dashboard\/notifications/],
    ] as const) {
      await page.getByRole("link", { name: label }).first().click();
      await page.waitForURL(pattern, { timeout: 15_000 });
      await expect(page.getByText("TERMINAL V2.7.0").first()).toBeVisible({ timeout: 15_000 });
    }

    // Logout via Disconnect button & verify redirect to /login
    await page.getByRole("button", { name: /Disconnect/i }).first().click();
    await page.waitForURL(/\/login/, { timeout: 15_000 });

    expect(pageErrors).toEqual([]);
  });
});
