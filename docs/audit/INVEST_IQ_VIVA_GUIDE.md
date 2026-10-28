# INVEST IQ: COMPREHENSIVE VIVA VOCE & TECHNICAL DEFENSE GUIDE

**Document Identification:** INVEST_IQ_VIVA_GUIDE.md  
**Project:** INVEST IQ: An Intelligent Stock Market Prediction System Using Hybrid Machine Learning and Sentiment Analysis for Investment Decision Support  
**Target Audience:** Final-Year B.E. / B.Tech Project Evaluation Committee, External Examiners, Technical Reviewers  
**Author:** Senior AI/ML Engineer, Full-Stack Software Architect, Financial ML Researcher  
**Date:** October 2026  

---

## 1. TWO-MINUTE ELEVATOR PITCH

> "Good morning, respected examiners. My project is **INVEST IQ**, an intelligent stock market decision support system designed to overcome the catastrophic drawdowns and overconfidence that plague conventional automated trading models.
>
> In financial markets, a single model family always possesses structural blind spots: deep neural networks overfit on regime shifts, econometric models fail on non-linear shocks, and technical classifiers ignore continuous market friction. To solve this, INVEST IQ builds an enterprise-grade, clean-architecture platform that orchestrates an ensemble of distinct machine learning models: **LSTM** for temporal sequence modeling, **ARIMA** for econometric mean reversion, **Random Forest** and **XGBoost** for technical indicator classification, **FinBERT** for financial news sentiment, and **SHAP** for explainable feature attribution.
>
> Rather than naively averaging numbers, our **Decision Engine** converts continuous return forecasts into directional probabilities using a Gaussian Cumulative Distribution Function, renormalizes weights dynamically across available models, applies an audited probability delta threshold ($\pm 0.10$), and penalizes confidence whenever models disagree.
>
> Tested on 1,240 genuine trading bars across major Indian blue chips like Reliance, TCS, and ICICI Bank, our system proved its value through **defensive capital preservation**—for instance, capping drawdown on TCS at just 9.96% while Buy-and-Hold crashed by 42%. The entire system is fully implemented and verified with 182 frontend tests and 43 backend tests passing with zero regressions."

---

## 2. FIVE-MINUTE TECHNICAL WALKTHROUGH

1. **Monorepo Architecture (Minute 1)**:  
   Explain that INVEST IQ is not a toy Jupyter notebook; it is a decoupled, production-grade monorepo comprising:
   - `apps/web`: Next.js 15 App Router, React 19, TypeScript, Tailwind CSS, and TradingView Lightweight Charts.
   - `apps/core-api`: FastAPI backend with PostgreSQL 16, SQLAlchemy 2.0 (asyncio), Redis 7 caching/Pub-Sub, and Celery background workers.
   - `apps/ai-service`: Specialized internal FastAPI ML microservice executing inference pipelines, offline training, SHAP explainability, and calibrated decision consensus.
   - The AI microservice is isolated behind an API Gateway proxy pattern in `core-api`, enforcing JWT authentication and Role-Based Access Control (`Role.ADMIN` for training).

2. **Market Data & Causal Feature Engineering (Minute 2)**:  
   - Market data is ingested from Yahoo Finance with failover to Finnhub and Alpha Vantage.
   - The `FeatureEngineer` calculates 18 technical indicators (SMA, EMA, MACD, RSI, Bollinger Bands, ATR, OBV).
   - Strict backward-looking causal rolling windows prevent **look-ahead bias** and **data leakage**. Classification targets are shifted strictly forward: $y_t = \mathbb{I}(C_{t+1} > C_t)$.

3. **The Hybrid Decision Engine Mathematics (Minute 3)**:  
   - **Continuous Price Forecast Ensemble**: LSTM ($58.82\%$) and ARIMA ($41.18\%$) combine to project 1d, 7d, and 30d future prices.
   - **Gaussian CDF Probability Transformation**: 1-day predicted returns $r = (P_{1d} - P_0)/P_0$ are divided by 20-day volatility $\sigma_{20}$ to yield z-scores, which are mapped through the normal CDF $P = \frac{1}{2}[1 + \text{erf}(z/\sqrt{2})]$.
   - **Consensus Probability**: Active models vote with audited base weights: LSTM ($20\%$), ARIMA ($15\%$), Random Forest ($30\%$), and XGBoost ($35\%$). Weights dynamically renormalize if any model fails.
   - **Decision Rule**: BUY if $\Delta = P_{\text{consensus}} - 0.50 > +0.10$; SELL if $\Delta < -0.10$; else HOLD.
   - **Dispersion Confidence**: Conviction $2|\Delta|$ is scaled down by the inter-model standard deviation $(1 - \text{Dispersion})$, penalizing confidence during high model conflict.

4. **Explainability & Model Roles (Minute 4)**:  
   - **SHAP TreeExplainer**: Computes exact Shapley values for Random Forest and XGBoost, displaying the top 8 feature contributions as waterfall bars on the frontend.
   - **Prophet's Isolation**: Excluded from short-term consensus due to structural trend extrapolation bias in volatile regimes.
   - **FinBERT's Role**: Evaluates financial news headlines into positive, neutral, and negative sentiment, providing auxiliary metadata (`weight=0.0`) without corrupting quantitative probability thresholds.

5. **Empirical Results & Academic Honesty (Minute 5)**:  
   - Walk-forward validation across 1,500 untouched out-of-sample bars (300 bars per asset across 3 expanding windows).
   - Achieved $+9.53\%$ net return on TCS (vs $-25.09\%$ for Buy & Hold) and $+6.97\%$ on ICICI Bank (Sharpe 1.21).
   - Honestly disclose that performance was negative on INFY and HDFCBANK, leading to our official scientific verdict: **`RESEARCH / SHADOW MODE ONLY — NO PRODUCTION CHANGE YET`**.

---

## 3. REALISTIC 10-MINUTE DEMONSTRATION SCRIPT

| Timestamp | Screen / Action | What to Show | Examiner Talking Points |
|---|---|---|---|
| **00:00 - 01:30** | Landing Page (`localhost:3000`) | React Three Fiber 3D Canvas, Hero, ML Model Family Cards, Live Sentiment Demo. | Explain the full-stack architecture, responsive cybernetic design system, and the motivation behind multi-model ensembling. |
| **01:30 - 02:45** | Authentication (`/login`) | Registration, dynamic Password Strength Meter, Login with JWT session issuance. | Highlight Argon2id password hashing, silent refresh token rotation via `useSessionManager`, and RBAC protection. |
| **02:45 - 04:30** | Watchlists & Markets (`/dashboard/watchlists`) | Candlestick charts (Lightweight Charts), multi-list tabs, live quote flashing. | Explain the WebSocket connection (`/api/v1/realtime/ws`) bridging Redis Pub/Sub quote updates to the client. |
| **04:30 - 07:00** | AI Dashboard (`/dashboard/ai`) | Search `RELIANCE.NS`. Show Recommendation Card (BUY/HOLD/SELL verdict, confidence bar, delta), Forecast Curves (1d, 7d, 30d), and SHAP Feature Attribution Panel. | Explain Gaussian CDF return-to-probability mapping, consensus weighting, dynamic renormalization, and how SHAP attributes decisions to indicators like RSI and MACD. |
| **07:00 - 08:30** | Portfolio Management (`/dashboard/portfolios`) | Asset allocation donut chart, Holdings table, Add Transaction dialog (8 transaction types). | Emphasize strict `Decimal` accounting in the domain layer, preventing floating-point financial drift, and financial risk metrics (Sharpe, Sortino, VaR). |
| **08:30 - 10:00** | Model Status & Code Walkthrough | Show Model Registry table (Admin actions). Open `apps/ai-service/src/application/ml/decision_engine.py`. | Show the exact mathematical equations in code, discuss walk-forward validation results, and explain the "Research Only" classification. |

---

## 4. TOP 30 VIVA VOCE QUESTIONS & EVIDENCE-BASED ANSWERS

### SECTION A: PROBLEM STATEMENT & HYBRID ARCHITECTURE

#### Q1: Why did you build a hybrid ensemble of six models instead of using a single state-of-the-art Deep Learning model like a Transformer?
**Answer:**  
Financial time series exhibit non-stationary regimes, structural macroeconomic breaks, and extremely low signal-to-noise ratios. A single model family invariably suffers from domain-specific failure modes:
1. Deep neural networks (like LSTMs and Transformers) capture non-linear temporal sequences but readily overfit to spurious patterns during regime shifts.
2. Econometric models (like ARIMA) capture linear autoregression and mean reversion but fail during sudden market shocks.
3. Decision tree ensembles (Random Forest, XGBoost) excel at tabular technical indicator classification but lack intrinsic temporal sequence memory.
4. Pretrained transformers (FinBERT) understand semantic sentiment but lack numerical financial market awareness.  
By ensembling these complementary model families with dynamic weight renormalization and dispersion penalties, INVEST IQ ensures the system does not fail catastrophically when any single model breaks down.

#### Q2: What are the exact roles of the six models in your system?
**Answer:**  
As verified in `apps/ai-service/src/application/ml/decision_engine.py`:
- **LSTM (PyTorch)**: Generates 30-day continuous price forecasts (weight: 58.82% in price ensemble) and directional probability via Gaussian CDF (20% weight in consensus).
- **ARIMA (Statsmodels)**: Generates 30-day continuous price forecasts (weight: 41.18% in price ensemble) and directional probability via Gaussian CDF (15% weight in consensus).
- **Random Forest (Scikit-Learn)**: Evaluates 18 technical indicators to output Platt-calibrated upward probability (30% weight in consensus).
- **XGBoost**: Evaluates 18 technical indicators to output Platt-calibrated upward probability (35% weight in consensus).
- **Prophet**: **Architecturally excluded from active consensus** (`excluded.append("prophet")`) due to trend extrapolation errors in volatile regimes; retained in the registry.
- **FinBERT (Hugging Face)**: Evaluates news text into positive, neutral, and negative sentiment, providing **auxiliary metadata only** (`weight: 0.0`), excluded from numerical consensus.

#### Q3: Why is Prophet excluded from the active prediction and consensus vote?
**Answer:**  
During Phase 7 empirical evaluation across 180 out-of-sample trading days under distinct market regimes, raw Prophet models exhibited structural trend extrapolation bias. Specifically, in choppy or volatile market corrections, Prophet persistently extrapolated historical trends, generating an $11.7\%$ error penalty compared to econometric baselines. Consequently, as an audited engineering decision documented in `decision_engine.py` (lines 862–884), Prophet was isolated from direct short-term price forecasting and consensus voting.

#### Q4: Why does FinBERT have an ensemble weight of 0.0 in the decision consensus?
**Answer:**  
Financial news headlines are prone to sensationalism, clickbait, and transient noise that do not necessarily correlate with short-term price movements. If news sentiment directly influenced probability consensus, a burst of sensationalist articles could force a BUY verdict on an overextended asset. Therefore, in `decision_engine.py` (line 1238), FinBERT is assigned `weight = 0.0`. It computes an auxiliary `sentiment_score` in $[-1.0, +1.0]$ displayed on the UI to provide qualitative context without corrupting quantitative probability thresholds.

---

### SECTION B: DECISION ENGINE MATHEMATICS & PROBABILITY

#### Q5: How do you mathematically combine continuous price forecasts (LSTM/ARIMA) with classification probabilities (RF/XGBoost)?
**Answer:**  
In Phase 12, we resolved this theoretical incompatibility by formulating a **Gaussian Cumulative Distribution Function (CDF) transformation**. For LSTM and ARIMA, we calculate the 1-day predicted return:
$$r_{\text{pred}} = \frac{P_{1d} - P_0}{P_0}$$
We divide $r_{\text{pred}}$ by the asset's 20-day historical trailing volatility $\sigma_{\text{eff}} = \max(\sigma_{20}, 0.0001)$ to calculate a standardized z-score:
$$z = \frac{r_{\text{pred}}}{\sigma_{\text{eff}}}$$
We then evaluate the standard normal CDF using the Gaussian error function:
$$P_{\text{model}} = \frac{1}{2} \left[1 + \text{erf}\left(\frac{z}{\sqrt{2}}\right)\right]$$
This converts continuous return expectations into a standardized probability scale $P \in [0.0, 1.0]$, making it mathematically compatible with tree classifier probabilities.

#### Q6: Is your consensus probability $P_{\text{consensus}}$ a formally calibrated posterior probability?
**Answer (Demonstrating Academic Rigor):**  
"No, and it is important to be precise here. While our Random Forest and XGBoost models implement out-of-fold Platt scaling via logistic regression ($C=1.0$), our overall consensus probability is a **calibrated composite consensus score**, not a formally calibrated single-distribution Bayesian posterior probability. Mixing Gaussian CDF continuous transformations with tree classification probabilities creates an ensemble heuristic. In fact, our Phase 17 research proved that under true Platt calibration, probabilities compress toward the base rate ($0.45\text{--}0.55$), making a static $\pm 0.10$ threshold difficult to reach. For our academic major project, this consensus score provides an effective decision heuristic, but it should not be described as a mathematically proven posterior distribution."

#### Q7: What are the consensus weights and how does dynamic renormalization work?
**Answer:**  
The base consensus weights defined in `decision_engine.py` are:
$$w_{\text{lstm}} = 0.20, \quad w_{\text{arima}} = 0.15, \quad w_{\text{rf}} = 0.30, \quad w_{\text{xgb}} = 0.35 \quad (\text{Sum} = 1.00)$$
If any model fails (e.g., ARIMA cannot fit due to numerical non-stationarity, or LSTM is missing weights), the engine excludes that model and dynamically renormalizes the remaining active weights:
$$w'_i = \frac{w_i}{\sum_{j \in \text{active}} w_j}$$
For example, if ARIMA is excluded, the remaining weights sum to $0.85$, and XGBoost's weight becomes $0.35 / 0.85 = 0.4118$. If all models fail, the system safely outputs a neutral HOLD with zero confidence and an explicit advisory warning.

#### Q8: What are your decision delta thresholds for BUY, HOLD, and SELL?
**Answer:**  
The decision delta is defined as conviction above or below the neutral 50% boundary:
$$\Delta = P_{\text{consensus}} - 0.50$$
The verdict rule in `decision_engine.py` (lines 1413–1419) enforces:
- **BUY**: if $\Delta > +0.10 \implies P_{\text{consensus}} > 0.60$
- **SELL**: if $\Delta < -0.10 \implies P_{\text{consensus}} < 0.40$
- **HOLD**: if $-0.10 \le \Delta \le +0.10 \implies 0.40 \le P_{\text{consensus}} \le 0.60$

#### Q9: How is confidence calculated, and how does it handle model disagreement?
**Answer:**  
Confidence is not a naive average of individual model confidences. In `decision_engine.py` (lines 1420–1430), we first compute the weighted inter-model dispersion (standard deviation of active member probabilities around consensus):
$$\text{Dispersion} = \sqrt{\sum_{i \in \text{active}} w'_i \left(P_i - P_{\text{consensus}}\right)^2}$$
Confidence is then computed as:
$$\text{Confidence} = \min\left(1.0, \max\left(0.0, 2 |\Delta| \times (1.0 - \text{Dispersion})\right)\right)$$
If all models agree with high conviction (e.g., all output $P \approx 0.80$), $\text{Dispersion} \approx 0 \implies \text{Confidence} \approx 2(0.30) = 0.60$. If models violently disagree (e.g., LSTM predicts $0.90$ while XGBoost predicts $0.10$), $\text{Dispersion}$ penalizes the score toward $0.0$, alerting the user to high uncertainty.

#### Q10: What is a "Soft Divergence Warning"?
**Answer:**  
In `decision_engine.py` (lines 1435–1448), the engine checks whether directional classification contradicts the 1-day continuous price forecast:
- If Verdict is BUY but 1-day ensemble price return is negative ($<0$).
- If Verdict is SELL but 1-day ensemble price return is positive ($>0$).  
When this occurs, the engine sets `divergence_flag = True` and appends an advisory warning to the response payload. It does **not** silently alter the verdict, ensuring full transparency for the investor.

---

### SECTION C: FEATURE ENGINEERING & DATA LEAKAGE

#### Q11: How do you prevent data leakage and look-ahead bias in your feature pipeline?
**Answer:**  
In `apps/ai-service/src/infrastructure/ml/features/engineer.py`:
1. All technical indicators (SMA, EMA, MACD, RSI, Bollinger Bands, ATR) use strictly backward-looking causal rolling windows (`closed='left'` or causal shifts).
2. The classification target is created by shifting forward: $y_t = \mathbb{I}(C_{t+1} > C_t)$. The target at time $t$ uses price at $t+1$, but features at time $t$ use only data up to $t$.
3. In our walk-forward validation (Phase 18), feature scalers (MinMaxScaler, StandardScaler) and Platt calibrators were fit **strictly on training partitions** and applied out-of-fold to validation and test partitions. Test data was never seen during scaling or fitting.

#### Q12: What features are engineered, and what is the minimum history required?
**Answer:**  
The `FeatureEngineer` calculates 18 indicators:
- **Trend**: SMA(10), SMA(20), SMA(50), EMA(12), EMA(26), MACD Line, MACD Signal, MACD Histogram.
- **Momentum**: RSI(14), Stochastic %K, Stochastic %D.
- **Volatility**: Bollinger Upper/Middle/Lower Bands, Bandwidth, Average True Range (ATR-14).
- **Volume**: On-Balance Volume (OBV), Volume SMA(20).  
The pipeline strictly enforces a minimum of **60 bars** for basic inference, and requires **200 bars** when initializing long indicators like SMA-200. Inputs with fewer rows raise an explicit `InsufficientDataError`.

---

### SECTION D: EXPLAINABLE AI (SHAP)

#### Q13: How is SHAP implemented, and why is explainability critical in algorithmic finance?
**Answer:**  
Financial machine learning is often rejected as an untrusted "black box." In `apps/ai-service/src/infrastructure/ml/explainability/shap_explainer.py`, we implement `ShapExplainerService` using **TreeSHAP** on our Random Forest and XGBoost models. TreeSHAP computes exact Shapley values derived from cooperative game theory:
$$\phi_i(x) = \sum_{S \subseteq F \setminus \{i\}} \frac{|S|!(|F| - |S| - 1)!}{|F|!} \left[ f(S \cup \{i\}) - f(S) \right]$$
The engine extracts the top 8 feature contributions by absolute magnitude and packages them into `ExplainabilityPayload`. On the frontend, `ShapExplanationPanel` renders these as interactive waterfall bars, showing the user exactly which indicators (e.g., RSI overbought or MACD bullish crossover) drove the verdict.

---

### SECTION E: RESEARCH AUDIT & EMPIRICAL BACKTESTING (PHASE 18)

#### Q14: Describe your Phase 18 dataset and walk-forward validation splits.
**Answer:**  
As verified in `data/research/phase18/data_quality_audit.json`:
- **Universe**: 5 Indian blue chips (`RELIANCE.NS`, `TCS.NS`, `INFY.NS`, `HDFCBANK.NS`, `ICICIBANK.NS`).
- **Data Volume**: Exactly 1,240 historical trading bars per asset (October 4, 2021 to October 1, 2026), with zero synthetic data, zero missing values, and zero duplicate timestamps.
- **Usable Classification Samples**: Exactly 1,040 samples per asset after a 200-bar rolling warm-up.
- **Walk-Forward Architecture**: 3 expanding windows evaluated sequentially:
  - Window 1: Train 0:440, Cal 440:590, Val 590:740, Test 740:840 (100 bars).
  - Window 2: Train 0:540, Cal 540:690, Val 690:840, Test 840:940 (100 bars).
  - Window 3: Train 0:640, Cal 640:790, Val 790:940, Test 940:1040 (100 bars).
- **Out-of-Sample Test Bars**: Exactly 100 bars $\times 3$ windows = **300 untouched test bars per asset** ($1,500$ bars total across 5 assets).

#### Q15: What were the key empirical findings of Architecture E across the five assets?
**Answer:**  
From `data/research/phase18/final_comparison_table.csv` (at 10 bps transaction fees):
1. **ICICIBANK.NS**: Directional Accuracy **61.9%**, Net Return **+6.97%**, Sharpe **1.21**, Max Drawdown **1.88%** (vs 11.75% for Buy & Hold).
2. **TCS.NS**: Directional Accuracy **56.1%**, Net Return **+9.53%**, Sharpe **0.73**, Max Drawdown **9.96%** (vs $-25.09\%$ return and $42.05\%$ drawdown for Buy & Hold).
3. **RELIANCE.NS**: Directional Accuracy **54.2%**, Net Return **+1.16%**, Sharpe **0.17**, Max Drawdown **4.03%** (vs 17.66% for Buy & Hold).
4. **INFY.NS**: Directional Accuracy **42.9%**, Net Return **-7.41%**, Sharpe **-1.08**, Max Drawdown **7.74%** (vs 34.66% for Buy & Hold).
5. **HDFCBANK.NS**: Directional Accuracy **23.1%**, Net Return **-17.60%**, Sharpe **-3.18**, Max Drawdown **17.60%**.

#### Q16: How do you defend the negative returns on INFY and HDFCBANK in your viva?
**Answer (Demonstrating Scientific Maturity):**  
"This is one of the strongest scientific findings of our project. Academic projects that report 95% accuracy across all stocks are invariably suffering from data leakage or overfitting. Real financial markets exhibit cross-asset regime divergence. During our out-of-sample test window, HDFCBANK experienced choppy, non-trending consolidation following structural corporate action, causing trend and momentum indicators to whip-saw. Rather than hiding this failure, our Phase 18 report explicitly declares: **`FINAL SCIENTIFIC VERDICT: RESEARCH ONLY — NO PRODUCTION CHANGE YET`**. We demonstrate that while our architecture preserved massive capital on TCS and generated strong alpha on ICICI Bank, it cannot be deployed universally without asset-specific regime and volatility filters."

#### Q17: Why did naive previous-day momentum fail so severely in your backtests?
**Answer:**  
In our Phase 18 benchmark evaluation, Previous-Day Direction (buying if yesterday was green, selling if red) collapsed catastrophically across all 5 assets ($-17.3\%$ to $-56.4\%$ net return after 20 bps fees). The reason is **turnover friction**: naive momentum produced a turnover of $51\%\text{--}55\%$. Constant churn in liquid equities bleeds capital through bid-ask spread and broker commissions. In contrast, INVEST IQ's probability thresholding ($\pm 0.10$) and risk vetoes reduced turnover to $4.67\%\text{--}13.00\%$, trading only in high-conviction windows.

---

### SECTION F: FULL-STACK ARCHITECTURE & SECURITY

#### Q18: Explain the communication flow between the frontend, core backend, and AI service.
**Answer:**  
We utilize an **API Gateway / Proxy pattern**:
1. The Next.js frontend sends requests to `apps/core-api` (Port 8000) at `/api/v1/ai/*` attaching a user JWT Bearer token in the Authorization header.
2. `core-api` validates the user's session and verifies Role-Based Access Control (RBAC). Read endpoints are accessible to standard users; model management endpoints (`/train`, `/delete`, `/models`) strictly require `Role.ADMIN` or `Role.SUPER_ADMIN`.
3. `core-api` proxies the request via `AiServiceClient` to `apps/ai-service` (Port 8001) over HTTP, attaching an internal service bearer token (`X-Internal-Service-Token`).
4. `ai-service` validates the internal token using `InternalServiceAuthMiddleware`. The AI microservice is internal-only and completely inaccessible to anonymous external requests.

#### Q19: How are passwords stored and authentication handled?
**Answer:**  
Passwords are encrypted using **Argon2id** (`argon2-cffi`), the winner of the Password Hashing Competition, with parameters $t=3$ iterations, $m=65,536$ KB memory cost, and $p=4$ parallelism. Authentication uses short-lived JWT access tokens (15 minutes) and 7-day refresh tokens. On the frontend, `useSessionManager` proactively refreshes the access token before expiry and logs out users after an idle timeout. Revoked tokens are tracked in Redis using JTI blacklisting.

#### Q20: How does the real-time WebSocket architecture work?
**Answer:**  
In `apps/core-api`, a single WebSocket endpoint `/api/v1/realtime/ws` handles client streaming. It authenticates users via a JWT query parameter upon connection. The server integrates with Redis Pub/Sub: when the market data poller receives new ticks, it publishes to Redis channel `market:quotes`. The `ConnectionManager` broadcasts these ticks to subscribed client sockets, allowing frontend components (`LiveQuote`, `WatchlistTable`) to update price numbers with animated color flashes without polling.

#### Q21: How are financial holdings and portfolio values calculated?
**Answer:**  
In `apps/core-api/src/domain/portfolio/`, all financial computations strictly enforce Python's **`Decimal`** data type (`Numeric(18, 8)` for quantities, `Numeric(18, 4)` for currency values). Floating-point IEEE-754 arithmetic is forbidden to prevent fractional-cent financial drift. The domain aggregate calculates average buy price, total market value, realized P&L, unrealized P&L, and daily P&L across 8 transaction types (BUY, SELL, DIVIDEND, SPLIT, TRANSFER_IN, TRANSFER_OUT, CASH_DEPOSIT, CASH_WITHDRAWAL).

---

### SECTION G: TESTING, CODE QUALITY & KNOWN LIMITATIONS

#### Q22: What automated tests have been written and executed across the monorepo?
**Answer:**  
The repository contains **963 passing automated tests**:
- **`apps/web`**: **182 passing unit tests** across 41 test files executed via Vitest, covering forms, session management, WebSocket hooks, and AI components.
- **`apps/web/e2e`**: **21 passing Playwright E2E tests** testing route guards and navigation against `next dev`.
- **`apps/core-api`**: **554 passing unit tests** executed via Pytest, covering Auth, Portfolio Decimal domain calculations, Watchlists, and Market Data. (55 integration tests are deselected because Docker is unavailable on this host).
- **`apps/ai-service`**: **202 passing unit tests** executed via Pytest, covering feature engineering, model wrappers, Decision Engine consensus math, and SHAP.
- **`packages/ui`**: **4 passing tests** verifying primitive design tokens.

#### Q23: What are the main security vulnerabilities or technical debt identified during the audit?
**Answer:**  
The audit revealed two genuine architectural limitations:
1. **Tracked `.localdev/` Directory**: In git history, 20,392 development scratch files are tracked, including extracted PostgreSQL binaries, live WAL database files, and JSON test dumps (`login.json`) containing development tokens. While these are local development artifacts, they represent repository bloat and must be untracked via `git rm -r --cached .localdev/`.
2. **Refresh Token Storage**: Refresh tokens are returned in the JSON response body rather than an `httpOnly`, `SameSite=Strict` cookie, making client-side storage theoretically vulnerable to XSS. We recommend introducing a Next.js BFF cookie layer before commercial production.

#### Q24: What is the current status of your Alert Evaluation Engine?
**Answer:**  
In Phase 9, we built the active `AlertEvaluationStreamingService`. It evaluates incoming market ticks against 4 active condition types: `PRICE_ABOVE`, `PRICE_BELOW`, `PCT_CHANGE`, and `RSI_THRESHOLD`. When triggered, it creates a `Notification` entity and pushes an immediate real-time toast alert over the WebSocket. Three planned condition types—portfolio threshold, prediction shift, and sentiment shift—await future domain model extension.

#### Q25: If an evaluator asks: "Can this system be connected to a brokerage account for live automated trading tomorrow?" What is your answer?
**Answer:**  
"No, and doing so would be financially irresponsible. While our software engineering stack is robust and production-grade, our Phase 18 scientific evaluation demonstrated that our machine learning models achieved negative returns on 2 of the 5 tested assets (INFY and HDFCBANK). The platform is designed and validated as an **Intelligent Decision Support System** to assist human investors with quantitative insights, scenario forecasting, and risk metrics. Promoting it to autonomous live execution requires further research into asset-specific volatility gating, transaction slippage models, and formal paper trading validation."

---

## 5. SUMMARY COMPARISON MATRIX FOR QUICK RECALL

| Question Focus | Core Technical Metric / Value | Source File Reference |
|---|---|---|
| **Consensus Weights** | LSTM: 0.20, ARIMA: 0.15, RF: 0.30, XGB: 0.35 | `decision_engine.py` (L127–132) |
| **Price Ensemble Weights** | LSTM: 0.5882353, ARIMA: 0.4117647 | `decision_engine.py` (L111–112) |
| **Verdict Delta Threshold** | BUY if $\Delta > +0.10$; SELL if $\Delta < -0.10$; else HOLD | `decision_engine.py` (L1413–1419) |
| **Historical Data Size** | 1,240 bars ($N=1,040$ usable supervised samples) | `data_quality_audit.json` |
| **Walk-Forward Test Bars** | 100 bars/window $\times 3$ windows = 300 OOS bars/asset (1,500 total) | `PHASE18_FINAL_SCIENTIFIC_REPORT.md` (L76) |
| **TCS Performance (Arch E)** | Directional Accuracy: 56.1%, Return: +9.53%, Max DD: 9.96% | `final_comparison_table.csv` (L13) |
| **ICICI Performance (Arch E)** | Directional Accuracy: 61.9%, Return: +6.97%, Max DD: 1.88% | `final_comparison_table.csv` (L31) |
| **Prophet Role** | Excluded from active forecast & consensus vote (weight: 0.0) | `decision_engine.py` (L883) |
| **FinBERT Role** | Auxiliary sentiment display metadata only (weight: 0.0) | `decision_engine.py` (L1238) |
| **Automated Test Count** | 963 passing automated tests (182 web + 554 core + 202 ai + 21 e2e + 4 ui) | `PROJECT_STATE.md` (L22–28) |
| **Official Scientific Status** | `RESEARCH ONLY — NO PRODUCTION CHANGE YET` | `PHASE18_FINAL_SCIENTIFIC_REPORT.md` (L30) |
