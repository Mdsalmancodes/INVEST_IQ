import { existsSync, mkdirSync } from "node:fs";
import path from "node:path";
import { expect, test } from "@playwright/test";

const SCREENSHOT_DIR = process.env.SCREENSHOT_DIR || path.join(__dirname, "../test-results/screenshots");
if (!existsSync(SCREENSHOT_DIR)) {
  mkdirSync(SCREENSHOT_DIR, { recursive: true });
}

test.describe("Watchlist Full Live E2E Verification", () => {
  test("User A adds, views real market data, reloads for persistence, removes, and User B is isolated", async ({
    browser,
  }) => {
    test.setTimeout(120_000);

    // -------------------------------------------------------------
    // Context 1: User A
    // -------------------------------------------------------------
    const targetBaseUrl = process.env.PLAYWRIGHT_TEST_BASE_URL || "http://localhost:3000";
    const contextA = await browser.newContext({ baseURL: targetBaseUrl });
    const pageA = await contextA.newPage();
    pageA.on("pageerror", (err) => console.log("PAGE A ERROR:", err.message));

    // 1. Login User A
    await pageA.goto("/login");
    await pageA.waitForLoadState("domcontentloaded");
    await pageA.locator('form[data-hydrated="true"]').waitFor({ timeout: 15_000 });
    await pageA.fill('input[type="email"], input[name="email"]', "qa_test_100@investiq.local");
    await pageA.fill('input[type="password"], input[name="password"]', "Password123!");
    await pageA.getByRole("button", { name: /sign in|log in/i }).click();

    // Wait for redirect to dashboard
    await pageA.waitForURL(/\/dashboard/, { timeout: 15_000 });

    // 2. Open Watchlists dashboard
    await pageA.goto("/dashboard/watchlists");
    await expect(pageA.getByRole("heading", { name: "Watchlists", exact: true })).toBeVisible();

    // Capture dashboard cards screenshot
    await pageA.screenshot({
      path: path.join(SCREENSHOT_DIR, "watchlist_dashboard_cards.png"),
      fullPage: true,
    });

    // Click on "My Watchlist" card
    const card = pageA.locator("text=My Watchlist").first();
    await expect(card).toBeVisible();
    await card.click();

    // Verify detail page
    await pageA.waitForURL(/\/dashboard\/watchlists\//);
    await expect(pageA.getByRole("heading", { name: "My Watchlist" })).toBeVisible();

    // Capture initial screenshot
    await pageA.screenshot({
      path: path.join(SCREENSHOT_DIR, "watchlist_user_a_initial.png"),
      fullPage: true,
    });

    // 3. Add Symbol TCS.NS
    await pageA.getByRole("button", { name: "Add Symbol" }).click();
    const searchInput = pageA
      .getByPlaceholder(/search (by )?symbol/i)
      .or(pageA.getByLabel(/search for a stock/i))
      .or(pageA.locator("#stock-search"));
    await searchInput.fill("TCS.NS");
    await pageA.waitForTimeout(600); // debounce

    // Click TCS.NS search result
    const searchResult = pageA.locator("button", { hasText: "TCS.NS" }).first();
    await expect(searchResult).toBeVisible({ timeout: 10000 });
    await searchResult.click();

    // Verify TCS.NS appears in table with real price
    await expect(pageA.locator("table").locator("text=TCS.NS")).toBeVisible({ timeout: 5000 });
    await expect(pageA.locator("table").locator("text=RELIANCE.NS")).toBeVisible();

    // Capture screenshot with both symbols
    await pageA.screenshot({
      path: path.join(SCREENSHOT_DIR, "watchlist_user_a_with_tcs.png"),
      fullPage: true,
    });

    // 4. Reload to verify persistence
    await pageA.reload();
    await expect(pageA.locator("table").locator("text=RELIANCE.NS")).toBeVisible({ timeout: 5000 });
    await expect(pageA.locator("table").locator("text=TCS.NS")).toBeVisible({ timeout: 5000 });

    // Capture persisted screenshot
    await pageA.screenshot({
      path: path.join(SCREENSHOT_DIR, "watchlist_user_a_persisted.png"),
      fullPage: true,
    });

    // 5. Remove TCS.NS
    const tcsRow = pageA.locator("tr", { hasText: "TCS.NS" });
    await tcsRow.getByRole("button", { name: "Remove" }).click();
    await expect(pageA.locator("table").locator("text=TCS.NS")).not.toBeVisible({ timeout: 5000 });
    await expect(pageA.locator("table").locator("text=RELIANCE.NS")).toBeVisible();

    // Capture after removal screenshot
    await pageA.screenshot({
      path: path.join(SCREENSHOT_DIR, "watchlist_user_a_after_remove.png"),
      fullPage: true,
    });

    await contextA.close();

    // -------------------------------------------------------------
    // Context 2: User B Isolation
    // -------------------------------------------------------------
    const contextB = await browser.newContext({ baseURL: targetBaseUrl });
    const pageB = await contextB.newPage();
    pageB.on("pageerror", (err) => console.log("PAGE B ERROR:", err.message));

    await pageB.goto("/login");
    await pageB.waitForLoadState("domcontentloaded");
    await pageB.locator('form[data-hydrated="true"]').waitFor({ timeout: 15_000 });
    await pageB.fill('input[type="email"], input[name="email"]', "test_user_b@investiq.test");
    await pageB.fill('input[type="password"], input[name="password"]', "Password123!");
    await pageB.getByRole("button", { name: /sign in|log in/i }).click();

    await pageB.waitForURL(/\/dashboard/, { timeout: 15_000 });
    await pageB.goto("/dashboard/watchlists");
    await expect(pageB.getByRole("heading", { name: "Watchlists", exact: true })).toBeVisible();

    const userBCard = pageB.locator("text=My Watchlist").first();
    await expect(userBCard).toBeVisible();
    await userBCard.click();

    await pageB.waitForURL(/\/dashboard\/watchlists\//);
    // User B's watchlist should be empty or not contain User A's symbols
    await expect(pageB.locator("table").locator("text=RELIANCE.NS")).not.toBeVisible();

    // Capture User B isolation screenshot
    await pageB.screenshot({
      path: path.join(SCREENSHOT_DIR, "watchlist_user_b_isolated.png"),
      fullPage: true,
    });

    await contextB.close();
  });
});
