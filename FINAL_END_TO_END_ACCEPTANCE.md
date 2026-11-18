# INVEST IQ — Final End-to-End Acceptance Report (`v2.7.0`)

**Release:** `INVEST IQ TERMINAL V2.7.0`  
**Acceptance Date:** 2026-11-18 (IST)  
**Prior Scientific Checkpoint (Preserved):** `401d8af` (`v2.7.0-scientific-verified`)  
**Governance Mode:** `Research / Shadow Mode` (retained — no real-money trading)  
**Pre-Acceptance Backup:** `C:\md_salman\INVEST_IQ_BACKUPS\20261118_pre_final\` (`investiq_postgres.sql`, `models/`, `model_registry/`, `prediction_runs/`)  
**Companion Reports:** `FINAL_ML_VALIDATION.md` · `FINAL_SECURITY_VERIFICATION.md` · `FREE_INTERNET_DEPLOYMENT_GUIDE.md` · `FINAL_RELEASE_CHECKLIST.md`

---

## 1. Module-by-Module Acceptance Summary

| Phase / Module | Bugs Discovered During Audit | Corrections Made | Verification Status |
|---|---|---|---|
| **1. Baseline & Version Sync** | Stale `TERMINAL V2.4` labels across navbar/header/footer/legal pages; background `next dev` holding port `3000`. | Centralized version config in `apps/web/lib/app-version.ts` (`INVEST IQ TERMINAL V2.7.0`); stopped `next dev`; verified clean production `next start`. | **PASS** |
| **2. Public Landing Page** | Dead anchors (`#models`, `#about`), missing `/terms` & `/privacy` footer links, `"Zero guesswork"` & `"live portfolios"` claims, inaccurate 6-model consensus wording, SSR React #418 hydration error in `CyberMarketChart.tsx`. | Fixed anchors (`#ml-models`, `#why`), added `/terms` & `/privacy` links, aligned 4-model weights (`35%/30%/20%/15%`) + independent Prophet + auxiliary FinBERT, added `"Illustrative Static Examples"` badge, replaced `Math.random()`/`new Date()` in `CyberMarketChart.tsx` with deterministic Mulberry32 PRNG. | **PASS** (Desktop 1440px, Tablet 768px, Mobile 390px, 0 hydration/console errors) |
| **3. Auth & RBAC** | `smtp_email_service.py` hardcoded `http://localhost:3000` in reset links; `console_email_service.py` logged raw reset tokens; OAuth divider lacked explicit unconfigured label; BFF `Secure` cookie broke local HTTP gateway navigation on `127.0.0.1:8888`. | Wired `settings.frontend_url` in `smtp_email_service.py`; redacted tokens in `console_email_service.py`; labeled `OAuth SSO (Not Configured)`; set `secure: isHttps` honoring `X-Forwarded-Proto: https`. | **PASS** (5/5 admin ML routes return `403` for ordinary user; cross-user isolation `403`) |
| **4. Dashboard** | `MarketOverviewBar` displayed static index snapshots without live quote hydration and labeled `IIQ COMPOSITE` in `$` USD; `PortfolioIntelligenceSnapshot` used `"Flagship Quantitative Fund"`. | Hydrated live `^NSEI`/`^BSESN`/`^NSEBANK` quotes; labeled `IIQ COMPOSITE` as `Illustrative Composite` (`pts`); updated portfolio subtitle to `"Paper Trading Portfolio • Quoted Valuation"`. | **PASS** |
| **5. Markets Module** | Static prices on stock cards and `₹` currency prefix on `IIQ COMPOSITE` index card. | Hydrated live quotes via `useCurrentPrice` on `/markets` stock cards; fixed `IIQ COMPOSITE` display; verified clicking RELIANCE card routes to canonical `/markets/RELIANCE.NS` and TradingView fallback remains intact. | **PASS** |
| **6–8. AI Insights, ML Quality & MLOps** | Sub-baseline active classifiers (`RELIANCE.NS` XGBoost `18.75%` vs `52.73%`) needed explicit UI governance flagging; 7 legacy `ai-service` unit tests reflected pre-v2.7 formulas. | Added `Governance Flag: Below majority baseline (Research / Shadow Mode)` badge in `ModelStatus.tsx`; updated legacy tests to assert genuine v2.7 invariants (zero-lookahead `t+1` open drawdown, genuine mean FinBERT softmax, same-day prediction deduplication, FinBERT pretrained baseline). | **PASS** (`4/4 Full Ensemble` across all 5 core equities; `391/391` `ai-service` tests passed) |
| **9. FinBERT & News** | Verified automatic + manual sentiment isolation. | Verified `positive` (`94.87%`), `negative` (`96.64%`), `neutral` (`81.60%`) softmax and zero contamination of live `RELIANCE.NS` news feed (`-0.1184`). | **PASS** |
| **10. Portfolios & Paper Trading** | **Critical:** `POST /transactions` accepted `quantity=0`, `price=-10`, and `fees=-5` (`201`); PostgreSQL `instruments` table had `sector=NULL` (`"Unknown"` allocation); `PortfolioAnalyticsView` hardcoded `₹` for monetary VaR/CVaR; 6 mojibake Unicode strings (`â€”`, `â†’`) in `portfolios/page.tsx`. | Added strict Pydantic `Decimal` accounting validators (`qty > 0`, `price > 0`, `fees >= 0`) in `portfolio_dto.py`; populated genuine GICS/NSE sectors in PostgreSQL; fixed currency symbol & all 6 mojibake strings. | **PASS** (10-step deterministic test exact: `₹26,600` cash after buy, `150` shares, `₹650` realized gain, `₹95,600` cash, `HHI=10000` `highly_concentrated`, `Energy` sector, all invalid inputs rejected `422`) |
| **11. Watchlists** | Verified CRUD, persistence, duplicate prevention, and cross-user isolation. | No defects found. | **PASS** (`create=201`, `add=201`, `dup=409`, `cross_user=403`, `delete=204`) |
| **12. Alerts & Notifications** | **Critical:** `POST /alerts` accepted negative price threshold (`threshold=-5`, HTTP `201`). | Added strict threshold validator (`price > 0`, `0 <= rsi <= 100`) in `alert_dto.py`. | **PASS** (`neg_price=422`, `zero_price=422`, `bad_rsi=422`) |
| **13–15. UI/QA, Security & Free HTTPS Deployment** | Windows Hyper-V excluded port `8080`; browser API client defaulted to `http://localhost:8000` instead of same-origin behind a reverse proxy. | Added `getClientApiBaseUrl()` same-origin routing for REST + WSS WebSockets; built hardened Nginx reverse proxy (`infra/nginx/public-demo.conf` + `docker-compose.public-demo.yml` on `127.0.0.1:8888`) blocking `/docs`, `/redoc`, `/openapi.json`, `/api/v1/ml/*` with `403`; created Windows CMD scripts (`start_public_demo.cmd`, `start_cloudflare_tunnel.cmd`, `stop_public_demo.cmd`). | **PASS** (Local single-origin gateway + WebSocket + full Playwright E2E verified; public `trycloudflare.com` URL awaits owner installing `cloudflared`) |

---

## 2. Actual Final Automated Test Results (Non-Double-Counted)

| Suite | Scope | Passed | Failed | Skipped | Exit Code |
|---|---|---|---|---|---|
| **`core-api` Unit Pytest** | Auth, RBAC, Portfolio accounting, Risk/VaR/HHI, Watchlists, Alerts, Notifications, AI Proxy | **602** | `0` | `0` | `0` |
| **`ai-service` Unit Pytest** | Ensemble, TreeSHAP, Zero-Lookahead Backtesting, IST Reconciliation, Deduplication, Registry, FinBERT | **391** | `0` | `0` | `0` |
| **Frontend TypeScript (`tsc --noEmit`)** | Full Next.js 15 TypeScript strict typecheck | **0 errors** | `0` | `0` | `0` |
| **Frontend Vitest Unit Suite** | 45 test files (Auth, Dashboard, AI, Markets, Portfolio, Watchlists, Alerts, Realtime, App Version) | **201** | `0` | `0` | `0` |
| **Clean Next.js 15 Production Build** | `@investiq/web@2.7.0`, `.next` cleaned, 24/24 routes generated | **24/24** | `0` | `0` | `0` |
| **Backend Live Acceptance Probe** | 10-step deterministic accounting, invalid input rejections, HHI, sectors, RBAC `403`, Watchlists, Alerts, FinBERT | **PASS** | `0` | `0` | `0` |
| **Reverse-Proxy Gateway & WSS Smoke** | `http://127.0.0.1:8888` HTTP, `403` blocked routes, `X-Forwarded-Proto: https` cookie flags, live WebSocket | **PASS** | `0` | `0` | `0` |
| **Playwright E2E (`ai-insights-v2-verification`)** | Admin AI Insights full consistency + Ordinary user RBAC (through `127.0.0.1:8888`) | **2** | `0` | `0` | `0` |
| **Playwright E2E (`authenticated-full-journey`)** | Complete 10-stage authenticated user journey (through `127.0.0.1:8888`) | **1** | `0` | `0` | `0` |
| **Playwright E2E (`final-acceptance-journey`)** | Landing responsive (1440/768/390) + 0 hydration errors + full navbar SPA QA + canonical Markets click + Logout (through `127.0.0.1:8888`) | **2** | `0` | `0` | `0` |

---

## 3. Remaining Limitations & External Blockers

1. **External Blocker — `cloudflared` Not Installed Locally:** `cloudflared` is not installed in PATH on this host, so a live external `https://*.trycloudflare.com` URL has not been opened or externally tested yet. Once the project owner runs `winget install --id Cloudflare.cloudflared` and `scripts\start_cloudflare_tunnel.cmd`, the public HTTPS URL must be independently verified using the checklist in `FREE_INTERNET_DEPLOYMENT_GUIDE.md`.
2. **External Credentials (Optional):** External SMTP email delivery and Google/Apple/GitHub OAuth SSO require external credentials in `.env` (never committed); OAuth buttons are honestly labeled `OAuth SSO (Not Configured)` and console email mode redacts tokens.
3. **ML Governance (`Research / Shadow Mode`):** See `FINAL_ML_VALIDATION.md` — 4 of 5 walk-forward strategies remain net negative over the 2025–2026 drawdown window and several classifiers remain below majority baseline due to `sma_200` sample shrinkage; they are transparently flagged in the UI rather than masked.

