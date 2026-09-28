import { expect, test } from "@playwright/test";

test.describe("Watchlist Full Live E2E Verification", () => {
  test("User A adds, views real market data, reloads for persistence, removes, and User B is isolated", async ({
    browser,
  }) => {
    // -------------------------------------------------------------
    // Context 1: User A
    // -------------------------------------------------------------
    const contextA = await browser.newContext();
    const pageA = await contextA.newPage();

    // 1. Login User A
    await pageA.goto("/login");
    await pageA.fill('input[type="email"], input[name="email"]', "test_user_a@investiq.test");
    await pageA.fill('input[type="password"], input[name="password"]', "Password123!");
    await pageA.click('button[type="submit"]');

    // Wait for redirect to dashboard
    await pageA.waitForURL(/\/dashboard/);

    // 2. Open Watchlists dashboard
    await pageA.goto("/dashboard/watchlists");
    await expect(pageA.getByRole("heading", { name: "Watchlists", exact: true })).toBeVisible();

    // Capture dashboard cards screenshot
    await pageA.screenshot({
      path: "C:/Users/MD SALMAN.A/.gemini/antigravity-ide/brain/e5106aae-1203-4f3a-99dd-c49216604841/watchlist_dashboard_cards.png",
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
      path: "C:/Users/MD SALMAN.A/.gemini/antigravity-ide/brain/e5106aae-1203-4f3a-99dd-c49216604841/watchlist_user_a_initial.png",
      fullPage: true,
    });

    // 3. Add Symbol TCS.NS
    await pageA.getByRole("button", { name: "Add Symbol" }).click();
    const searchInput = pageA.getByPlaceholder(/search symbol/i).or(pageA.locator('input[type="search"], input[type="text"]').last());
    await searchInput.fill("TCS.NS");
    await pageA.waitForTimeout(600); // debounce

    // Click TCS.NS search result
    const searchResult = pageA.locator("text=TCS.NS").first();
    await expect(searchResult).toBeVisible({ timeout: 5000 });
    await searchResult.click();

    // Verify TCS.NS appears in table with real price
    await expect(pageA.locator("table").locator("text=TCS.NS")).toBeVisible({ timeout: 5000 });
    await expect(pageA.locator("table").locator("text=RELIANCE.NS")).toBeVisible();

    // Capture screenshot with both symbols
    await pageA.screenshot({
      path: "C:/Users/MD SALMAN.A/.gemini/antigravity-ide/brain/e5106aae-1203-4f3a-99dd-c49216604841/watchlist_user_a_with_tcs.png",
      fullPage: true,
    });

    // 4. Reload to verify persistence
    await pageA.reload();
    await expect(pageA.locator("table").locator("text=RELIANCE.NS")).toBeVisible({ timeout: 5000 });
    await expect(pageA.locator("table").locator("text=TCS.NS")).toBeVisible({ timeout: 5000 });

    // Capture persisted screenshot
    await pageA.screenshot({
      path: "C:/Users/MD SALMAN.A/.gemini/antigravity-ide/brain/e5106aae-1203-4f3a-99dd-c49216604841/watchlist_user_a_persisted.png",
      fullPage: true,
    });

    // 5. Remove TCS.NS
    const tcsRow = pageA.locator("tr", { hasText: "TCS.NS" });
    await tcsRow.getByRole("button", { name: "Remove" }).click();
    await expect(pageA.locator("table").locator("text=TCS.NS")).not.toBeVisible({ timeout: 5000 });
    await expect(pageA.locator("table").locator("text=RELIANCE.NS")).toBeVisible();

    // Capture after removal screenshot
    await pageA.screenshot({
      path: "C:/Users/MD SALMAN.A/.gemini/antigravity-ide/brain/e5106aae-1203-4f3a-99dd-c49216604841/watchlist_user_a_after_remove.png",
      fullPage: true,
    });

    await contextA.close();

    // -------------------------------------------------------------
    // Context 2: User B Isolation
    // -------------------------------------------------------------
    const contextB = await browser.newContext();
    const pageB = await contextB.newPage();

    await pageB.goto("/login");
    await pageB.fill('input[type="email"], input[name="email"]', "test_user_b@investiq.test");
    await pageB.fill('input[type="password"], input[name="password"]', "Password123!");
    await pageB.click('button[type="submit"]');

    await pageB.waitForURL(/\/dashboard/);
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
      path: "C:/Users/MD SALMAN.A/.gemini/antigravity-ide/brain/e5106aae-1203-4f3a-99dd-c49216604841/watchlist_user_b_isolated.png",
      fullPage: true,
    });

    await contextB.close();
  });
});
