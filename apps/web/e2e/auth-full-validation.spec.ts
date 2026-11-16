import { existsSync } from "node:fs";
import { expect, test } from "@playwright/test";

/**
 * Full authentication E2E validation, post-BFF-cookie-implementation.
 * Verifies the checklist: register, login, dashboard access, refresh
 * token (httpOnly cookie), logout, browser refresh (session persists),
 * protected routes, expired access token, refresh flow, middleware.
 */

const EMAIL = `auth-bff-${Date.now()}@investiq.local`;
const PASSWORD = "TestPass123!";
const FULL_NAME = "Auth BFF Test";

const CORE_API_URL =
  process.env.CORE_API_URL || process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8005";
const PGDATABASE = process.env.PGDATABASE || "investiq_test";
const PGHOST = process.env.PGHOST || "localhost";
const PGPORT = process.env.PGPORT || "5432";
const PGUSER = process.env.PGUSER || "postgres";
const PGPASSWORD = process.env.PGPASSWORD || "postgres";

function resolvePsqlCommand(): string {
  if (process.env.PSQL_PATH && existsSync(process.env.PSQL_PATH)) {
    return process.env.PSQL_PATH;
  }
  const localdevPsql = "C:\\md_salman\\INVEST_IQ\\.localdev\\postgres\\pgsql\\bin\\psql.exe";
  if (existsSync(localdevPsql)) {
    return localdevPsql;
  }
  return "psql";
}

test.describe.serial("Full authentication E2E validation (BFF cookie architecture)", () => {
  test("register", async ({ page }) => {
    await page.goto("/register");
    await page.locator('form[data-hydrated="true"]').waitFor();

    await page.getByLabel("Full name").fill(FULL_NAME);
    await page.getByLabel("Email").fill(EMAIL);
    await page.getByLabel("Password", { exact: true }).fill(PASSWORD);
    await page.getByLabel("Confirm password").fill(PASSWORD);

    const [response] = await Promise.all([
      page.waitForResponse(
        (res) => res.url().includes("/auth/register") && res.request().method() === "POST",
        { timeout: 15_000 }
      ),
      page.getByRole("button", { name: /create account/i }).click(),
    ]);

    console.log("RESULT_register_status:", response.status());
    expect(response.status()).toBe(201);
  });

  test("[setup] mark email verified via direct DB update (no email service in this dev environment)", async () => {
    if (PGDATABASE !== "investiq_test") {
      throw new Error(
        `Safety safeguard triggered: PGDATABASE is set to '${PGDATABASE}'. Database-mutating tests are strictly prohibited from running against any database other than 'investiq_test'.`
      );
    }
    const { execSync } = await import("node:child_process");
    const query = `UPDATE users SET email_verified_at = now() WHERE email = '${EMAIL}';`;

    try {
      execSync(`docker exec investiq-postgres psql -U ${PGUSER} -d ${PGDATABASE} -c "${query}"`, {
        stdio: "pipe",
      });
    } catch {
      const psqlBinary = resolvePsqlCommand();
      execSync(
        `$env:PGPASSWORD='${PGPASSWORD}'; & '${psqlBinary}' -h ${PGHOST} -p ${PGPORT} -U ${PGUSER} -d ${PGDATABASE} -c "${query}"`,
        { shell: "powershell.exe", stdio: "pipe" }
      );
    }
  });

  test("login + JWT access token in response + refresh token as HttpOnly cookie (not in response body)", async ({
    page,
  }) => {
    await page.goto("/login");
    await page.locator('form[data-hydrated="true"]').waitFor();

    await page.getByLabel("Email").fill(EMAIL);
    await page.getByLabel("Password", { exact: true }).fill(PASSWORD);

    const [loginResponse] = await Promise.all([
      page.waitForResponse(
        (res) => res.url().includes("/api/bff/login") && res.request().method() === "POST",
        { timeout: 15_000 }
      ),
      page.getByRole("button", { name: /sign in|log in/i }).click(),
    ]);

    expect(loginResponse.status()).toBe(200);

    const bodyText = await loginResponse.text().catch(() => "{}");
    const parsedBody = JSON.parse(bodyText) as Record<string, unknown>;
    expect(parsedBody.access_token).toBeTruthy();
    // The refresh token must NEVER appear in the JSON response body —
    // it should only ever exist as the httpOnly cookie.
    expect(parsedBody.refresh_token).toBeUndefined();

    const cookies = await page.context().cookies();
    const refreshCookie = cookies.find((c) => c.name === "investiq_refresh_token");
    console.log(
      "RESULT_refresh_cookie:",
      JSON.stringify({
        name: refreshCookie?.name,
        httpOnly: refreshCookie?.httpOnly,
        sameSite: refreshCookie?.sameSite,
        domain: refreshCookie?.domain,
        path: refreshCookie?.path,
        present: Boolean(refreshCookie?.value),
      })
    );
    expect(refreshCookie).toBeTruthy();
    expect(refreshCookie?.httpOnly).toBe(true);
    expect(refreshCookie?.sameSite).toBe("Strict");
  });

  test("dashboard access after login (client-side navigation, matching real user behavior)", async ({
    page,
  }) => {
    await page.goto("/login");
    await page.locator('form[data-hydrated="true"]').waitFor();

    await page.getByLabel("Email").fill(EMAIL);
    await page.getByLabel("Password", { exact: true }).fill(PASSWORD);
    await page.getByRole("button", { name: /sign in|log in/i }).click();
    // LoginForm's onSuccess calls router.push (SPA navigation) —
    // wait for the resulting URL rather than forcing our own navigation.
    await page.waitForURL(/\/dashboard/, { timeout: 8000 });
    console.log("RESULT_dashboard_url:", page.url());
    expect(page.url()).toContain("/dashboard");
    expect(page.url()).not.toContain("/login");
  });

  test("browser refresh: session persists on a full page reload (the actual bug this BFF implementation fixes)", async ({
    page,
  }) => {
    await page.goto("/login");
    await page.locator('form[data-hydrated="true"]').waitFor();

    await page.getByLabel("Email").fill(EMAIL);
    await page.getByLabel("Password", { exact: true }).fill(PASSWORD);
    await page.getByRole("button", { name: /sign in|log in/i }).click();
    await page.waitForURL(/\/dashboard/, { timeout: 8000 });

    // Full hard reload — this is exactly what previously logged the user
    // out (useAuthStore is in-memory-only) and is exactly what
    // useSilentSessionBootstrap + the BFF cookie now fix.
    await page.reload({ waitUntil: "networkidle" });
    await page.waitForTimeout(2000);
    console.log("RESULT_url_after_reload:", page.url());
    expect(page.url()).not.toContain("/login");
    expect(page.url()).toContain("/dashboard");
  });

  test("protected routes: unauthenticated user is redirected by middleware (server-side, cookie-based)", async ({
    browser,
  }) => {
    // Fresh, cookie-less browser context — simulates a visitor who has
    // never logged in, hitting middleware.ts's server-side gate directly.
    const context = await browser.newContext();
    const page = await context.newPage();
    await page.goto("/dashboard/portfolios", { waitUntil: "networkidle" });
    console.log("RESULT_protected_route_url:", page.url());
    expect(page.url()).toContain("/login");
    expect(page.url()).toContain("redirectTo");
    await context.close();
  });

  test("logout clears the HttpOnly cookie and dashboard becomes unreachable again", async ({
    page,
  }) => {
    await page.goto("/login");
    await page.locator('form[data-hydrated="true"]').waitFor();

    await page.getByLabel("Email").fill(EMAIL);
    await page.getByLabel("Password", { exact: true }).fill(PASSWORD);
    await page.getByRole("button", { name: /sign in|log in/i }).click();
    await page.waitForURL(/\/dashboard/, { timeout: 8000 });

    const cookiesBeforeLogout = await page.context().cookies();
    expect(cookiesBeforeLogout.find((c) => c.name === "investiq_refresh_token")).toBeTruthy();

    const logoutButton = page.getByRole("button", { name: /disconnect|log ?out|sign ?out/i }).first();
    await logoutButton.click();
    await page.waitForURL(/\/login/, { timeout: 8000 });

    const cookiesAfterLogout = await page.context().cookies();
    const refreshCookieAfterLogout = cookiesAfterLogout.find(
      (c) => c.name === "investiq_refresh_token"
    );
    console.log("RESULT_cookie_after_logout:", JSON.stringify(refreshCookieAfterLogout));
    expect(refreshCookieAfterLogout).toBeUndefined();

    // Middleware must now reject dashboard access again (server-side,
    // cookie-based — not just the client-side store having cleared).
    await page.goto("/dashboard/portfolios", { waitUntil: "networkidle" });
    console.log("RESULT_url_after_logout_dashboard_attempt:", page.url());
    expect(page.url()).toContain("/login");
  });

  test("refresh flow: rotation + old token rejected + expired/garbage access token rejected by core-api", async ({
    request,
  }) => {
    const loginResp = await request.post(`${CORE_API_URL}/api/v1/auth/login`, {
      data: { email: EMAIL, password: PASSWORD },
    });
    expect(loginResp.status()).toBe(200);
    const loginBody = (await loginResp.json()) as { refresh_token: string };
    const firstRefreshToken = loginBody.refresh_token;

    const refreshResp = await request.post(`${CORE_API_URL}/api/v1/auth/refresh`, {
      data: { refresh_token: firstRefreshToken },
    });
    expect(refreshResp.status()).toBe(200);
    const refreshBody = (await refreshResp.json()) as { refresh_token: string };
    console.log("RESULT_rotation_differs:", firstRefreshToken !== refreshBody.refresh_token);
    expect(refreshBody.refresh_token).not.toBe(firstRefreshToken);

    const reuseResp = await request.post(`${CORE_API_URL}/api/v1/auth/refresh`, {
      data: { refresh_token: firstRefreshToken },
    });
    console.log("RESULT_old_token_reuse_status:", reuseResp.status());
    expect(reuseResp.status()).toBe(401);

    const expiredLikeToken =
      "eyJhbGciOiJIUzI1NiIsImtpZCI6ImRlZmF1bHQiLCJ0eXAiOiJKV1QifQ." +
      Buffer.from(
        JSON.stringify({
          sub: "00000000-0000-0000-0000-000000000000",
          role: "user",
          token_version: 0,
          iat: 1000000000,
          exp: 1000000001,
          jti: "00000000-0000-0000-0000-000000000000",
        })
      ).toString("base64url") +
      ".invalidsignature";
    const expiredResp = await request.get(`${CORE_API_URL}/api/v1/portfolios`, {
      headers: { Authorization: `Bearer ${expiredLikeToken}` },
    });
    console.log("RESULT_expired_token_status:", expiredResp.status());
    expect(expiredResp.status()).toBe(401);
  });
});
