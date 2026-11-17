# INVEST IQ — Final Verified Project Status Report

**Project Title**: INVEST IQ: An Intelligent Stock Market Prediction System Using Hybrid Machine Learning and Sentiment Analysis for Investment Decision Support  
**Degree / Institution**: Bachelor of Engineering (B.E.) — Final-Year Major Project, Visvesvaraya Technological University (VTU)  
**Report Date**: 2026-11-16  
**Auditor**: Autonomous Principal Engineering Team  
**Evaluation Standard**: Strict Ground-Truth Evidence (No Fabricated Metrics or Unverified Claims)  

---

## 1. System Engineering Status Classification Table

Every subsystem, component, algorithm, and capability is classified under one of the five mandatory evaluation tiers:
1. `VERIFIED AND PASSED`
2. `IMPLEMENTED BUT UNTESTED`
3. `FAILED`
4. `BLOCKED`
5. `NOT IMPLEMENTED`

| Subsystem / Feature | Classification Status | Verification Evidence / Details | Notes |
|---|---|---|---|
| **Next.js Production Build** | **VERIFIED AND PASSED** | `pnpm --filter @investiq/web build` passed with exit code 0; 23 routes compiled; `.next` build artifacts verified | Root cause of earlier EPERM (Windows sandbox filter driver) resolved via elevated process |
| **Frontend Static Type Safety** | **VERIFIED AND PASSED** | `pnpm --filter @investiq/web typecheck` passed with 0 errors across ~28,000 LOC TypeScript | Strict compiler settings enforced |
| **Frontend Unit & Component Tests** | **VERIFIED AND PASSED** | 196 passed across 43 test suites in 46.15s (`vitest run`) | Covers UI atoms, layouts, forms, state stores |
| **Shared UI Package Tests** | **VERIFIED AND PASSED** | 4 passed out of 4 tests in 0.98s (`@investiq/ui`) | Button, Badge, Card components verified |
| **Core API Domain Unit Tests** | **VERIFIED AND PASSED** | 173 passed out of 173 tests in 0.52s inside Docker container | Pure domain entities, value objects, invariants |
| **Core API Application Unit Tests** | **VERIFIED AND PASSED** | 196 passed out of 196 tests in 15.03s inside Docker container | Use cases for auth, portfolio, market data, alerts, watchlists |
| **AI Service Domain Unit Tests** | **VERIFIED AND PASSED** | 23 passed out of 23 tests in 0.09s inside container | Feature engineering, rolling calculations, decision logic |
| **AI Service FinBERT Tests** | **VERIFIED AND PASSED** | 4 passed out of 4 tests in 22.64s (`test_sentiment_analysis_use_case.py`) | Offline pipeline initialization and classification verified |
| **Stock-Specific Model Loading (5 Indian)** | **VERIFIED AND PASSED** | 25 distinct model weight files verified on disk and loaded in memory (RELIANCE, TCS, INFY, HDFC, ICICI) | LSTM (.pt), ARIMA (.pkl), RF (.pkl), XGBoost (.pkl), Prophet (.pkl) |
| **AAPL Benchmark Model Loading** | **VERIFIED AND PASSED** | 5 model weight files verified on disk (`data/models/aapl_*`) | Total on-disk model artifacts = 30 files |
| **Live Multi-Stock ML Inference** | **VERIFIED AND PASSED** | `verify_all_predictions.py` executed in `investiq-ai-service` container with exit code 0 | Real forecasts, consensus, and verdicts generated for all 5 Indian equities |
| **Continuous Price Ensemble (1d/7d/30d)** | **VERIFIED AND PASSED** | Weighted continuous ensemble: LSTM (58.82%) + ARIMA (41.18%) verified | RELIANCE: 1167.00, TCS: 2074.18, INFY: 1034.18, HDFC: 1678.50, ICICI: 1310.93 |
| **Directional Consensus Probability** | **VERIFIED AND PASSED** | Weighted 4-model consensus: LSTM 20%, ARIMA 15%, RF 30%, XGBoost 35% verified | Output calibrated probabilities P(UP): 0.4072 to 0.4674 |
| **Conviction Delta & Verdict Assignment** | **VERIFIED AND PASSED** | $\Delta = P - 0.50$; deadband $[-0.10, +0.10]$ strictly enforced | All 5 stocks assigned disciplined HOLD verdicts |
| **Dispersion Confidence Penalty** | **VERIFIED AND PASSED** | Model probability variance penalized nominal confidence | Confidences: 6.47% (RELIANCE) to 18.15% (HDFC) |
| **FinBERT NLP Sentiment Execution** | **VERIFIED AND PASSED** | ProsusAI/finbert evaluated live headlines; produced scores +0.9482 to +0.9566 | Successfully decoupled from numerical voting |
| **TreeSHAP Explainability Extraction** | **VERIFIED AND PASSED** | `shap.TreeExplainer` computed exact Shapley values for top technical indicators | Top drivers extracted: OBV, MACD, ADX, VWAP |
| **Browser E2E: Home Route** | **VERIFIED AND PASSED** | Playwright Chromium headless verified page hydration & rendering (5.3s) | [home.spec.ts](file:///c:/md_salman/INVEST_IQ/apps/web/e2e/home.spec.ts) passed |
| **Browser E2E: Auth Pages** | **VERIFIED AND PASSED** | Playwright Chromium verified 7 checks (login, register, forgot-pw, reset-pw) (59.4s) | [auth.spec.ts](file:///c:/md_salman/INVEST_IQ/apps/web/e2e/auth.spec.ts) passed |
| **Browser E2E: Public Markets Routes** | **VERIFIED AND PASSED** | Playwright Chromium verified 5 checks (`/markets`, search, `/markets/[symbol]`) (1.2m) | [markets.spec.ts](file:///c:/md_salman/INVEST_IQ/apps/web/e2e/markets.spec.ts) passed |
| **Browser E2E: Dashboard Route Guards** | **VERIFIED AND PASSED** | Playwright Chromium verified 8 checks for `/dashboard/*` redirecting to login | `ai.spec.ts`, `portfolio.spec.ts`, `watchlist.spec.ts`, etc. passed |
| **Portfolio Average Cost Basis Engine** | **VERIFIED AND PASSED** | 103 portfolio tests in Docker verified cost-basis invariants, transactions, ledger | Append-only transaction ledger enforced |
| **Argon2id & JWT Authentication** | **VERIFIED AND PASSED** | Argon2id hasher (time_cost=3, mem=64MB), JWT claims, Redis blacklist verified | Unit tests in Docker passed |
| **Full-Stack Authenticated Browser Flow** | **IMPLEMENTED BUT UNTESTED** | Frontend auth hooks and backend auth routers implemented; automated E2E tests in repo test client-side validation | End-to-end multi-step registration $\to$ login session roundtrip in browser automated via mock client, live browser test not automated in CI |
| **Intraday Tick Streaming (<1s)** | **IMPLEMENTED BUT UNTESTED** | WebSocket streaming polling service implemented in Core API | Tested at 5s polling interval; true sub-second tick streaming untested |
| **Dynamic Testcontainers Integration** | **BLOCKED** | Tests decorated with `@pytest.mark.integration` require spinning up dynamic nested containers | Bypassed by configuration (`-m 'not integration'`) to protect database |
| **Standalone Value at Risk (VaR) Engine** | **NOT IMPLEMENTED** | Mentioned in theoretical financial literature review in report | Core-API implements portfolio P&L and cost basis, not a standalone VaR service |
| **Prophet Short-Term Consensus Weight** | **NOT IMPLEMENTED (BY DESIGN)**| Serialized on disk, but assigned 0.00 weight in continuous price consensus | Scientifically justified: avoids lag distortion on 1-day forecasts |
| **Automated Live Financial Broker Trading**| **NOT IMPLEMENTED (BY DESIGN)**| Educational paper-trading decision support system only | Real SEBI brokerage execution intentionally excluded for academic safety |

---

## 2. Summary of Verified Evidence

- **Total Deduplicated Unit Tests Passed**: **596 tests** (369 core-api + 27 ai-service + 4 ui + 196 web).
- **TypeScript Static Compilation**: **0 errors** across ~28,000 lines of code.
- **Production Build**: Next.js 15 App Router compiled **23 static & dynamic routes with exit code 0**.
- **Real Multi-Stock Inference**: Executed live across all 5 Indian equities in `investiq-ai-service` container with **exit code 0**.
- **Browser Automation Checks**: **21 Playwright checks** passed in Chromium headless.
- **Active Running Containers**: `investiq-core-api` (healthy, port 8000), `investiq-ai-service` (healthy, port 8001), `investiq-postgres` (port 5432), `investiq-redis` (port 6379), `investiq-web` (port 3000).
