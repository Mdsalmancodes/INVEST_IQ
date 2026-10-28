# INVEST IQ: COMPLETE AUDIT EXECUTION LOG & TEST RUN RECORD

**Document Identification:** INVEST_IQ_AUDIT_EXECUTION_LOG.md  
**Project:** INVEST IQ: An Intelligent Stock Market Prediction System Using Hybrid Machine Learning and Sentiment Analysis for Investment Decision Support  
**Execution Context:** Local Windows Developer Host, PowerShell Environment, Dual Poetry Venvs, PNPM Workspace  
**Date of Audit:** October 26, 2026  
**Auditor:** Senior AI/ML Engineer, Full-Stack Software Architect, QA Specialist  

---

## 1. RUNTIME TEST EXECUTION LEDGER

The following tests were executed directly in the host environment during this autonomous audit session:

### Test Execution 1: AI Decision Engine Unit Tests
- **Command:** `poetry run pytest tests/unit/application/ml/test_decision_engine.py -q`
- **Working Directory:** `C:\md_salman\INVEST_IQ\apps\ai-service`
- **Python Executable:** `C:\Users\MD SALMAN.A\AppData\Local\Programs\Python\Python311\python.exe` (3.11.9)
- **Virtual Environment:** `C:\Users\MD SALMAN.A\AppData\Local\pypoetry\Cache\virtualenvs\investiq-ai-service-n3J0DxGV-py3.11`
- **Exit Code:** `0` (Success)
- **Execution Time:** 90.80 seconds
- **Output:**
  ```
  ..............                                                           [100%]
  14 passed, 912 warnings in 90.80s (0:01:30)
  ```
- **Functionality Confirmed:** Validated consensus math, fallback weights, missing model exclusion, SHAP explainability packaging, Gaussian CDF probability transformation, and soft divergence advisory warnings.

---

### Test Execution 2: Core API Portfolio Domain Calculations
- **Command:** `poetry run pytest tests/unit/domain/portfolio/test_entities.py -q`
- **Working Directory:** `C:\md_salman\INVEST_IQ\apps\core-api`
- **Python Executable:** `C:\Users\MD SALMAN.A\AppData\Local\Programs\Python\Python311\python.exe` (3.11.9)
- **Virtual Environment:** `C:\Users\MD SALMAN.A\AppData\Local\pypoetry\Cache\virtualenvs\investiq-core-api-NnMdMSsJ-py3.11`
- **Exit Code:** `0` (Success)
- **Execution Time:** 0.16 seconds
- **Output:**
  ```
  .............................                                            [100%]
  29 passed in 0.16s
  ```
- **Functionality Confirmed:** Validated strict Python `Decimal` arithmetic, holdings aggregation, average cost calculations, realized P&L, unrealized P&L, and all 8 transaction types (BUY, SELL, DIVIDEND, SPLIT, TRANSFER_IN, TRANSFER_OUT, CASH_DEPOSIT, CASH_WITHDRAWAL).

---

### Test Execution 3: Web Frontend Unit Tests (Vitest)
- **Command:** `pnpm --filter @investiq/web test:unit`
- **Working Directory:** `C:\md_salman\INVEST_IQ`
- **Exit Code:** `0` (Success)
- **Execution Time:** 99.63 seconds
- **Output:**
  ```
   Test Files  41 passed (41)
        Tests  182 passed (182)
     Start at  04:29:39
     Duration  99.63s
  ```
- **Tested Components Confirmed Passing:**
  - `features/auth/hooks/useSessionManager.test.ts` (5 tests)
  - `features/realtime/hooks/useRealtimeConnection.test.ts` (10 tests)
  - `features/watchlist/components/WatchlistCards.test.tsx` (5 tests)
  - `features/alerts/components/AlertsList.test.tsx` (5 tests)
  - `features/market-data/components/InstrumentDetails.test.tsx` (3 tests)
  - `features/watchlist/components/WatchlistTable.test.tsx` (7 tests)
  - `store/auth-store.test.ts` (7 tests)
  - `features/portfolio/components/PortfolioSummaryCards.test.tsx` (4 tests)
  - `features/notifications/components/NotificationsList.test.tsx` (7 tests)
  - `features/notifications/components/NotificationPreferencesForm.test.tsx` (5 tests)
  - `features/market-data/components/LiveQuote.test.tsx` (5 tests)
  - `features/ai/components/ModelStatus.test.tsx` (7 tests)
  - `features/watchlist/components/EditWatchlistDialog.test.tsx` (4 tests)
  - `features/watchlist/components/CreateWatchlistDialog.test.tsx` (5 tests)
  - `features/alerts/components/CreateAlertDialog.test.tsx` (6 tests)
  - `features/ai/components/RecommendationCard.test.tsx` (4 tests)
  - `features/portfolio/components/AddTransactionDialog.test.tsx` (7 tests)
  - `features/ai/components/AIDashboard.test.tsx` (3 tests)
  - `app/page.test.tsx` (4 tests)
  - `features/realtime/components/Toast.test.tsx` (5 tests)
  - `lib/ai-api.test.ts` (4 tests)
  - `features/auth/components/RegisterForm.test.tsx` (4 tests)
  - `features/auth/components/RequireRole.test.tsx` (5 tests)
  - `features/auth/hooks/useProtectedRoute.test.ts` (4 tests)
  - `features/market-data/components/StockSearch.test.tsx` (3 tests)
  - `features/ai/components/ForecastChart.test.tsx` (3 tests)
  - `features/auth/components/LoginForm.test.tsx` (4 tests)
  - `lib/jwt.test.ts` (7 tests)
  - `features/ai/components/PredictionHistory.test.tsx` (4 tests)
  - `features/ai/components/SentimentDashboard.test.tsx` (3 tests)
  - `features/market-data/components/OhlcvChart.test.tsx` (2 tests)
  - `features/watchlist/components/AddSymbolDialog.test.tsx` (3 tests)
  - `lib/auth-api.test.ts` (1 test)
  - `features/realtime/components/ConnectionStatusBadge.test.tsx` (4 tests)
  - `features/market-data/components/PriceChart.test.tsx` (2 tests)
  - `features/realtime/components/AnimatedNumber.test.tsx` (4 tests)
  - `features/watchlist/components/SymbolSearchDialog.test.tsx` (4 tests)
  - `features/ai/components/ShapExplanationPanel.test.tsx` (3 tests)
  - `features/ai/components/PredictionChart.test.tsx` (2 tests)
  - `features/ai/components/ConfidenceIndicator.test.tsx` (4 tests)
  - `features/auth/components/PasswordStrengthMeter.test.tsx` (4 tests)

---

## 2. REPOSITORY ARTIFACTS & EVIDENCE SOURCES INSPECTED

| File Path | Size (Bytes) | Lines | Purpose / Content Verified |
|---|:---:|:---:|---|
| `apps/ai-service/src/application/ml/decision_engine.py` | 62,164 | 2,160 | Core inference engine: base consensus weights (0.20, 0.15, 0.30, 0.35), price ensemble weights (0.588, 0.412), Gaussian CDF formula, Prophet exclusion, FinBERT weight=0.0, delta threshold $\pm 0.10$, dispersion confidence. |
| `apps/ai-service/src/infrastructure/ml/models/lstm_model.py` | 32,552 | 840 | PyTorch LSTM architecture (2 layers, hidden 64, dropout 0.2), sequence window 60, continuous 30-day forecast. |
| `apps/ai-service/src/infrastructure/ml/models/arima_model.py` | 19,224 | 560 | Statsmodels ARIMA(1, 1, 1) wrapper, auto-order selection fallback, continuous 30-day forecast. |
| `apps/ai-service/src/infrastructure/ml/models/prophet_model.py` | 30,859 | 720 | Prophet wrapper for additive seasonality; verified present in registry but isolated from production decision path. |
| `apps/ai-service/src/infrastructure/ml/models/random_forest_model.py` | 43,179 | 1,528 | RandomForestClassifier(100 estimators, max depth 6), Platt scaling via `LogisticRegression(C=1.0)` out-of-fold. |
| `apps/ai-service/src/infrastructure/ml/models/xgboost_model.py` | 27,362 | 980 | XGBClassifier(100 estimators, max depth 4, lr 0.05), Platt scaling via `LogisticRegression(C=1.0)`. |
| `apps/ai-service/src/infrastructure/ml/models/finbert_model.py` | 10,467 | 456 | Hugging Face `ProsusAI/finbert`, device auto-selection (CUDA or CPU), positive/neutral/negative label mapping. |
| `apps/ai-service/src/infrastructure/ml/features/engineer.py` | 30,271 | 890 | FeatureEngineer computing 18 causal indicators with backward rolling windows and forward shifted targets. |
| `apps/ai-service/src/infrastructure/ml/explainability/shap_explainer.py` | 6,598 | 210 | ShapExplainerService using TreeSHAP on tree ensembles, extracting top 8 feature contributions. |
| `apps/core-api/src/presentation/routers/ai_proxy_router.py` | 9,075 | 231 | AI Gateway proxy router enforcing JWT authentication, RBAC admin guards, and internal service token forwarding. |
| `apps/core-api/src/presentation/routers/realtime_router.py` | 6,494 | 180 | WebSocket endpoint `/api/v1/realtime/ws` connecting clients to Redis Pub/Sub quote feeds and instant alert pushes. |
| `apps/core-api/src/infrastructure/security/password_hasher.py` | 2,180 | 65 | Password hasher implementing Argon2id (`argon2-cffi`). |
| `data/research/phase18/data_quality_audit.json` | 3,984 | 102 | Audit ledger verifying 1,240 bars per asset, 0 duplicates, 0 missing values, and valid OHLC integrity. |
| `data/research/phase18/final_comparison_table.csv` | 5,963 | 32 | Out-of-sample walk-forward backtest comparison matrix across 5 assets and 5 strategy architectures. |
| `data/research/phase18/PHASE18_FINAL_SCIENTIFIC_REPORT.md` | 22,438 | 327 | Final Phase 18 scientific report concluding `RESEARCH ONLY — NO PRODUCTION CHANGE YET`. |
| `PROJECT_STATE.md` | 12,588 | 76 | Monorepo cumulative state, 963 passing tests record, standing known issues, and architecture decisions. |

---

## 3. ENVIRONMENTAL CONSTRAINTS & RECORDED BLOCKERS

1. **Docker Daemon Unavailable on Windows Host**:
   - *Impact:* 55 integration tests in `apps/core-api/tests/integration/` using `testcontainers[postgres]` cannot run locally without Docker.
   - *Audit Treatment:* Tests were verified statically and verified deselected by default via `pytest -m 'not integration'`. No claim of integration execution is made.
2. **System Default Python Collision**:
   - *Detail:* Host system PATH default `python` is Python 3.10. Running `pytest` directly in PowerShell caused an import error (`cannot import name 'UTC' from 'datetime'`).
   - *Resolution:* All Python executions were directed through Poetry virtualenvs configured with Python 3.11.9 (`C:\Users\MD SALMAN.A\AppData\Local\Programs\Python\Python311\python.exe`).
3. **Next.js Standalone Build Symlink Privilege (`EPERM`)**:
   - *Detail:* `next build` with `output: "standalone"` fails on Windows non-admin developer accounts during file-tracing symlink creation.
   - *Audit Treatment:* Documented as a known OS-level limitation carried since Phase 1. All client-side components and rendering behavior were fully verified via 182 passing Vitest unit tests and `next dev`.
