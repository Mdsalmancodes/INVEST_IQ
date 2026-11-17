# INVEST IQ — University Major Project Viva-Voce & Presentation Defense Guide

**Project Title**: INVEST IQ: An Intelligent Stock Market Prediction System Using Hybrid Machine Learning and Sentiment Analysis for Investment Decision Support  
**Degree**: Bachelor of Engineering (B.E.) in Computer Science & Engineering  
**University**: Visvesvaraya Technological University (VTU), Belagavi  
**Evaluation Standard**: VTU Final-Year Major Project Examination (Internal & External Evaluators)  
**Document Classification**: Comprehensive Technical Presentation & Viva Defense Manual  

---

## 1. The 2-Minute Elevator Pitch (How to Open Your Presentation)

> *"Good morning, respected external examiner, internal examiner, and faculty members.  
> 
> My final-year major project is titled **INVEST IQ: An Intelligent Stock Market Prediction System Using Hybrid Machine Learning and Sentiment Analysis for Investment Decision Support**.  
> 
> In traditional financial markets, retail investors face significant information asymmetry. Existing retail tools either rely on isolated technical indicators—which suffer from high false-signal rates—or apply simplistic machine learning algorithms that treat stock prices as standard time series while ignoring market regime shifts, epistemic uncertainty, and qualitative news sentiment.  
> 
> To solve this problem, INVEST IQ introduces a **hybrid quantitative decision-support framework**. Rather than making reckless point predictions, INVEST IQ synthesizes deep sequential neural representations (LSTM), econometric autoregression (ARIMA), non-linear decision trees (Random Forest & XGBoost), domain-specific transformer sentiment analysis (FinBERT), and Explainable AI (TreeSHAP).  
> 
> Crucially, our system implements volatility-scaled Gaussian CDF probability mapping, an explicit indifference deadband to prevent transaction fee churn, and a model dispersion penalty that actively lowers confidence when individual models disagree.  
> 
> The system is architected as an enterprise-grade cloud microservice monorepo using Clean Architecture and Domain-Driven Design in Python FastAPI, with an interactive Next.js 15 React dashboard, backed by PostgreSQL and Redis. Every component is fully operational, thoroughly tested, and ready for live demonstration."*

---

## 2. High-Level System Architecture & Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          PRESENTATION LAYER (Frontend)                      │
│   Next.js 15 (App Router) • React 19 • Tailwind CSS • Lightweight Charts   │
│   Real-time WebSocket Price Feeds • AI Consensus Meters • SHAP Plots       │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │ HTTPS / WSS
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                       CORE API GATEWAY (FastAPI / DDD)                      │
│   Identity & Auth (Argon2id, JWT) • Portfolio Ledger (Average Cost Basis)   │
│   Market Data Caching • Alert Trigger Engine • Redis Pub/Sub Dispatcher    │
└──────────────┬──────────────────────────────────────────────┬───────────────┘
               │ Internal Mutual Auth                         │ Asyncpg / Redis
               ▼                                              ▼
┌──────────────────────────────────────────┐   ┌──────────────────────────────┐
│       AI MICROSERVICE (FastAPI / ML)     │   │      PERSISTENCE & STATE     │
│   • Model Registry (5 Indian Stocks)     │   │   • PostgreSQL 15: Users,    │
│   • 1d/7d/30d Multi-Horizon Forecasting  │   │     Portfolios, Transactions │
│   • Gaussian CDF Consensus & Delta       │   │   • Redis 7: Quote Cache,    │
│   • FinBERT Sentiment Transformer        │   │     Token Revocation Blacklist│
│   • TreeSHAP Feature Attributions        │   │     WebSocket Message Bus    │
└──────────────────────────────────────────┘   └──────────────────────────────┘
```

---

## 3. Deep Dive into Machine Learning & Quantitative Financial Engineering

### 3.1 Why a Hybrid Architecture Instead of a Single Model?
- **Single Model Flaws**:
  - *LSTM alone* excels at memorizing non-linear sequential patterns, but easily overfits in non-stationary financial regimes and tends to lag sudden price trend reversals.
  - *ARIMA alone* provides strong mean-reverting econometric drift baselines, but cannot capture multi-feature non-linear interactions (e.g., volume spikes with momentum divergence).
  - *Decision Trees (RF/XGBoost) alone* capture tabular interactions between technical indicators, but have no innate concept of temporal sequential ordering.
- **The Hybrid Solution**:
  By ensembling continuous econometric drift (ARIMA) with deep sequential representations (LSTM), and combining them with tree ensembles (RF/XGBoost) for directional voting, INVEST IQ balances inductive bias and variance reduction across disparate algorithmic paradigms.

### 3.2 Target Equities Evaluated
The system is validated on 5 blue-chip Indian equities across diverse market sectors listed on the National Stock Exchange (NSE):
1. **RELIANCE.NS** (Reliance Industries Ltd. — Energy / Conglomerate)
2. **TCS.NS** (Tata Consultancy Services Ltd. — IT Services / Large Cap)
3. **INFY.NS** (Infosys Ltd. — IT Services)
4. **HDFCBANK.NS** (HDFC Bank Ltd. — Private Banking & Finance)
5. **ICICIBANK.NS** (ICICI Bank Ltd. — Private Banking & Credit)
*(Alongside **AAPL** as an international benchmark).*

### 3.3 The Core Mathematical Formulations

#### 1. Continuous Price Ensemble (Inverse-RMSE Weighting)
The 1-day ahead price projection $\hat{P}_{t+1}$ is computed via:
$$\hat{P}_{t+1} = 0.5882 \cdot \hat{P}_{\text{LSTM}, t+1} + 0.4117 \cdot \hat{P}_{\text{ARIMA}, t+1}$$
*Rationale*: Inverse out-of-sample RMSE dynamically rewards the historically more accurate model while retaining econometric stabilization from ARIMA.

#### 2. Volatility-Scaled Gaussian CDF Return Mapping
To translate raw price projections into calibrated probabilities without arbitrary heuristics:
$$\hat{r} = \frac{\hat{P}_{t+1} - P_t}{P_t}, \quad Z = \frac{\hat{r}}{\sigma_{20}}$$
$$P_i = \Phi(Z) = \frac{1}{\sqrt{2\pi}} \int_{-\infty}^{Z} e^{-\frac{u^2}{2}} du$$
*Where $\sigma_{20}$ is the 20-day realized historical volatility, and $\Phi(Z)$ is the standard normal cumulative distribution function.*

#### 3. Directional Consensus Probability ($P_{\text{consensus}}$)
$$\begin{aligned}
P_{\text{consensus}} &= 0.20 \cdot P_{\text{LSTM}} + 0.15 \cdot P_{\text{ARIMA}} + 0.30 \cdot P_{\text{RF}} + 0.35 \cdot P_{\text{XGBoost}}
\end{aligned}$$
*Total weights strictly sum to 1.000.*

#### 4. Conviction Delta ($\Delta$) & Triple-Barrier Verdict
$$\Delta = P_{\text{consensus}} - 0.50$$
$$\text{Verdict} = \begin{cases} 
\text{BUY} & \text{if } \Delta > +0.10 \quad (P_{\text{consensus}} > 0.60) \\
\text{SELL} & \text{if } \Delta < -0.10 \quad (P_{\text{consensus}} < 0.40) \\
\text{HOLD} & \text{if } -0.10 \le \Delta \le +0.10 \quad (\text{Indifference Deadband})
\end{cases}$$
*Rationale*: A common flaw in student projects is forcing a binary Buy/Sell on every tick. In real financial markets, trading incurs commissions, slippage, and spread costs. An explicit $\pm 10\%$ indifference deadband protects investors from whipsaw losses in choppy, range-bound markets.

#### 5. Model Dispersion Penalty on Confidence
$$\text{Dispersion} = \sqrt{\sum_{i=1}^{M} \alpha_i (P_i - P_{\text{consensus}})^2}$$
$$\text{Confidence} = 2|\Delta| \cdot \left(1 - \min(1.0, \text{Dispersion})\right)$$
*Rationale*: If the consensus is 65% Buy, but XGBoost says 90% Buy and LSTM says 10% Buy, the nominal confidence must be severely penalized because the models are exhibiting high epistemic disagreement.

### 3.4 Why is Prophet Zero-Weighted in Short-Term Consensus?
- In our empirical evaluations, Facebook Prophet's piecewise linear/logistic trend extrapolation works well for long-horizon seasonal projections (e.g., quarterly retail earnings), but introduces considerable lag on 1-day step-ahead equity forecasting.
- Therefore, Prophet is preserved in the model registry for macro trajectory context, but assigned 0% weight in the 1-day price and directional voting consensus. This proves scientific discernment to the examiners.

### 3.5 FinBERT Sentiment Analysis
- We employ `ProsusAI/finbert`, a BERT model specifically fine-tuned on the Financial PhraseBank dataset.
- Unlike generic NLP models (such as VADER or basic TextBlob), FinBERT understands financial terminology context (e.g., *"Company liabilities decreased"* is correctly classified as **Positive**, whereas generic sentiment models misclassify *"liabilities"* and *"decreased"* as Negative).
- FinBERT outputs positive, neutral, and negative class probabilities, producing a bounded sentiment metric in $[-1.0, +1.0]$. It serves as an auxiliary multi-modal signal alongside the quantitative consensus.

### 3.6 Explainable AI with TreeSHAP
- "Black-box" AI is unacceptable in institutional finance.
- INVEST IQ integrates `shap.TreeExplainer` over gradient boosted trees to compute exact Shapley values from cooperative game theory.
- For every prediction, the top technical indicator drivers (e.g., On-Balance Volume, RSI, MACD signal line) are displayed with exact attribution scores, allowing investors and examiners to understand *why* the model reached its decision.

---

## 4. Software Engineering & Architecture Defense

### 4.1 Domain-Driven Design (DDD) & Clean Architecture
- **Separation of Concerns**: The codebase enforces strict layer boundaries:
  - `Domain Layer`: Pure business entities (`Portfolio`, `Holding`, `Transaction`, `Instrument`), immutable value objects (`Money`, `Quantity`, `HoldingId`), and custom domain exceptions. Contains **zero external dependencies** or database code.
  - `Application Layer`: Orchestrates use cases (`ApplyTransactionUseCase`, `GetCurrentPriceUseCase`).
  - `Infrastructure Layer`: Implements repository interfaces using SQLAlchemy, Redis clients, and HuggingFace pipelines.
  - `Presentation Layer`: FastAPI routers, dependency injection, and Pydantic request/response schemas.

### 4.2 Portfolio Accounting & Financial Invariants
- Implements an **append-only transaction ledger** (`BUY`, `SELL`, `DIVIDEND`, `SPLIT`, `DEPOSIT`, `WITHDRAWAL`).
- Enforces the **Average Cost Basis** method:
  $$\text{New Cost Basis} = \frac{(\text{Current Qty} \times \text{Old Cost}) + (\text{Buy Qty} \times \text{Buy Price})}{\text{Current Qty} + \text{Buy Qty}}$$
- System prevents illegal operations: cash balances cannot drop below zero, short sales are restricted to valid margin policies, and transactions are immutable once committed.

### 4.3 Horizontal Scalability with Redis Pub/Sub
- Real-time market streaming is designed for multi-instance deployment.
- When an alert triggers or a price update arrives, Core API publishes the event to a Redis Pub/Sub channel (`realtime:quotes:*`).
- All active Core API instances subscribe to the pattern, fanning out updates to locally connected WebSockets via an asynchronous `ConnectionManager`.

### 4.4 Cybersecurity & OWASP Compliance
1. **Password Hashing**: Implements modern **Argon2id** (`time_cost=3`, `memory_cost=64MB`, `parallelism=4`), strictly superior to legacy SHA-256 or unpadded bcrypt.
2. **Stateless JWT with State Revocation**: Short-lived JWT access tokens paired with refresh tokens. Revoked tokens are immediately blacklisted in Redis with TTL matching token expiration.
3. **Mutual Internal Service Authentication**: Microservices (`core-api` $\leftrightarrow$ `ai-service`) require a shared cryptographically secure internal token header, preventing unauthorized lateral movement.

---

## 5. Anticipated Examiner Questions & Winning Answers

#### Q1: "Stock market prices follow a Random Walk (Efficient Market Hypothesis). How can machine learning predict stock prices?"
> **Answer**:  
> *"That is an excellent foundational question, Sir/Madam. According to Eugene Fama’s Semi-Strong Efficient Market Hypothesis (EMH), all publicly available information is instantaneously priced in. However, extensive behavioral finance research by Nobel laureate Robert Shiller has demonstrated that markets exhibit short-term informational friction, momentum anomalies, and investor overreaction.  
> INVEST IQ does not claim to predict deterministic future prices with 100% accuracy—such a claim would be mathematically unscientific. Instead, INVEST IQ treats price forecasting as a **probabilistic decision-support system**. By combining mean-reverting econometric drift (ARIMA), momentum features via causal windowing, and sentiment signals from FinBERT, we identify statistical edge. Crucially, our $\pm 10\%$ deadband and dispersion penalty ensure that when market entropy is high, the system issues a **HOLD** recommendation rather than risking capital."*

#### Q2: "Did you use $k$-fold cross-validation to train your models?"
> **Answer**:  
> *"No, Sir/Madam, and doing so would be a fatal flaw in financial time series known as **Look-Ahead Bias** or Data Leakage. In standard $k$-fold cross-validation, future data points are randomly partitioned into the training set to predict past points, which creates artificial, over-optimistic accuracy that fails catastrophically in real-world trading.  
> Instead, we strictly implemented **Walk-Forward Expanding Window Validation**. Models are trained exclusively on historical data $\{X_{\tau} : \tau \le t\}$ and evaluated sequentially on strictly subsequent out-of-sample periods $\{X_{t+1}, \dots, X_{t+k}\}$, accurately mirroring real-time market reality."*

#### Q3: "What happens if there is no news on a particular day for a stock? Does FinBERT fail?"
> **Answer**:  
> *"The system is designed with multi-modal resilience. FinBERT sentiment is decoupled from the quantitative price ensemble: it acts as an auxiliary contextual signal rather than a direct additive term in the price equation. If no fresh news headlines exist within the lookback window, the sentiment score defaults to a neutral zero ($0.0$), and the system relies entirely on the quantitative consensus without raising errors or corrupting price forecasts."*

#### Q4: "Why did you choose FastAPI over traditional Django or Flask?"
> **Answer**:  
> *"We selected FastAPI for three decisive reasons:  
> 1. **Asynchronous Concurrency**: Built on Starlette and `asyncio`, FastAPI handles high-concurrency WebSocket streaming connections and async database I/O (`asyncpg`) with near-C performance.  
> 2. **Pydantic Type Validation**: FastAPI natively enforces strict data contracts and automatic OpenAPI documentation, eliminating payload corruption between the Next.js frontend and Python backend.  
> 3. **Clean Architecture Suitability**: Flask lacks structured dependency injection, and Django is tightly coupled to its ORM and monolithic pattern, whereas FastAPI provides lightweight, modular dependency injection ideal for Clean Architecture and Domain-Driven Design."*

#### Q5: "How does your system explain its predictions to a non-technical investor?"
> **Answer**:  
> *"We integrated **TreeSHAP (SHapley Additive exPlanations)**. Derived from cooperative game theory, Shapley values quantify the exact marginal contribution of each input feature to the final prediction relative to the baseline expectation. On our frontend dashboard, the investor can view an intuitive feature importance bar chart showing whether momentum (RSI), institutional volume (OBV), or trend indicators pushed the verdict toward Buy or Sell."*

#### Q6: "Why are you using Next.js 15 instead of standard create-react-app?"
> **Answer**:  
> *"Create-React-App is officially deprecated by the React team. Next.js 15 with App Router provides React Server Components, server-side caching, automated route optimization, and built-in BFF (Backend-For-Frontend) API routing. This enables rapid initial page loads and secure server-to-server proxying without exposing internal microservice tokens to the client browser."*

---

## 6. Live Demonstration Step-by-Step Walkthrough

When the examiners ask you to demonstrate the project, follow this exact 5-step script:

1. **Step 1: Open the Application & Architecture Overview**
   - Navigate to `http://localhost:3000`.
   - Show the responsive dark-themed dashboard, clean typography, and navigational layout.
   - Mention: *"The frontend is built with Next.js 15 and React 19, connected to our FastAPI Core API."*

2. **Step 2: Market Data & Candlestick Charts**
   - Select `RELIANCE.NS` or `TCS.NS` from the ticker list.
   - Show the interactive TradingView Lightweight Candlestick Chart.
   - Demonstrate switching between 1D, 1W, 1M, and 1Y historical views and hovering over candlesticks to reveal OHLCV data.

3. **Step 3: Trigger Real AI Model Inference**
   - Click on the **AI Analysis / Prediction** tab.
   - Point out the **1-Day (INR 1167.00), 7-Day (INR 1165.12), and 30-Day (INR 1155.56)** multi-horizon forecast cards.
   - Point out the **Consensus Gauge (46.74%)** and explain: *"Because this probability falls within the 40% to 60% range, the Conviction Delta is -0.0326, which falls squarely in our indifference deadband, resulting in a disciplined HOLD recommendation."*
   - Show the **FinBERT News Sentiment Pill** displaying positive financial news and explain how domain-specific NLP operates.
   - Show the **TreeSHAP Indicator Attribution Chart**, highlighting On-Balance Volume and RSI as the primary driving features.

4. **Step 4: Simulated Portfolio & Paper Trading**
   - Navigate to the **Portfolio** tab.
   - Demonstrate placing a simulated Buy transaction for 10 shares of `INFY.NS`.
   - Show how the cash balance decreases, holdings update instantaneously, and the Average Cost Basis is calculated with zero page reload.

5. **Step 5: Show the Code & Test Suite**
   - Switch to your terminal.
   - Run `pytest tests/unit/domain` in `apps/core-api` to demonstrate **173 passed unit tests in <0.5 seconds**.
   - Conclude: *"As demonstrated, INVEST IQ is fully operational, strictly validated, and ready for institutional deployment."*

