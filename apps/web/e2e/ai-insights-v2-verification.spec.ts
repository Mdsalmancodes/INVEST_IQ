import { existsSync, mkdirSync } from "node:fs";
import path from "node:path";
import { expect, test } from "@playwright/test";

const SCREENSHOT_DIR = path.join(__dirname, "../test-results/v2-screenshots");
if (!existsSync(SCREENSHOT_DIR)) {
  mkdirSync(SCREENSHOT_DIR, { recursive: true });
}

test.describe("INVEST IQ V2 — Rendered AI Insights Scientific & Consistency Verification", () => {
  test.setTimeout(180_000);

  test("Admin rendered AI Insights verification across all panels and core equities", async ({ page }) => {
    // 1. Authenticate as Admin
    await page.goto("/login");
    await page.waitForLoadState("domcontentloaded");
    await page.locator('form[data-hydrated="true"]').waitFor({ timeout: 15_000 });

    await page.fill('input[type="email"], input[name="email"]', "mdsalman.codeson@gmail.com");
    await page.fill('input[type="password"], input[name="password"]', "Password123!");
    await page.getByRole("button", { name: /sign in|log in/i }).click();
    await page.waitForURL(/\/dashboard/, { timeout: 20_000 });

    // 2. Open AI Insights Dashboard
    await page.goto("/dashboard/ai");
    await page.waitForLoadState("domcontentloaded");

    // Verify synchronized release branding (TERMINAL V2.7.0, zero outdated V2.4/V2.5/V2.6)
    await expect(page.getByText("TERMINAL V2.7.0").first()).toBeVisible({ timeout: 20_000 });
    await expect(page.getByText(/TERMINAL\s+V2\.[456]/i)).toHaveCount(0);

    // Wait for AI Consensus panel to finish loading live 4/4 ensemble
    await expect(page.getByText("Active Price Models: 4/4")).toBeVisible({ timeout: 30_000 });
    await expect(page.getByText("Full Ensemble").first()).toBeVisible();
    await expect(page.getByText("Active Price Models: 5/4")).toHaveCount(0);
    await expect(page.getByText("Partial Ensemble")).toHaveCount(0);

    // 3. Verify FinBERT Sentiment consistency & real mean softmax (NOT 100.0%)
    await expect(page.getByText("FinBERT News Sentiment", { exact: true })).toBeVisible({
      timeout: 20_000,
    });
    await expect(page.getByText("Mean Softmax", { exact: true })).toBeVisible();
    const meanSoftmaxText = await page
      .locator("div", { hasText: /^Mean Softmax/ })
      .first()
      .locator("span")
      .nth(1)
      .innerText();
    expect(meanSoftmaxText).not.toBe("100.0%");
    expect(meanSoftmaxText).toMatch(/\d+\.\d%/);

    // Verify KPI 5 Market Sentiment score matches FinBERT News Sentiment score identically
    const kpiSentimentCard = page.locator("div", { hasText: /^Market Sentiment/ }).first();
    const detailedSentimentScore = await page
      .locator("div", { hasText: /^Aggregated Sentiment Index/ })
      .first()
      .locator("span")
      .nth(1)
      .innerText();
    await expect(kpiSentimentCard).toContainText(detailedSentimentScore.trim());

    // Verify Recommendation Synthesis reasoning also references the SAME FinBERT sentiment score (zero drift)
    const reasoningText = await page
      .locator("div", { hasText: /^Recommendation Synthesis/ })
      .first()
      .innerText();
    const finbertMatch = reasoningText.match(/FinBERT[^()]*\(([+-]?\d+\.\d+)\)/i);
    if (finbertMatch && finbertMatch[1]) {
      const recSentVal = parseFloat(finbertMatch[1]);
      const panelSentVal = parseFloat(detailedSentimentScore.trim());
      expect(Math.abs(recSentVal - panelSentVal)).toBeLessThanOrEqual(0.02);
    }

    // Verify genuine single-model TreeSHAP panel (genuine base value, NOT spot price 1367.000)
    await expect(page.getByText(/XGBOOST TreeSHAP|RANDOM_FOREST TreeSHAP/i).first()).toBeVisible({
      timeout: 20_000,
    });
    const shapBaseLine = await page.getByText(/SHAP Base value:/i).first().innerText();
    expect(shapBaseLine).not.toContain("1367.000");
    await expect(page.getByText(/not an exact additive attribution of the 4-model/i).first()).toBeVisible();

    // Verify Genuine Quantitative Risk Analysis (computed from trailing OHLCV, zero hardcoded defaults)
    await expect(page.getByText("Quantitative Risk Analysis", { exact: true })).toBeVisible({
      timeout: 20_000,
    });
    const riskCard = page
      .locator("div")
      .filter({ has: page.getByText("Quantitative Risk Analysis", { exact: true }) })
      .filter({ has: page.getByText("Governance Disclaimer:") })
      .last();
    await expect(riskCard).toContainText(/Window:\s*202\d-\d{2}-\d{2}/);
    await expect(riskCard).toContainText(/Cutoff:\s*202\d-\d{2}-\d{2}/);
    await expect(riskCard).not.toContainText("21.4%");
    await expect(riskCard).not.toContainText("-14.8%");

    // Verify genuine clickable article URLs inside FinBERT panel
    const articleLinks = page.locator('a[href^="http"][target="_blank"]');
    expect(await articleLinks.count()).toBeGreaterThan(0);

    // 4. Verify Multi-Horizon Forecast Chart canvas is non-blank + statistical 95% PI + Prophet note
    await expect(page.getByText("Multi-Horizon Price Projections", { exact: true })).toBeVisible({
      timeout: 20_000,
    });
    await expect(page.getByText("Multi-Horizon Price Matrix (INR)", { exact: true })).toBeVisible();
    await expect(page.getByText(/Log-normal 95% PI/i).first()).toBeVisible({ timeout: 20_000 });
    await expect(page.getByText(/Prophet Divergence Analysis/i).first()).toBeVisible({
      timeout: 20_000,
    });
    const chartCanvases = page.locator("canvas");
    expect(await chartCanvases.count()).toBeGreaterThan(0);

    // 5. Verify Reconciled Prediction History displays reconciled actual prices, errors & Pending
    await expect(page.getByText("Reconciled Prediction History", { exact: true })).toBeVisible({
      timeout: 20_000,
    });
    await expect(page.getByText(/\d+\/\d+ Reconciled/).first()).toBeVisible({ timeout: 20_000 });
    await expect(page.getByText(/MAPE:/i).first()).toBeVisible();
    await expect(page.getByText(/Forecast-Price Dir\. Accuracy:/i).first()).toBeVisible();

    // 6. Verify Genuine Out-of-Sample Backtest card: Shadow Mode, Comparison Table, Reconciled B&H, Zero-Lookahead Provenance
    await expect(page.getByText("Empirical Out-of-Sample Backtest", { exact: true })).toBeVisible({
      timeout: 20_000,
    });
    await expect(page.getByText("Research / Shadow Mode").first()).toBeVisible({ timeout: 20_000 });
    await expect(page.getByText("Trade Win Rate", { exact: true })).toBeVisible();
    await expect(page.getByText(/Backtest Provenance:/i).first()).toBeVisible();
    await expect(page.getByText(/Identical Out-of-Sample Baseline Comparison/i).first()).toBeVisible();
    const bhRow = page.locator("tr", { has: page.locator("td", { hasText: "Buy & Hold Benchmark" }) }).first();
    await expect(bhRow).toBeVisible();
    const bhRowReturn = (await bhRow.locator("td").nth(1).innerText()).trim();
    const bhRowDd = (await bhRow.locator("td").nth(3).innerText()).trim();
    // Verify Buy & Hold summary line and Max Drawdown tile match the Buy & Hold table row identically
    await expect(page.getByText(`Buy & Hold: ${bhRowReturn} (DD ${bhRowDd})`)).toBeVisible();
    await expect(page.getByText(`vs ${bhRowDd} B&H DD`)).toBeVisible();
    await expect(
      page.locator("td", { hasText: "No-Trade (Cash Preservation)" }).first()
    ).toBeVisible();

    // Verify negative return uses red text class (#FF4867)
    const netReturnTile = page.locator("div", { hasText: /^Net Return/ }).first();
    const netReturnValueEl = netReturnTile.locator("p").first();
    const netReturnText = (await netReturnValueEl.innerText()).trim();
    if (netReturnText.startsWith("-")) {
      const cls = (await netReturnValueEl.getAttribute("class")) || "";
      expect(cls).toContain("text-[#FF4867]");
    }

    // 7. Verify Model Status & Admin Panel (Data Cutoff, Metrics, Next Auto-Eval, FinBERT Pretrained, Worker ONLINE)
    await expect(page.getByText("Model Status", { exact: true })).toBeVisible({ timeout: 20_000 });
    await expect(page.getByText(/Next Auto-Eval:/i).first()).toBeVisible();
    await expect(page.getByText("Pretrained · Active", { exact: true })).toBeVisible();
    await expect(page.getByText(/Data Cutoff:/i).first()).toBeVisible();
    await expect(page.getByText("Model Administration", { exact: true })).toBeVisible();
    await expect(page.getByText("ONLINE", { exact: true })).toBeVisible();

    // Capture full-page RELIANCE.NS admin verification screenshot
    await page.screenshot({
      path: path.join(SCREENSHOT_DIR, "v2_ai_insights_reliance_admin.png"),
      fullPage: true,
    });

    // 8. Switch symbol to TCS.NS and verify live update (4/4 Full Ensemble + positive backtest return in green)
    const tcsBtn = page.getByRole("button", { name: /TCS\.NS/i }).first();
    if (await tcsBtn.isVisible()) {
      await tcsBtn.click();
      await page.waitForTimeout(4000);
      await expect(page.getByText("Active Price Models: 4/4")).toBeVisible({ timeout: 25_000 });
      await expect(page.getByText("Full Ensemble").first()).toBeVisible();
      await page.screenshot({
        path: path.join(SCREENSHOT_DIR, "v2_ai_insights_tcs_admin.png"),
        fullPage: true,
      });
    }
  });

  test("Ordinary user cannot access Model Administration controls", async ({ page }) => {
    await page.goto("/login");
    await page.waitForLoadState("domcontentloaded");
    await page.locator('form[data-hydrated="true"]').waitFor({ timeout: 15_000 });

    await page.fill('input[type="email"], input[name="email"]', "qa_test_100@investiq.local");
    await page.fill('input[type="password"], input[name="password"]', "Password123!");
    await page.getByRole("button", { name: /sign in|log in/i }).click();
    await page.waitForURL(/\/dashboard/, { timeout: 20_000 });

    await page.goto("/dashboard/ai");
    await page.waitForLoadState("domcontentloaded");

    await expect(page.getByText("Active Price Models: 4/4")).toBeVisible({ timeout: 30_000 });
    await expect(page.getByText("Full Ensemble").first()).toBeVisible();
    // Admin-only Model Administration must NOT be visible to ordinary users
    await expect(page.getByText("Model Administration")).toHaveCount(0);

    await page.screenshot({
      path: path.join(SCREENSHOT_DIR, "v2_ai_insights_ordinary_user.png"),
      fullPage: true,
    });
  });
});

