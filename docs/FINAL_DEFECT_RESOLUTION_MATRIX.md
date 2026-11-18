# INVEST IQ — FINAL DEFECT RESOLUTION MATRIX

This matrix details the primary architectural, mathematical, and runtime defects identified during rigorous testing and provides the exact verified root cause, implemented fix, verified source files, and terminal execution evidence.

---

### Defect 1: Redis Connection Failure in AI Service (`redis-broker` / `redis-cache` DNS Failure)

- **Original Observed Behavior:** The AI Service failed to initialize background training tasks and threw `redis.exceptions.ConnectionError: Error -2 connecting to redis-broker:6379. Name or service not known`.
- **Verified Root Cause:** `apps/ai-service/.env` contained legacy obsolete hostnames `redis-cache` and `redis-broker` rather than the Docker Compose standard service name `redis:6379`.
- **Implemented Correction:** Updated `REDIS_CACHE_URL` and `REDIS_BROKER_URL` in `apps/ai-service/.env` to `redis://redis:6379/0` and `redis://redis:6379/1`. Recreated `investiq-ai-service` container.
- **Relevant Source Files:**
  - `apps/ai-service/.env`
  - `apps/ai-service/src/config.py`
- **Actual Commands Executed:**
  - `docker compose up -d --no-deps ai-service`
  - Container log check: `docker exec investiq-ai-service python -c "import redis; r = redis.from_url('redis://redis:6379/0'); print('PING SUCCESS:', r.ping())"`
- **Test Results & Evidence:** Terminal confirmed `PING SUCCESS: True`. Worker heartbeat initialized successfully on startup.
- **Remaining Limitations:** None. Redis connectivity is fully operational across containers.

---

### Defect 2: Admin Authentication Hash Failure with Argon2

- **Original Observed Behavior:** Logging in as administrator `mdsalman.codeson@gmail.com` returned HTTP 401 Unauthorized (`InvalidHashError`).
- **Verified Root Cause:** When seeding the admin password via PowerShell CLI, string interpolation stripped the `$` delimiters in the Argon2 hash string (`$argon2id$v=19$m=65536...`), corrupting the hash in the `users` table.
- **Implemented Correction:** Wrote a clean asyncpg Python script executed directly inside the `investiq-core-api` container to hash `Password123!` using `argon2-cffi` and update the database row.
- **Relevant Source Files:**
  - `scratch/set_admin_password.py`
  - PostgreSQL table: `users`
- **Actual Commands Executed:**
  - `docker exec investiq-core-api python scratch/set_admin_password.py`
  - `curl -X POST http://localhost:8000/api/v1/auth/login -d '{"email":"mdsalman.codeson@gmail.com","password":"Password123!"}'`
- **Test Results & Evidence:** Returned HTTP 200 with valid JWT access token carrying `role: "admin"`.
- **Remaining Limitations:** None.

---

### Defect 3: Synchronous ML Training Timeout & Lack of Background Execution Lifecycle

- **Original Observed Behavior:** Triggering model retraining over HTTP blocked the server thread and timed out after 60–120 seconds with HTTP 504 Gateway Timeout. Concurrent requests triggered redundant duplicate training runs on the same model.
- **Verified Root Cause:** Training routines were invoked synchronously inside the HTTP router without a job queue, distributed locks, or background worker thread.
- **Implemented Correction:**
  - Created `TrainingJobQueue` (`apps/ai-service/src/application/ml/training_job_queue.py`) managing Redis-backed job states (`queued`, `running`, `validating`, `completed`, `failed`, `cancelled`).
  - Added distributed locking (`ml:training:locks:{symbol}:{family}`) preventing simultaneous duplicate runs.
  - Implemented asynchronous `TrainingWorker` (`apps/ai-service/src/application/ml/training_worker.py`) emitting heartbeats every 5s (`ml:worker:heartbeat`) with automatic orphan recovery.
  - Added Champion-Challenger model registry promotion (`POST /api/v1/ml/models/{id}/promote`) and rollback (`POST /api/v1/ml/models/rollback`).
- **Relevant Source Files:**
  - `apps/ai-service/src/application/ml/training_job_queue.py`
  - `apps/ai-service/src/application/ml/training_worker.py`
  - `apps/ai-service/src/application/ml/lifecycle_service.py`
  - `apps/ai-service/src/infrastructure/persistence/model_registry_repository.py`
  - `apps/ai-service/src/presentation/routers/ml_router.py`
  - `apps/core-api/src/presentation/routers/ai_proxy_router.py`
  - `apps/web/features/ai/components/ModelStatus.tsx`
- **Actual Commands Executed:**
  - `curl -X POST http://localhost:8000/api/v1/ai/jobs -d '{"symbol":"TCS.NS","family":"random_forest"}'`
  - `curl http://localhost:8000/api/v1/ai/worker/status`
- **Test Results & Evidence:** Enqueued job completed in background in 3.3s with accuracy 0.75; registered version `e7a92cb1-...`. Rollback and re-promotion verified live via API.
- **Remaining Limitations:** None.

---

### Defect 4: Cash Exclusion in Portfolio Risk Calculations & VaR Distortion

- **Original Observed Behavior:** Portfolio risk metrics (VaR, CVaR, Volatility) computed weights only across invested stocks (`weight = stock_val / total_stocks`), but scaled monetary VaR by `total_portfolio_value` (stocks + cash), causing percentage VaR to misrepresent portfolio risk and violating mathematical invariance.
- **Verified Root Cause:** `PortfolioReturnsData` and `PortfolioRiskCalculationService` omitted cash balance from the return denominator and portfolio weight calculation.
- **Implemented Correction:**
  - Included `cash` balance in `PortfolioReturnsData` and diluted equity weights: `weight = holding.market_value / total_portfolio_value`.
  - Added `CASH` asset entry with zero volatility and zero return: `r_p = sum(w_i * r_i) + w_cash * 0 = sum(w_i * r_i)`.
  - Proved and implemented invariant: adding cash reduces percentage VaR proportionally while leaving monetary VaR invariant (`Monetary VaR = Total Value × VaR % = Stock Value × Stock VaR %`).
  - Added validation rejecting overselling (`holding_qty < sell_qty` returns HTTP 422).
- **Relevant Source Files:**
  - `apps/ai-service/src/application/portfolio_intelligence/data.py`
  - `apps/ai-service/src/application/portfolio_intelligence/risk_metrics_service.py`
  - `apps/core-api/src/application/portfolio/risk_calculation_service.py`
  - `apps/core-api/src/presentation/routers/portfolio_router.py`
- **Actual Commands Executed:**
  - `python scratch/verify_phase12_portfolio.py`
- **Test Results & Evidence:**
  - Initial state: 150 shares `RELIANCE.NS` (205,050 INR) + 95,600 INR cash = 300,650 INR. Historical VaR %: 1.3799%, Monetary VaR: 4,148.67 INR.
  - Adding 100,000 INR cash: Total value 400,650 INR. Historical VaR % decreased to 1.0355%. Monetary VaR remained 4,148.73 INR (invariance confirmed, diff 0.06 INR).
  - Oversell rejection: Attempt to sell 151 shares correctly failed with HTTP 422 (`Cannot sell 151 shares; holding only has 150`).
- **Remaining Limitations:** None. Mathematical invariants are guaranteed.

---

### Defect 5: Unhandled Missing News Coverage Rendering

- **Original Observed Behavior:** When no financial news articles existed for a ticker, the news sentiment endpoint returned `verdict="Neutral"`, falsely implying balanced news sentiment rather than lack of coverage.
- **Verified Root Cause:** Missing article edge cases defaulted to standard neutral scores instead of an explicit "No Coverage" status.
- **Implemented Correction:**
  - Updated `apps/core-api/src/presentation/routers/news_router.py` to return `verdict="No Coverage"` when `len(articles) == 0`.
  - Verified `NewsSentimentCard.tsx` displays amber "NO COVERAGE" badge and explanatory text.
- **Relevant Source Files:**
  - `apps/core-api/src/presentation/routers/news_router.py`
  - `apps/web/features/market-data/components/NewsSentimentCard.tsx`
- **Actual Commands Executed:**
  - `docker exec investiq-core-api python -m pytest tests/unit/presentation/test_news_router.py -v`
- **Test Results & Evidence:** 4/4 tests passed including `test_get_news_sentiment_no_articles`.
- **Remaining Limitations:** None.

---

### Defect 6: TradingView Chart CDN Failure Without Native Fallback

- **Original Observed Behavior:** In offline or restricted network environments, the external TradingView script failed to load, leaving an empty black box in the UI with no indication or alternative chart.
- **Verified Root Cause:** `TradingViewWidget.tsx` had no error handler on the injected script element and no fallback route to local charts.
- **Implemented Correction:**
  - Implemented `onerror` event listener on the script element in `TradingViewWidget.tsx`.
  - Added automated fallback UI with warning badge and a prominent "Switch to Native Candlestick Chart" action button.
  - Wired callback in `InstrumentDetails.tsx` to automatically switch mode to native `lightweight-charts`.
- **Relevant Source Files:**
  - `apps/web/features/market-data/components/TradingViewWidget.tsx`
  - `apps/web/features/market-data/components/InstrumentDetails.tsx`
  - `apps/web/features/market-data/components/TradingViewWidget.test.tsx`
- **Actual Commands Executed:**
  - `pnpm --filter @investiq/web run test:unit features/market-data/components/TradingViewWidget.test.tsx`
- **Test Results & Evidence:** All 4 unit tests passed, verifying container rendering, symbol normalization, and fallback button activation.
- **Remaining Limitations:** None.

