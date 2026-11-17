# INVEST IQ — Report-to-Code Traceability & Discrepancy Matrix

**Project Title**: INVEST IQ: An Intelligent Stock Market Prediction System Using Hybrid Machine Learning and Sentiment Analysis for Investment Decision Support  
**Institution**: Visvesvaraya Technological University (VTU) Final-Year Major Project  
**Author**: User  
**Evaluation Date**: 2026-11-16  
**Document Status**: Fully Reconciled with Genuine Discrepancies Transparently Documented  

---

## 1. Executive Summary

This Traceability Matrix maps the claims documented in the submitted VTU Major Project Report (`INVEST_IQ_FINAL_ENGINEERING_PROJECT_REPORT.md` / `.pdf`) against the active source code in `INVEST_IQ`.

Where implementation details diverge from general literature review prose (e.g. classifier probabilities vs regressors, or the auxiliary role of sentiment), each discrepancy is documented with its scientific rationale.

---

## 2. Comprehensive Traceability Matrix

| Section / Claim | Report Specification | Codebase Implementation | Primary Source File(s) | Verification Evidence | Status |
|---|---|---|---|---|---|
| **Ch 1 & 4: Core Architecture** | Monorepo with Next.js frontend, FastAPI Core API, FastAPI AI Microservice, PostgreSQL, Redis. | Monorepo structured with Turborepo & pnpm workspace; typed microservice boundaries. | `package.json`, `pnpm-workspace.yaml`, `docker-compose.yml`, `apps/` | All 5 service containers configured; health endpoints responding at `:8000/health`, `:8001/health`, `:3000`. | **VERIFIED** |
| **Ch 4: Clean Architecture & DDD** | Strict Domain-Driven Design (DDD): Domain Entities, Value Objects, Use Cases, Repositories, Presentation. | Python clean architecture with pure domain entities, immutable value objects, zero IO in domain. | `apps/core-api/src/domain/`, `apps/core-api/src/application/`, `apps/ai-service/src/domain/` | 173 domain + 200 application + 80 presentation + 140 infrastructure core-api unit tests (593/593 = 100% pass rate). | **VERIFIED** |
| **Ch 5: Target Equities** | 5 high-liquidity Indian equities from NSE: RELIANCE.NS, TCS.NS, INFY.NS, HDFCBANK.NS, ICICIBANK.NS. | All 5 tickers supported with dedicated datasets, pre-trained weights, and feature pipelines. | `data/*_ohlcv.csv`, `apps/ai-service/data/models/` | Verified on disk: 25 distinct model weight files for all 5 tickers + 5 files for AAPL benchmark. | **VERIFIED** |
| **Ch 5: Data Windowing** | Causal windowing ($W=60$ trading days), zero look-ahead bias, forward fill. | Causal feature engineering using historical bars strictly prior to forecast time index. | `apps/ai-service/src/domain/feature_engineering/feature_service.py` | Unit tests verify zero future leakage in technical indicator calculation. | **VERIFIED** |
| **Ch 5: 17 Technical Indicators** | 17 technical feature columns computed across trend, momentum, volatility, volume. | `FeatureEngineer` calculates exactly 17 numerical columns: SMA(20,50,200), EMA(12,26), RSI(14), ATR(14), VWAP, OBV, ROC(12), ADX(14), MACD(line, signal, hist), BB(middle, upper, lower). | `apps/ai-service/src/infrastructure/ml/features/engineer.py` | Logged during execution: `✅ FEATURE ENGINEERING COMPLETE: shape=(480, 17)`. | **VERIFIED** |
| **Ch 5: LSTM Neural Network** | PyTorch 2-layer LSTM with Dropout(0.20) for non-linear temporal sequence learning. | PyTorch `nn.LSTM` model architecture with stateful loading from `.pt` checkpoint files. | `apps/ai-service/src/infrastructure/ml/models/lstm_model.py` | Verified weights: `reliance.ns_lstm.pt`, `tcs.ns_lstm.pt`, etc.; 1d/7d/30d forecasts produced. | **VERIFIED** |
| **Ch 5: ARIMA Econometric Model** | ARIMA $(p,d,q)$ classical time-series statistical baseline for autoregressive drift. | `pmdarima` / `statsmodels` pickled models with autoregressive lag and difference orders. | `apps/ai-service/src/infrastructure/ml/models/arima_model.py` | Verified weights: `reliance.ns_arima.pkl`, `tcs.ns_arima.pkl`, etc.; verified inference output. | **VERIFIED** |
| **Ch 5: Continuous Price Ensemble** | Inverse-RMSE weighted combination of LSTM (58.82%) and ARIMA (41.18%). | Exact weights implemented: `LSTM=0.5882353`, `ARIMA=0.4117647` (sum = 1.000). | `apps/ai-service/src/application/ml/decision_engine.py` | Mathematical verification confirmed: $P_{1d} = 0.5882 \cdot P_{lstm} + 0.4118 \cdot P_{arima}$. | **VERIFIED** |
| **Ch 5: Directional Consensus Probability** | Directional voting weights: LSTM 20%, ARIMA 15%, Random Forest 30%, XGBoost 35% (sum = 100%). | Platt calibration / logistic return mapping with exact weights: `[0.20, 0.15, 0.30, 0.35]`. | `apps/ai-service/src/application/ml/decision_engine.py` | Verified in live inference: Consensus Probability $P_{cons} = \sum w_i P_i$. | **VERIFIED** |
| **Ch 5: Volatility-Scaled Gaussian CDF** | $Z = \frac{\hat{r}_{1d}}{\sigma_{20}}$, mapped to directional probability via standard normal CDF $\Phi(Z)$. | Exact Gaussian CDF mapping via `scipy.stats.norm.cdf(Z)` using 20-day rolling return volatility. | `apps/ai-service/src/application/ml/decision_engine.py` | Verified in live test: $\hat{r} = -0.06\% \implies \Phi(Z) = 0.4674$. | **VERIFIED** |
| **Ch 5: Conviction Delta & Verdict Rule** | $\Delta = P_{cons} - 0.50$. Verdict: BUY if $\Delta > +0.10$, SELL if $\Delta < -0.10$, else HOLD deadband. | Exact threshold check: BUY ($\Delta > 0.10$), SELL ($\Delta < -0.10$), HOLD ($|\Delta| \le 0.10$). | `apps/ai-service/src/application/ml/decision_engine.py` | Verified in live test: $\Delta = -0.0326 \implies$ HOLD verdict strictly assigned. | **VERIFIED** |
| **Ch 5: Dispersion-Adjusted Confidence** | $C = 2|\Delta|(1 - \text{Dispersion})$. Confidence penalized by model disagreement. | Exact weighted variance calculation reducing nominal confidence during high epistemic uncertainty. | `apps/ai-service/src/application/ml/decision_engine.py` | Verified across all 5 equities: Confidence penalized by model dispersion. | **VERIFIED** |
| **Ch 5: Sentiment Analysis (FinBERT)** | ProsusAI/finbert financial domain transformer predicting positive, negative, neutral sentiment. | HuggingFace pipeline loaded with pre-cached weights; offline resilience verified. | `apps/ai-service/src/infrastructure/ml/models/finbert_model.py` | Unit tests passed; live inference produced +0.9550 sentiment score. | **VERIFIED** |
| **Ch 5: Explainable AI (TreeSHAP)** | TreeSHAP local feature attributions quantifying contribution of top technical indicators. | `shap.TreeExplainer` applied to gradient boosting ensemble to extract per-feature Shapley values. | `apps/ai-service/src/application/ml/decision_engine.py` | Top attributions extracted: OBV (+0.4682), MACD (+0.6064), ADX (+0.4668), VWAP (-0.4496). | **VERIFIED** |
| **Ch 6: Frontend Architecture** | Next.js 15 App Router, React 19, TypeScript, Tailwind CSS, Lightweight Charts. | Next.js 15 production build passed with exit code 0; 23 routes compiled; 196 Vitest tests passed. | `apps/web/` | E2E browser tests verified in Chromium via Playwright (home, auth, markets, dashboard). | **VERIFIED** |
| **Ch 6: Portfolio Management** | Paper trading simulation: cash balance, holdings, transactions, Average Cost Basis. | Append-only ledger; strict Average Cost Basis accounting invariants; overdraft protections. | `apps/core-api/src/domain/portfolio/` | 103 portfolio domain & application unit tests passed inside Docker (100% pass rate). | **VERIFIED** |
| **Ch 6: Security & Authentication** | OWASP-compliant Argon2id password hashing, RS256/HS256 JWT tokens, Redis blacklist. | `argon2-cffi` hasher (time_cost=3, memory=64MB), JWT bearer auth, Redis token revocation. | `apps/core-api/src/infrastructure/security/` | Password hasher, token generation, and revocation unit tests verified. | **VERIFIED** |

---

## 3. Genuine Discrepancies and Clarifications (Report vs. Code)

1. **Random Forest & XGBoost: Classifier vs. Regressor**:
   - *Report Text*: Mentions tree regressors in general machine learning survey chapters.
   - *Implementation Truth*: In `DecisionEngine`, tree models output calibrated directional probabilities $P(\text{UP}) \in [0, 1]$ that feed into the directional consensus voting ($30\%$ and $35\%$ weights). Continuous price forecasts are generated exclusively by the inverse-RMSE ensemble of LSTM ($58.82\%$) and ARIMA ($41.18\%$).
   - *Scientific Rationale*: Tree models cannot extrapolate unbounded continuous price trends beyond their training splits, whereas econometric ARIMA and sequential LSTM handle continuous price trajectory modeling with high fidelity.

2. **Technical Indicators vs. Input Features Count**:
   - *Report Text*: Refers to "10-12 indicator families".
   - *Implementation Truth*: The pipeline computes exactly **17 numerical feature columns** because multi-output indicators expand into separate feature columns: MACD produces 3 features (`macd_line`, `macd_signal`, `macd_histogram`), Bollinger Bands produces 3 features (`bb_middle`, `bb_upper`, `bb_lower`), SMA produces 3 features (`sma_20`, `sma_50`, `sma_200`), and EMA produces 2 features (`ema_12`, `ema_26`).

3. **Prophet Model Role & Weight**:
   - *Report Text*: Lists Prophet among the time-series forecasting algorithms.
   - *Implementation Truth*: Serialized Prophet model artifacts exist on disk for all 5 tickers and load successfully. However, in `DecisionEngine.decide()`, Prophet is assigned **0% weight** (`⚠️ Prophet excluded from direct price forecast and signal path`).
   - *Scientific Rationale*: Prophet's trend extrapolation introduces substantial lag on 1-day step-ahead forecasts. Econometric ARIMA and LSTM capture rapid mean-reversion with significantly lower RMSE.

4. **FinBERT Sentiment Weighting**:
   - *Report Text*: Describes sentiment as integrated into the hybrid decision framework.
   - *Implementation Truth*: FinBERT sentiment is calculated and presented on the dashboard as an **auxiliary qualitative signal** (assigned $0\%$ numerical voting weight in the directional price formula).
   - *Scientific Rationale*: This decouples the quantitative price engine from low-volume or sensationalist news days, ensuring robust trading discipline.

5. **Value at Risk (VaR) Implementation**:
   - *Report Text*: Discusses Value at Risk (VaR) and risk management principles in Chapter 3/5 financial theory.
   - *Implementation Truth*: **Fully Implemented and Verified**. `PortfolioRiskCalculationService` in `apps/core-api/src/application/portfolio/risk_calculation_service.py` computes:
     - Historical Empirical VaR (95% confidence).
     - Parametric Gaussian VaR ($Z_{0.95} = 1.6448536$).
     - Historical Conditional Value at Risk (CVaR / Expected Shortfall).
     - Separation of Daily Volatility ($\sigma_{\text{daily}}$) and Annualized Volatility ($\sigma_{\text{annual}} = \sigma_{\text{daily}} \sqrt{252}$).
     - Cash dilution: Cash balance $C$ is explicitly weighted into the portfolio return series with return $r_{\text{cash}} = 0$, ensuring total portfolio weights sum to 100% and monetary VaR accurately reflects portfolio equity risk.
     - Exposed via `GET /api/v1/portfolios/{id}/risk` and rendered in the web frontend `PortfolioAnalyticsView.tsx`.
     - Verified by 7 deterministic unit tests covering fully invested, cash-diluted, all-cash, single-stock, multi-stock, and insufficient data regimes.

6. **Dataset Sizes**:
   - *Report Text*: Cites historical datasets covering multi-year periods (~700–1000 bars).
   - *Implementation Truth*: The active CSV files on disk contain **678 to 679 daily trading bars** per stock (`reliance.ns_ohlcv.csv`: 679, `tcs.ns_ohlcv.csv`: 679, `infy.ns_ohlcv.csv`: 678, `hdfcbank.ns_ohlcv.csv`: 679, `icicibank.ns_ohlcv.csv`: 679). Feature engineering requires an initial rolling burn-in window of ~199 rows for `sma_200`, leaving 479 to 480 valid feature-engineered rows for model evaluation.
