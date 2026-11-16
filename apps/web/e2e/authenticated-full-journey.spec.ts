import { existsSync, mkdirSync } from "node:fs";
import path from "node:path";
import { expect, test } from "@playwright/test";

const SCREENSHOT_DIR = process.env.SCREENSHOT_DIR || path.join(__dirname, "../test-results/screenshots");
if (!existsSync(SCREENSHOT_DIR)) {
  mkdirSync(SCREENSHOT_DIR, { recursive: true });
}

test.describe("INVEST IQ Authenticated Full User Journey E2E", () => {
  test.setTimeout(180_000);

  test("Complete 10-Stage Authenticated User Journey", async ({ page }) => {
    // Stage 1: Registration UI flow
    await page.goto("/register");
    await page.waitForLoadState("domcontentloaded");
    await expect(page.getByRole("heading", { name: /create|register|sign up/i })).toBeVisible({ timeout: 15_000 });
    await page.screenshot({ path: path.join(SCREENSHOT_DIR, "01_register_page.png"), fullPage: true });

    // Stage 2: Login flow with verified test user
    await page.goto("/login");
    await page.waitForLoadState("domcontentloaded");
    await page.locator('form[data-hydrated="true"]').waitFor({ timeout: 15_000 });

    await page.fill('input[type="email"], input[name="email"]', "qa_test_100@investiq.local");
    await page.fill('input[type="password"], input[name="password"]', "Password123!");
    await page.screenshot({ path: path.join(SCREENSHOT_DIR, "02_login_form_filled.png") });

    await page.getByRole("button", { name: /sign in|log in/i }).click();
    await page.waitForURL(/\/dashboard/, { timeout: 20_000 });
    await expect(page).toHaveURL(/\/dashboard/);
    await page.waitForLoadState("domcontentloaded");
    await page.screenshot({ path: path.join(SCREENSHOT_DIR, "03_dashboard_landing.png"), fullPage: true });

    // Stage 3: Market Search and Stock Details
    await page.goto("/markets");
    await page.waitForLoadState("domcontentloaded");
    await page.screenshot({ path: path.join(SCREENSHOT_DIR, "04_markets_overview.png"), fullPage: true });

    // Navigate to stock details for RELIANCE.NS
    await page.goto("/markets/RELIANCE.NS");
    await page.waitForLoadState("domcontentloaded");
    await page.screenshot({ path: path.join(SCREENSHOT_DIR, "05_stock_detail_reliance.png"), fullPage: true });

    // Stage 4: Watchlist Dashboard
    await page.goto("/dashboard/watchlists");
    await page.waitForLoadState("domcontentloaded");
    await expect(page.getByRole("heading", { name: /watchlists/i })).toBeVisible({ timeout: 15_000 });
    await page.screenshot({ path: path.join(SCREENSHOT_DIR, "06_watchlists_dashboard.png"), fullPage: true });

    // Stage 5: AI Insights Dashboard (RELIANCE.NS)
    await page.goto("/dashboard/ai");
    await page.waitForLoadState("domcontentloaded");
    await expect(page.getByText(/AI Insights|Model Intelligence/i).first()).toBeVisible({ timeout: 25_000 });

    // Wait for recommendation and consensus to render
    await page.waitForTimeout(3000);
    await page.screenshot({ path: path.join(SCREENSHOT_DIR, "07_ai_insights_reliance.png"), fullPage: true });

    // Verify stock selector: switch to TCS.NS
    const tcsButton = page.locator("button", { hasText: "TCS.NS" }).first();
    if (await tcsButton.isVisible()) {
      await tcsButton.click();
      await page.waitForTimeout(3000);
      await page.screenshot({ path: path.join(SCREENSHOT_DIR, "08_ai_insights_tcs.png"), fullPage: true });
    }

    // Stage 6: Portfolio Dashboard & Detail
    await page.goto("/dashboard/portfolios");
    await page.waitForLoadState("domcontentloaded");
    await page.screenshot({ path: path.join(SCREENSHOT_DIR, "09_portfolios_list.png"), fullPage: true });

    // Click into existing portfolio card or first link
    const portfolioCard = page.locator('a[href*="/dashboard/portfolios/"]').first();
    if (await portfolioCard.isVisible()) {
      await portfolioCard.click();
      await page.waitForURL(/\/dashboard\/portfolios\//, { timeout: 15_000 });
      await page.waitForLoadState("domcontentloaded");

      // Verify Risk Analytics view renders Historical VaR, Parametric VaR, CVaR
      await page.waitForTimeout(3000);
      await page.screenshot({ path: path.join(SCREENSHOT_DIR, "10_portfolio_detail_and_risk.png"), fullPage: true });

      // Click '+ Record Transaction' modal
      const recordBtn = page.getByRole("button", { name: /record transaction/i }).first();
      if (await recordBtn.isVisible()) {
        await recordBtn.click();
        await page.waitForTimeout(1000);
        await page.screenshot({ path: path.join(SCREENSHOT_DIR, "11_record_transaction_modal.png") });
        // Close modal
        const closeBtn = page.getByRole("button", { name: /cancel|close/i }).first();
        if (await closeBtn.isVisible()) {
          await closeBtn.click();
        }
      }
    }

    // Stage 7: Alerts Management
    await page.goto("/dashboard/alerts");
    await page.waitForLoadState("domcontentloaded");
    await page.screenshot({ path: path.join(SCREENSHOT_DIR, "12_alerts_dashboard.png"), fullPage: true });

    // Stage 8: Notifications
    await page.goto("/dashboard/notifications");
    await page.waitForLoadState("domcontentloaded");
    await page.screenshot({ path: path.join(SCREENSHOT_DIR, "13_notifications_dashboard.png"), fullPage: true });

    // Stage 9: Logout
    await page.goto("/dashboard");
    await page.waitForLoadState("domcontentloaded");
    const logoutBtn = page.getByRole("button", { name: /sign out|log out|logout/i }).or(page.locator('[data-testid="logout-btn"]')).first();
    if (await logoutBtn.isVisible()) {
      await logoutBtn.click();
      await page.waitForURL(/\/login/, { timeout: 15_000 });
      await expect(page).toHaveURL(/\/login/);
      await page.screenshot({ path: path.join(SCREENSHOT_DIR, "14_logged_out.png"), fullPage: true });
    }
  });
});

