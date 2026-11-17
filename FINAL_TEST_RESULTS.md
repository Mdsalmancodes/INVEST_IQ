# INVEST IQ — Reconciled Automated Test Results & Verification Log

**Project Title**: INVEST IQ: An Intelligent Stock Market Prediction System Using Hybrid Machine Learning and Sentiment Analysis for Investment Decision Support  
**Evaluation Date**: 2026-11-16  
**Test Frameworks**: Pytest 9.2.0 (inside Docker Linux), Vitest 2.1.8, Playwright 1.48.2 (Chromium Headless), TypeScript 5.6.3 (`tsc`)  
**Status**: **STRICTLY RECONCILED (Zero Double-Counting, Verified Against Ground-Truth Logs)**  

---

## 1. Executive Reconciliation & Deduplicated Test Audit

Earlier preliminary logs inadvertently summed subsets of domain tests (such as portfolio and market-data sub-suites) alongside the total domain suite, and conflated static type checks with automated unit tests. 

This document establishes the **authoritative, non-overlapping, deduplicated test count** verified by terminal execution logs.

### Deduplicated Test Breakdown by Subsystem

| Test Category / Subsystem | Execution Harness / Environment | Total Executed | Passed | Failed | Skipped / Unexecuted | Pass Rate | Execution Duration |
|---|---|---|---|---|---|---|---|
| **Core API Domain Unit Tests** | Pytest 9.2.0 (`investiq-core-api` Docker) | 173 | 173 | 0 | 0 | **100%** | 0.52s |
| **Core API Application Unit Tests** | Pytest 9.2.0 (`investiq-core-api` Docker) | 200 | 200 | 0 | 0 | **100%** | 9.81s |
| **AI Service Domain Unit Tests** | Pytest 9.1.1 (Linux container / Python 3.11) | 23 | 23 | 0 | 0 | **100%** | 0.09s |
| **AI Service FinBERT Sentiment Tests** | Pytest 9.1.1 (`test_sentiment_analysis_use_case.py`) | 4 | 4 | 0 | 0 | **100%** | 22.64s |
| **Shared UI Package Tests (`@investiq/ui`)** | Vitest 2.1.8 (`packages/ui`) | 4 | 4 | 0 | 0 | **100%** | 0.98s |
| **Frontend Web Unit Tests (`@investiq/web`)** | Vitest 2.1.8 (`apps/web` across 43 test suites) | 196 | 196 | 0 | 0 | **100%** | 49.60s |
| **TOTAL DEDUPLICATED UNIT TESTS** | **Unit Test Suites Across All Services** | **600** | **600** | **0** | **0** | **100.0%** | **~85s** |

---

## 2. Browser E2E, Static Type Checking, and Model Inference Verification (Distinct Categories)

To prevent conflation, the following verification runs are tracked separately from automated unit tests:

| Verification Category | Target Scope | Tool / Method | Result / Evidence | Status |
|---|---|---|---|---|
| **Frontend Production Build** | Next.js 15 App Router (`apps/web`) | `pnpm --filter @investiq/web build` | 23 static & dynamic routes compiled | **PASSED (Exit 0)** |
| **Frontend Static Type Safety** | ~28,000 LOC TypeScript (`apps/web`) | `tsc --noEmit` | 0 errors | **PASSED (Exit 0)** |
| **Browser E2E: Home Route** | `http://localhost:3000/` | Playwright (`e2e/home.spec.ts`) | 1 check passed in 5.3s | **PASSED** |
| **Browser E2E: Auth Pages** | Login, Register, Forgot Password, Reset | Playwright (`e2e/auth.spec.ts`) | 7 checks passed in 59.4s | **PASSED** |
| **Browser E2E: Public Markets** | `/markets`, Search, `/markets/[symbol]` | Playwright (`e2e/markets.spec.ts`) | 5 checks passed in 1.2m | **PASSED** |
| **Browser E2E: Dashboard Guards** | `/dashboard/ai`, `/portfolios`, etc. | Playwright (`ai`, `portfolio`, `alerts`) | 8 checks passed | **PASSED** |
| **Multi-Stock Model Inference** | 5 Indian Equities (`RELIANCE.NS`, etc.) | `verify_all_predictions.py` | 5/5 stocks executed genuine inference | **PASSED (Exit 0)** |

---

## 3. Detailed Inventory of the 373 Core-API Tests (Executed in Docker)

Executed via: `docker exec investiq-core-api pytest tests/unit/domain tests/unit/application` (Exit code 0, Duration: 10.33s).

### Domain Layer (173 Tests):
- `tests/unit/domain/alerts/test_entities.py`: 24 passed
- `tests/unit/domain/market_data/test_entities.py`: 28 passed
- `tests/unit/domain/notifications/test_entities.py`: 10 passed
- `tests/unit/domain/portfolio/test_entities.py`: 29 passed
- `tests/unit/domain/portfolio/test_value_objects.py`: 26 passed
- `tests/unit/domain/test_refresh_token_entity.py`: 5 passed
- `tests/unit/domain/test_user_entity.py`: 9 passed
- `tests/unit/domain/test_value_objects.py`: 18 passed
- `tests/unit/domain/watchlist/test_entities.py`: 24 passed
*Domain Subtotal*: **173 passed**

### Application Layer (200 Tests):
- `tests/unit/application/alerts/test_evaluate_alerts_use_case.py`: 13 passed
- `tests/unit/application/alerts/test_use_cases.py`: 14 passed
- `tests/unit/application/market_data/test_get_market_status_use_case.py`: 6 passed
- `tests/unit/application/market_data/test_provider_router.py`: 9 passed
- `tests/unit/application/market_data/test_use_cases.py`: 10 passed
- `tests/unit/application/market_data/test_validation_service.py`: 15 passed
- `tests/unit/application/notifications/test_use_cases.py`: 12 passed
- `tests/unit/application/portfolio/test_calculation_service.py`: 24 passed
- `tests/unit/application/portfolio/test_risk_calculation_service.py`: 4 passed (VaR, Parametric VaR, CVaR, Volatility)
- `tests/unit/application/portfolio/test_use_cases.py`: 23 passed
- `tests/unit/application/test_list_login_history_use_case.py`: 2 passed
- `tests/unit/application/test_login_use_case.py`: 9 passed
- `tests/unit/application/test_logout_use_case.py`: 6 passed
- `tests/unit/application/test_refresh_token_use_case.py`: 6 passed
- `tests/unit/application/test_register_use_case.py`: 5 passed
- `tests/unit/application/test_reset_password_use_case.py`: 9 passed
- `tests/unit/application/test_verify_email_use_case.py`: 6 passed
- `tests/unit/application/watchlist/test_enrichment_service.py`: 7 passed
- `tests/unit/application/watchlist/test_use_cases.py`: 20 passed
*Application Subtotal*: **200 passed**

---

## 4. Unexecuted & Skipped Tests (Honest Disclosure)

1. **Integration Tests (`@pytest.mark.integration`)**:
   - Status: **SKIPPED BY CONFIGURATION** (`addopts = "-m 'not integration'"` in `pyproject.toml`).
   - Rationale: Integration tests instantiate dynamic `testcontainers` PostgreSQL/Redis instances. They were intentionally bypassed to prevent interference with active database tables.

---

## 5. Live Full-Stack Local End-to-End Test Suite (`test_complete_local_e2e_flow.py`)

Executed live on `localhost` across Next.js (port 3000), Core API (port 8000), AI Service (port 8001), PostgreSQL (port 5432), and Redis (port 6379). **All 9 steps passed 100%**:

1. **BFF Login**: `POST http://localhost:3000/api/bff/login` $\implies$ **HTTP 200 OK**, `Set-Cookie: investiq_refresh_token=...; HttpOnly; SameSite=strict` issued.
2. **Instrument Lookup**: `GET http://localhost:8000/api/v1/instruments/search?q=RELIANCE.NS` $\implies$ **HTTP 200 OK**, resolved UUID `b4d637e6-9243-4abe-bec0-270ed4fc0bfc`.
3. **Portfolio Creation**: `POST http://localhost:8000/api/v1/portfolios` $\implies$ **HTTP 201 Created**, portfolio UUID `7226f7f6-602e-45b1-8dea-4f65b993f50b`.
4. **Capital Deposit**: `POST .../transactions` (`deposit`, INR 100,000) $\implies$ **HTTP 201 Created**.
5. **Stock Purchase**: `POST .../transactions` (`buy`, 20 shares `RELIANCE.NS` at INR 1,167.70, fees INR 20) $\implies$ **HTTP 201 Created**.
6. **Valuation Invariants**: `GET .../summary` $\implies$ **HTTP 200 OK**, Cost Basis: INR 23,374.00, Current Value: INR 26,896.00, Cash: INR 76,626.00, Total: INR 103,522.00.
7. **Value at Risk (VaR)**: `GET .../risk` $\implies$ **HTTP 200 OK**, Historical VaR 2.0233% (INR 2,094.56), Parametric VaR 2.3570% (INR 2,440.01), Historical CVaR 3.1182% (INR 3,228.02), Volatility 22.7947%.
8. **Live AI Inference**: `POST http://localhost:8000/api/v1/ai/predict` $\implies$ **HTTP 200 OK**, Verdict: `hold`, Price Forecast: INR 1,271.12, Models: `lstm`, `arima`, `random_forest`, `xgboost`, `finbert`.
9. **Price Alert**: `POST http://localhost:8000/api/v1/alerts` $\implies$ **HTTP 201 Created** (threshold: INR 1,250.00).
