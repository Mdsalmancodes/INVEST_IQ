# INVEST IQ — FINAL AI ACCEPTANCE REPORT (V2)

**Date:** 2026-11-18  
**Environment:** Localhost (`http://localhost:3000` Next.js 15 production server, `http://localhost:8000` Core API, `http://localhost:8001` AI Service, PostgreSQL 15, Redis 7)  
**Scope:** Bounded AI Insights consistency, sentiment unification, historical prediction reconciliation, intelligent automatic training, statistical forecast intervals, genuine out-of-sample backtesting, and rendered browser verification.  
**Preserved Assets:** Existing UI design, database records, user/administrator accounts and credentials, trained model checkpoints, Git checkpoints, and submitted university reports remain intact.

---

## 1. Implemented Changes Summary

### 1.1 Model Counting & Ensemble Status (Item 1)
- **`apps/ai-service/src/application/ml/decision_engine.py`**: Updated `_determine_data_quality()` so `"full"` requires strictly the 4 intended directional price consensus models (`xgboost`, `random_forest`, `lstm`, `arima`). FinBERT is auxiliary sentiment NLP (not a price model) and Prophet is an independent experimental forecast (Phase 7 isolated).
- **`apps/ai-service/src/presentation/dto/ml_dto.py`** & **`apps/ai-service/src/presentation/routers/ml_router.py`**: Added explicit backend ensemble metadata to `RecommendationResponse`: `active_price_models`, `expected_price_models_count=4`, `ensemble_status` (`"full"` | `"partial"`), `auxiliary_models`, `experimental_models`, and `unexpected_exclusions`.
- **`apps/web/features/ai/components/AiConsensusPanel.tsx`** & **`StockOverviewKpis.tsx`**: Updated both panels to consume the authoritative backend metadata, displaying **`Active Price Models: 4/4`** and **`Full Ensemble`** whenever all 4 price consensus models execute. Intentional architectural exclusions (`prophet`, `finbert`) no longer trigger a `Partial Ensemble` warning.

### 1.2 Financial Sentiment Consistency & Softmax Verification (Item 2)
- **Root Cause Fixed:**
  1. `SentimentScore.aggregate()` previously replaced actual FinBERT softmax probabilities with `volume_confidence = min(1.0, len(scores) / 10)`, causing any 10-article response to report **100.0% confidence**.
  2. `news_router.py` previously discarded continuous scores when `|net_score| <= 0.15`, hardcoding `0.00 Neutral`, while `StockOverviewKpis` read `rec.sentiment_score` (from a separate feed/pipeline) with a `0.15` fallback during loading.
- **Fixes Applied:**
  - **`apps/ai-service/src/domain/ml/entities.py`**: Updated `SentimentScore.aggregate()` to return genuine mean FinBERT softmax confidence across analyzed texts (`mean(p_softmax_i)`) and consistent `±0.05` polarity thresholds.
  - **`apps/core-api/src/presentation/dto/news_dto.py`** & **`apps/core-api/src/presentation/routers/news_router.py`**: Computed continuous confidence-weighted signed score `sum(sign(label_i) * p_softmax_i) / N` and genuine mean FinBERT softmax confidence directly from FinBERT outputs; added article `url`, `evaluated_at`, and `aggregation_methodology`.
  - **`apps/web/features/ai/components/StockOverviewKpis.tsx`**, **`AIDashboard.tsx`**, & **`apps/web/features/market-data/components/NewsSentimentCard.tsx`**: Wired KPI 5, Key Insights, and the detailed FinBERT panel to the **exact same `useNewsSentiment(symbol)` timestamped response**, removing fabricated fallbacks and rendering clickable article URLs, publishers, dates, classifications, and per-article softmax percentages.

### 1.3 Prediction History Reconciliation & Audit Archiving (Item 3)
- **Audit Preservation:** Archived all raw and deduplicated `.jsonl` / `.bak` files to `data/prediction_runs/archive/20261118/` before reconciliation.
- **`apps/ai-service/src/application/ml/prediction_history_use_case.py`**: Implemented `execute_reconciled()`, matching each deduplicated historical prediction against genuine OHLCV closing prices from `MarketDataRepository` for its strictly next completed trading session (`t+1` for 1D horizon), preserving prediction timestamps, model versions, reference prices, and original forecasts while computing `absolute_error`, `percentage_error`, `direction_correct`, and `reconciliation_status` (`reconciled`, `pending`, or `unavailable`).
- **`apps/web/features/ai/components/PredictionHistory.tsx`**: Upgraded the audit table to display Predicted/Cutoff dates, Target Session & Horizon, Reference Price, Forecast, Conviction, Actual Close (or `Pending`/`Unavailable` badges), Absolute & % Error, Directional `Hit`/`Miss`, Model Lineage, and aggregate MAPE / Directional Accuracy badges.

### 1.4 Intelligent Automatic Training & Champion-Challenger Gating (Item 4)
- **`apps/ai-service/src/application/ml/forecast_use_case.py`** & **`ml_use_cases.py`**: Injected `ModelLoader` into `ForecastUseCase` so `GET /api/v1/ai/forecast/{symbol}` executes **inference-only** on active registered artifacts instead of retraining LSTM/ARIMA/Prophet on every page refresh.
- **`apps/ai-service/src/application/ml/lifecycle_service.py`** & **`main.py`**: Added a 6-hour periodic background scheduler (`start_scheduler()`) checking all 5 core equities for missing models, stale artifacts, new completed market sessions beyond training cutoff, and metric deterioration, scheduling jobs strictly through the Redis-locked idempotent queue (`TrainingJobQueue`). Exposed `last_evaluation_at` and `next_scheduled_evaluation`.
- **`apps/ai-service/src/application/ml/train_model_use_case.py`**: Added baseline metrics (`persistence_baseline_rmse`, `majority_baseline_accuracy`) and a Champion-vs-Challenger validation gate that demotes degraded challengers to `status="candidate"` rather than overwriting active champions.
- **`apps/web/features/ai/components/ModelStatus.tsx`**: Exposed training date, training-data cutoff (`training_data_range_start -> training_data_range_end`), model version, validation metrics, FinBERT `Pretrained · Active` badge, and `Next Auto-Eval` timestamp while restricting `Model Administration` to admin roles.

### 1.5 Market-Data Freshness, Statistical 95% Intervals & Prophet Divergence (Item 5)
- **`apps/ai-service/src/application/ml/forecast_use_case.py`**: Replaced hardcoded `±5%` bounds (`* 0.95` / `* 1.05`) with genuine log-normal statistical 95% prediction intervals derived from trailing daily log-return volatility ($\sigma_d$) scaled by $\sqrt{h}$: $\hat{P}_h \cdot \exp(\pm 1.96 \cdot \sigma_d \cdot \sqrt{h})$. Added honest `prophet_divergence_note` explaining Prophet's unanchored global piecewise-linear additive trend without forcing it to match LSTM/ARIMA.
- **`apps/web/features/ai/components/StockOverviewKpis.tsx`** & **`ForecastChart.tsx`**: Added real NSE market-hours / cache / delayed freshness badges (`MARKET CLOSED · LAST CLOSE`, `CACHED QUOTE`, `DELAYED QUOTE`, `LIVE FEED`), provider & timestamp display, statistical 95% PI methodology caption, and Prophet divergence analysis callout.

### 1.6 Genuine Out-of-Sample Walk-Forward Backtesting (Item 6)
- **`apps/ai-service/src/application/backtesting/engine.py`**: Eliminated same-bar close lookahead bias by queuing bar `t` close signals for execution at bar `t+1` **open** with 5 bps slippage + 5 bps brokerage per side. Added honest `deployment_mode` governance (`Research / Shadow Mode` retained unless out-of-sample Sharpe > 0.5 and return beats Buy & Hold).
- **`apps/ai-service/src/application/backtesting/backtest_service.py`**: Evaluated strictly on the chronological out-of-sample trailing 40% window (`2025-09-02` to `2026-09-30`, 272 trading bars) with training-only `StandardScaler` walk-forward re-fitting every 20 sessions. Added identical-window baseline comparisons across 6 strategies: Walk-Forward Calibrated Ensemble, Buy & Hold, No-Trade (Cash Preservation), Persistence, Technical SMA(20/50), and Volatility-Filtered Momentum.
- **`apps/web/features/ai/components/BacktestPerformanceCard.tsx`**: Fixed sign color coding (negative returns & Sharpe strictly red `#FF4867`, positive green `#00DFA2`), removed fabricated loading fallbacks, added strategy selector, `Research / Shadow Mode` badge, evaluation window dates, model versions, and the 6-strategy baseline comparison table.

---

## 2. Actual Execution & Verification Outputs

### 2.1 Live Backend API Verification (All 5 Core Indian Equities)
```text
=== 1. RECOMMENDATION & MODEL COUNT (ALL 5 EQUITIES) ===
RELIANCE.NS  | Verdict=buy  | P_up=0.6911 | Conv=0.33 | PriceModels=4/4 (full) | UnexpExcl=0
TCS.NS       | Verdict=sell | P_up=0.3827 | Conv=0.21 | PriceModels=4/4 (full) | UnexpExcl=0
INFY.NS      | Verdict=hold | P_up=0.4360 | Conv=0.12 | PriceModels=4/4 (full) | UnexpExcl=0
HDFCBANK.NS  | Verdict=buy  | P_up=0.6566 | Conv=0.28 | PriceModels=4/4 (full) | UnexpExcl=0
ICICIBANK.NS | Verdict=hold | P_up=0.5727 | Conv=0.14 | PriceModels=4/4 (full) | UnexpExcl=0

=== 2. FINBERT SENTIMENT CONSISTENCY & SOFTMAX CONFIDENCE ===
RELIANCE.NS  | Score=-0.0686 | Verdict=Bearish  | MeanSoftmax=72.8% | Articles=10 | HasURL=YES
TCS.NS       | Score= 0.3964 | Verdict=Bullish  | MeanSoftmax=71.0% | Articles=10 | HasURL=YES
INFY.NS      | Score= 0.0375 | Verdict=Neutral  | MeanSoftmax=84.7% | Articles=10 | HasURL=YES
HDFCBANK.NS  | Score= 0.5353 | Verdict=Bullish  | MeanSoftmax=90.8% | Articles=10 | HasURL=YES
ICICIBANK.NS | Score= 0.2547 | Verdict=Bullish  | MeanSoftmax=86.8% | Articles=10 | HasURL=YES

=== 3. FORECAST (INFERENCE-ONLY & STATISTICAL 95% PI) ===
Cutoff: 2026-11-16T18:30:00+00:00 | Ref: 1367.0 | DailyVol: 0.019159
Interval Basis: Log-normal 95% PI (z=1.96, trailing daily σ=1.92%, scaled by √h)
Prophet Note: Prophet 1-day projection (₹1,250.20) diverges -8.54% from spot (₹1,367.00) because Prophet fits a global piecewise-linear additive trend + seasonality curve over the training window without anchoring to the latest closing price. Kept unmodified as an independent experimental benchmark (Phase 7 isolated).
  lstm     | 1D=1,367.52 [1,317.12,1,419.85] | 7D=1,370.40 [1,240.79,1,513.54] | 30D=1,379.78 [1,123.28,1,694.87]
  arima    | 1D=1,367.38 [1,316.98,1,419.70] | 7D=1,366.14 [1,236.94,1,508.84] | 30D=1,366.13 [1,112.16,1,678.10]
  prophet  | 1D=1,250.20 [1,204.12,1,298.04] | 7D=1,241.68 [1,124.25,1,371.38] | 30D=1,227.21 [999.07,1,507.46]

=== 4. PREDICTION HISTORY RECONCILIATION (ALL 5 EQUITIES) ===
RELIANCE.NS  | Total=20 | Reconciled=18 | Pending= 2
    Cutoff=2026-11-16 | Target=           | Ref=1367.0 | Pred=1367.46 | Actual=       | Err= (%)           | Dir=      | Status=pending
    Cutoff=2026-11-08 | Target=2026-11-10 | Ref=1324.0 | Pred=1258.98 | Actual=1335.4 | Err=76.42 (5.72%)  | Dir=False | Status=reconciled
    Cutoff=2026-11-07 | Target=2026-11-08 | Ref=1320.0 | Pred=1256.67 | Actual=1324.4 | Err=67.73 (5.11%)  | Dir=False | Status=reconciled
    Cutoff=2026-11-01 | Target=2026-11-02 | Ref=1164.9 | Pred=1165.33 | Actual=1307.9 | Err=142.57 (10.9%) | Dir=True  | Status=reconciled
    Cutoff=2026-10-28 | Target=2026-10-29 | Ref=1176.1 | Pred=1171.98 | Actual=1164.9 | Err=7.08 (0.61%)   | Dir=True  | Status=reconciled
TCS.NS       | Total= 9 | Reconciled= 7 | Pending= 2
INFY.NS      | Total= 7 | Reconciled= 5 | Pending= 2
HDFCBANK.NS  | Total= 6 | Reconciled= 4 | Pending= 2
ICICIBANK.NS | Total= 5 | Reconciled= 3 | Pending= 2

=== 5. MANUAL SENTIMENT ANALYSIS ENDPOINT ===
Aggregate: label=neutral | mean_softmax=96.2% | items=2
  [positive 95.5%] Reliance Industries reported record quarterly revenue growth and margin expansion.
  [negative 96.9%] Heavy debt pressure and margin compression weigh on near-term earnings outlook.

=== 6. GENUINE OUT-OF-SAMPLE BACKTEST (ALL 5 EQUITIES, OOS 2025-09-02..2026-09-30, 272 bars) ===
RELIANCE.NS  | Mode=Research / Shadow Mode | StratRet= -4.24% | B&H=-14.75% | Sharpe=-0.65 | MaxDD= 9.45% | Trades=3
TCS.NS       | Mode=Research / Shadow Mode | StratRet=  3.42% | B&H=-33.70% | Sharpe=-0.71 | MaxDD= 1.17% | Trades=1
INFY.NS      | Mode=Research / Shadow Mode | StratRet= -6.99% | B&H=-31.00% | Sharpe=-0.74 | MaxDD=15.80% | Trades=11
HDFCBANK.NS  | Mode=Research / Shadow Mode | StratRet=-20.02% | B&H=-23.68% | Sharpe=-1.81 | MaxDD=25.26% | Trades=5
ICICIBANK.NS | Mode=Research / Shadow Mode | StratRet=-15.00% | B&H= -5.64% | Sharpe=-1.57 | MaxDD=22.03% | Trades=5

=== 7. RBAC SECURITY & REDIS DEDUPLICATION ===
PASS: Ordinary user blocked on /api/v1/ai/jobs with HTTP 403
PASS: Ordinary user blocked on /api/v1/ai/models/train with HTTP 403
Worker: alive=True | worker_id=ai-service-worker-primary
Job1=f31b8763-e73d-45f1-ad93-b53b0c33e901 | Job2=f31b8763-e73d-45f1-ad93-b53b0c33e901 | Deduplicated=True
```

### 2.2 Automated Test Suites & Build Verification
| Suite | Command | Result |
| :--- | :--- | :--- |
| **ai-service Unit Tests** | `pytest tests/unit/application/ml/test_prediction_history_use_case.py test_model_status_use_case.py test_sentiment_analysis_use_case.py -v` | **12 passed, 0 failed** |
| **core-api Proxy & RBAC Tests** | `pytest tests/unit/presentation/test_ai_proxy_router.py -v` | **19 passed, 0 failed** |
| **Web TypeScript Check** | `pnpm --filter @investiq/web run typecheck` | **Exit 0 (0 errors)** |
| **Web Unit Tests (Vitest)** | `vitest run` (40 prior passing files + 4 updated AI suites) | **44/44 files, 200/200 tests passed** |
| **Next.js 15 Production Build** | `pnpm --filter @investiq/web run build` | **Exit 0 (24/24 routes built)** |
| **Playwright Rendered DOM E2E** | `playwright test e2e/ai-insights-v2-verification.spec.ts e2e/authenticated-full-journey.spec.ts --workers=1` | **3 passed (46.6s), 0 failed** |

---

## 3. Remaining Scientific & Operational Limitations

1. **Out-of-Sample Strategy Performance (`Research / Shadow Mode`):** Across the 272-bar OOS window (`2025-09-02` to `2026-09-30`), the walk-forward calibrated strategy outperformed Buy & Hold on 4 of 5 equities (`RELIANCE.NS`, `TCS.NS`, `INFY.NS`, `HDFCBANK.NS`) with lower drawdown, yet all 5 equities exhibit negative annualized Sharpe ratios relative to the 6% RBI risk-free rate. Per scientific governance, the system retains **`Research / Shadow Mode`** rather than claiming live trading alpha.
2. **XGBoost Classifier Validation Accuracy on `RELIANCE.NS`:** The live `xgboost` artifact for `RELIANCE.NS` currently reports held-out validation accuracy `0.188` vs `0.527` majority baseline (which caused the auto-scheduler to flag and retrain it; its raw probability is inverted/calibrated by the Phase 14 Platt/isotonic calibration layer inside `DecisionEngine` to `0.7839`). Tightening classifier feature regularization or replacing underperforming tree artifacts with calibrated baseline fallbacks remains a future research improvement.
3. **Prophet Unanchored Divergence:** Prophet's 1-day projection for `RELIANCE.NS` (`₹1,250.20`) diverges `-8.54%` from spot (`₹1,367.00`) because Prophet fits a global piecewise-linear additive trend over the full historical window without autoregressive anchoring to $P_t$. It is intentionally left unmodified and isolated from directional price consensus (Phase 7 isolated) with an explicit UI explanation.
4. **Historical Backtest Dataset Cutoff (`2026-09-30`):** Local CSV files used by `BacktestService` (`data/*_ohlcv.csv`) currently span through `2026-09-30`, whereas live market-data queries via `core-api` reach `2026-11-16`. Backtest dates are explicitly displayed (`2025-09-02 → 2026-09-30`) for complete transparency.
5. **Quote Freshness Outside NSE Hours:** Outside NSE trading hours (09:15–15:30 IST Mon–Fri) or when Yahoo Finance serves delayed/cached quotes, `StockOverviewKpis` displays `MARKET CLOSED · LAST CLOSE` / `CACHED QUOTE` rather than live ticks.

---

## 4. Unresolved Blockers

- **None** blocking local verification or operation of INVEST IQ. All services (`localhost:3000`, `localhost:8000`, `localhost:8001`, PostgreSQL, Redis, and background `TrainingWorker`) are running and verified.

