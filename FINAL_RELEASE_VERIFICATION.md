# INVEST IQ — Final Scientific Consistency & Release Verification

**Verification Date:** 2026-11-18 (IST)  
**Deployment Governance Status:** `Research / Shadow Mode` (retained — no independent positive out-of-sample risk-adjusted alpha demonstrated across all five equities)  
**Previous Release Checkpoint (Preserved):** `8e703b1` (`v2.6.0-ultimate-ready`), `26e30e9` (`v2.5.0-comprehensive-repaired`), `2eec3fb` (`v2.4.0-frozen-release`)  
**Release Tag:** `v2.7.0-scientific-verified`  
**Submitted Academic Reports:** Preserved completely untouched.

---

## 1. Summary of Targeted Scientific & Engineering Corrections

| # | Area | Root Cause Identified | Resolution & Live Verification |
|---|---|---|---|
| 1 | **Unified FinBERT Sentiment** | `DecisionEngine` fetched raw Google News RSS (`title + description`) while `core-api` scored cached clean headlines, causing `+0.11` vs `-0.07` drift. | Routed `ai-service` `YahooFinanceNewsRepository` through `core-api`'s cached `GET /api/v1/news/{symbol}?limit=10`. Verified 100% match across Recommendation Synthesis, KPI 5, FinBERT News Sentiment card, and Key Insights (e.g., `RELIANCE.NS`: `-0.1184` / `-0.12` everywhere). |
| 2 | **IST NSE Session Reconciliation** | NSE daily bars are stored at midnight IST in UTC (`2026-11-16T18:30:00Z` = `2026-11-17 00:00 IST`). UTC `.date()` shifted sessions back 1 day, stranding Nov 16 predictions as `Pending`. | Converted `.NS`/`.BO` timestamps and `created_at` to `ZoneInfo("Asia/Kolkata")` before date extraction in `prediction_history_use_case.py`. Nov 16 prediction now reconciles cleanly against genuine Nov 17 close (`₹1,367.00`); Nov 17 remains `Pending (Next Session)`. Original JSONL archives preserved untouched in `data/prediction_runs/archive/20261118/`. |
| 3 | **Directional Metric Terminology** | Conflation of price-forecast hit rate, binary classifier validation accuracy, and closed-trade win rate. | Separated UI labels across components: **Forecast-Price Dir. Accuracy** (`PredictionHistory`), **Classifier Validation Accuracy** (`ModelStatus`), and **Trade Win Rate** (`BacktestPerformanceCard`). |
| 4 | **Buy & Hold Exact Reconciliation** | `BacktestResult` reported raw un-frictional 100%-invested return while the comparison table ran `buy_and_hold` with 95% allocation, 10 bps friction, and `t+1` open execution. | Propagated identical `buy_and_hold` return and max drawdown (`benchmark_return_override`, `benchmark_max_drawdown_override`) across hero cards, footer summary, and comparison table. Verified 10/10 exact matches across all 5 equities. |
| 5 | **Zero-Lookahead Backtest Proof** | Needed formal provenance disclosure and automated causal invariance proof. | Added `backtest_model_lineage` provenance disclosure (`walk-forward fit strictly on [t0..t-1]`, zero retrospective registry usage) and `test_backtest_no_lookahead.py`: perturbing future OHLCV bars (`×4.0`) after cutoff produces bit-for-bit identical past signals across all strategies. |
| 6 | **RELIANCE.NS XGBoost 18.8% Diagnosis & Gate** | `sma_200` warmup dropped 200/283 bars, leaving 83 rows (66 downtrend train / 17 Nov V-rally val = 76.5% UP). Raw non-stationary price-level features (`ema_12`, `sma_200`, `bb_upper`) caused regime-shift bearish bias (NOT label/index inversion). | Documented root cause without artificially inflating accuracy. Tightened Champion-vs-Challenger promotion gate in `train_model_use_case.py` so future challengers with `accuracy < majority_baseline_accuracy` remain `candidate` (`promoted=0.0`) instead of auto-promoting. |
| 7 | **Genuine Quantitative Risk Metrics** | `RiskAnalysisCard.tsx` fell back to hardcoded constants (`21.4%`, `-14.8%`, `2.05%`, `0.14`). | Implemented `_compute_risk_metrics()` in `decision_engine.py` over genuine trailing 252-session OHLCV returns + 4-model calibrated probability dispersion; wired to frontend with disclosed window & data cutoff. Zero hardcoded fallbacks remain. |
| 8 | **Genuine Single-Model TreeSHAP** | Previously mixed XGBoost log-odds with Random Forest probabilities and overwrote `base_value` with spot price (`1367.0`). | Restricted TreeSHAP to a single named tree classifier (`xgboost`), exposing genuine `shap.TreeExplainer.expected_value` (`shap_base_value`, e.g., `-0.1834` log-odds), `output_scale`, and an explicit scope disclosure that it does not represent exact additive attribution of the 4-model hybrid ensemble. |
| 9 | **MLOps Lifecycle, Rollback & Zero-Retrain** | Verified worker persistence, rollback/promote roundtrip, and inference read-only behavior. | Live verified on `RELIANCE.NS` ARIMA: rollback `ef2980ba` (`20261117T190316226743Z`) → `1ba477c6` (`20261117T145141226377Z`, `Changed=True`), promote restored `ef2980ba` (`Restored=True`); `GET /forecast` caused zero registry count changes (`lstm=9, arima=6, prophet=2, random_forest=5, xgboost=12, finbert=1`). |
| 10 | **5 Core Equities Ensemble Verification** | Verified all 5 core NSE stocks end-to-end. | All 5 equities report `4/4` (`Full Ensemble`: XGBoost, Random Forest, LSTM, ARIMA), FinBERT auxiliary sentiment, and Prophet isolated as Phase-7 experimental. |

---

## 2. Live Observed Results Across All 5 Core Indian Equities

All measurements captured live via authenticated `core-api` (`http://localhost:8000`) → `ai-service` (`http://localhost:8001`) on `2026-11-18` (IST).

### 2.1 Inference, Sentiment, Risk, TreeSHAP & Backtest Consistency

| Symbol | Ref Close (INR) | Ensemble | Verdict (Conf / P_up) | FinBERT Sent (Unified) | Trailing 252d Risk (`Vol / MaxDD / VaR95P / HistVaR / Disagr / Gate`) | TreeSHAP (`Model / E[f(x)]`) | OOS Backtest (`2025-09-02..2026-09-30`, 272 bars) |
|---|---|---|---|---|---|---|---|
| **RELIANCE.NS** | `₹1,367.00` | `4/4 Full` | `BUY` (`33.0%` / `0.6911`) | `-0.1184` (`-0.12`) | `24.15% / -27.28% / 2.53% / 2.22% / 0.144 / caution` | `xgboost` / `-0.1834` log-odds | Strat `-4.24%` · B&H `-14.22%` (DD `-25.51%`, exact match) · `Research / Shadow Mode` |
| **TCS.NS** | `₹2,406.60` | `4/4 Full` | `SELL` (`21.3%` / `0.3827`) | `+0.3964` (`+0.40`) | `29.74% / -40.37% / 3.16% / 2.77% / 0.093 / caution` | `xgboost` / `-0.3958` log-odds | Strat `+3.42%` · B&H `-31.80%` (DD `-38.47%`, exact match) · `Research / Shadow Mode` |
| **INFY.NS** | `₹1,130.00` | `4/4 Full` | `HOLD` (`12.2%` / `0.4360`) | `+0.0374` (`+0.04`) | `31.65% / -41.69% / 3.37% / 3.25% / 0.052 / elevated` | `xgboost` / `-0.1962` log-odds | Strat `-6.99%` · B&H `-28.81%` (DD `-39.85%`, exact match) · `Research / Shadow Mode` |
| **HDFCBANK.NS** | `₹814.95` | `4/4 Full` | `BUY` (`28.4%` / `0.6566`) | `+0.5353` (`+0.54`) | `23.28% / -32.62% / 2.48% / 2.26% / 0.098 / caution` | `xgboost` / `-0.3699` log-odds | Strat `-20.02%` · B&H `-23.72%` (DD `-30.41%`, exact match) · `Research / Shadow Mode` |
| **ICICIBANK.NS** | `₹1,598.70` | `4/4 Full` | `HOLD` (`14.0%` / `0.5727`) | `-0.0119` (`-0.01`) | `20.84% / -16.08% / 2.09% / 2.06% / 0.042 / passed` | `xgboost` / `-0.2077` log-odds | Strat `-15.00%` · B&H `-6.78%` (DD `-15.29%`, exact match) · `Research / Shadow Mode` |

### 2.2 Active Model Versions & Training Data Cutoffs

*(All NSE training cutoff timestamps `2026-11-16T18:30:00` correspond to the `2026-11-17 00:00 IST` NSE session boundary. FinBERT is `ProsusAI/finbert-pretrained` across all symbols, cutoff `2021-05-31`.)*

| Symbol | LSTM (Active Version / RMSE) | ARIMA (Active Version / RMSE) | Random Forest (Active Version / Val Acc) | XGBoost (Active Version / Val Acc vs Majority) | Prophet (Isolated Experimental / Cutoff) |
|---|---|---|---|---|---|
| **RELIANCE.NS** | `20261117T144849997349Z` (`24.10`) | `20261117T190316226743Z` (`73.71`) | `20261117T132819072441Z` (`80.0%`) | `20261117T190251058349Z` (`18.8%` vs `52.7%`) | `20261003T113446031338Z` (`2026-09-30`) |
| **TCS.NS** | `20261117T184736649188Z` (`41.11`) | `20261117T184739501397Z` (`169.13`) | `20261117T132933446318Z` (`75.0%`) | `20261117T184725287972Z` (`60.0%` vs `63.0%`) | `20260911T162201353257Z` (`2026-09-10`) |
| **INFY.NS** | `20261117T184741892848Z` (`22.61`) | `20261117T185231090151Z` (`64.31`) | `20261117T185248918539Z` (`40.0%`) | `20261117T185300527779Z` (`53.3%` vs `59.3%`) | `20260911T162633222315Z` (`2026-09-10`) |
| **HDFCBANK.NS** | `20261117T185307501948Z` (`11.08`) | `20261117T185054886529Z` (`37.30`) | `20261117T190300839775Z` (`26.7%`) | `20261117T185323924824Z` (`66.7%` vs `51.9%`) | `20260913T091346218123Z` (`2026-09-10`) |
| **ICICIBANK.NS** | `20261117T185147714234Z` (`21.14`) | `20261117T185155684718Z` (`90.50`) | `20261117T185157240117Z` (`40.0%`) | `20261117T185202571265Z` (`40.0%` vs `51.9%`) | `20260913T091856446342Z` (`2026-09-10`) |

---

## 3. Automated Test & Build Execution Evidence

All tests executed without weakening assertions or disabling safety checks:

| Suite | Command | Result | Exit Code |
|---|---|---|---|
| **AI Service Unit & Zero-Lookahead Pytest** | `pytest tests/unit/application/ml/test_backtest_no_lookahead.py test_prediction_history_use_case.py test_model_status_use_case.py test_sentiment_analysis_use_case.py` | **15 passed, 0 failed** | `0` |
| **Core API Proxy Pytest** | `pytest tests/unit/test_ai_proxy_router.py` | **19 passed, 0 failed** | `0` |
| **Frontend TypeScript Check** | `pnpm --filter @investiq/web exec tsc --noEmit` | **0 errors** | `0` |
| **Frontend Affected Vitest Suites** | `vitest run ShapExplanationPanel ForecastChart PredictionHistory ModelStatus AIDashboard` | **5 files / 20 tests passed, 0 failed** | `0` |
| **Clean Next.js 15 Production Build** | `rm -rf apps/web/.next; pnpm --filter @investiq/web run build` | **Compiled & 24/24 pages generated, 0 errors** | `0` |
| **Authenticated Playwright E2E Regression** | `playwright test e2e/ai-insights-v2-verification.spec.ts e2e/authenticated-full-journey.spec.ts --workers=1` | **3 passed (59.3s)** — Admin AI Insights full consistency, Ordinary user RBAC hide, 10-stage Full Journey | `0` |
| **Live Rollback / Promote / Zero-Retrain** | `POST /models/rollback` → verify → `POST /models/{id}/promote` → `GET /forecast` | **Changed=True, Restored=True, Counts unchanged=True** | `0` |

---

## 4. Remaining Scientific & Operational Limitations (Honest Disclosure)

1. **`Research / Shadow Mode` Must Be Retained:** Walk-forward out-of-sample strategies produced negative net returns on 4 of 5 equities (`RELIANCE.NS` `-4.24%`, `INFY.NS` `-6.99%`, `HDFCBANK.NS` `-20.02%`, `ICICIBANK.NS` `-15.00%`; only `TCS.NS` `+3.42%`). While outperforming Buy & Hold on 4/5 equities during a broad NSE drawdown, the platform does **not** demonstrate consistent positive risk-adjusted alpha and must not be represented as production investment advice.
2. **Small-Sample Regime Shift in Tabular Classifiers:** `RELIANCE.NS` XGBoost (`18.8%` vs `52.7%` majority baseline) and `HDFCBANK.NS` Random Forest (`26.7%`) reflect `sma_200` warmup leaving only ~83 training+validation rows across a regime reversal alongside non-stationary price-level features. The tightened Champion-vs-Challenger gate now blocks future sub-baseline challengers from auto-promoting; longer history (>500 bars) and stationary ratio/return features remain the recommended next ML research step.
3. **Prophet Unanchored Divergence:** Prophet remains intentionally isolated (`Phase 7 Isolated`) because its global piecewise trend diverges substantially from live spot prices (`₹1,367` vs `₹1,250` on `RELIANCE.NS`) and uses older training cutoffs (`2026-09-10` / `2026-09-30`).
4. **Offline Backtest Dataset Cutoff:** The local historical CSV backtesting window currently ends on `2026-09-30` (`272` evaluation bars) while live inference fetches current `yfinance` bars through `2026-11-17`.
5. **Single-Tree SHAP Scope:** TreeSHAP explains the active `xgboost` classifier's log-odds margin only; it is not an additive Shapley decomposition of LSTM, ARIMA, Random Forest, and FinBERT combined.

---

## 5. Manual Acceptance Checklist

- [ ] Open `http://localhost:3000/login`, sign in as admin (`mdsalman.codeson@gmail.com`), navigate to **AI Insights** (`/dashboard/ai`).
- [ ] Confirm **Active Price Models: 4/4** and **Full Ensemble** (no `5/4` or `Partial Ensemble` banner).
- [ ] Confirm FinBERT sentiment score matches identically across **KPI 5 (Market Sentiment)**, **Recommendation Synthesis (`finbert(signal=...)`)**, **FinBERT News Sentiment (`Aggregated Sentiment Index`)**, and **Key AI Synthesized Insights**.
- [ ] Confirm **Why this recommendation?** displays `XGBOOST TreeSHAP`, genuine log-odds `SHAP Base value` (e.g., `-0.184`, NOT spot price), and the single-tree scope disclosure.
- [ ] Confirm **Quantitative Risk Analysis** discloses the exact trailing window (`2025-11-18 → 2026-11-16`, 252 sessions) and real metrics (`24.15%`, `-27.28%`, `2.53%`, `0.144`) — no `21.4%` or `-14.8%` defaults.
- [ ] Confirm **Empirical Out-of-Sample Backtest** displays `Research / Shadow Mode`, `Trade Win Rate`, `Backtest Provenance`, and identical Buy & Hold return (`-14.22%`) and drawdown (`-25.51%`) across hero card, comparison table, and footer.
- [ ] Confirm **Reconciled Prediction History** shows `Forecast-Price Dir. Accuracy`, Nov 16 reconciled against `₹1,367.00` (`Target: 2026-11-17`), and Nov 17 as `Pending`.
- [ ] Switch symbols (`TCS.NS`, `INFY.NS`, `HDFCBANK.NS`, `ICICIBANK.NS`) and confirm all panels update cleanly with `4/4 Full Ensemble`.
- [ ] Sign in as ordinary user (`qa_test_100@investiq.local`) and confirm **Model Administration** controls are completely hidden.

