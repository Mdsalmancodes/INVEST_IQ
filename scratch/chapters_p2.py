# Chapters 4, 5, and 6 content for INVEST IQ Final Project Report

CHAPTER_4 = {
    "title": "CHAPTER 4: SYSTEM ANALYSIS AND DESIGN",
    "sections": [
        ("4.1 Architectural Overview and Clean Architecture Paradigm", [
            "INVEST IQ is engineered using the Clean Architecture paradigm, formulated by Robert C. Martin, which establishes the absolute separation of concerns through concentric architectural boundaries governed by the Dependency Rule: source code dependencies must point inward toward higher-level policies. The architecture is decomposed into four fundamental concentric layers across both backend microservices (apps/core-api and apps/ai-service):",
            "1. Domain Layer: The innermost core containing Enterprise Business Rules. It encapsulates pure Domain Entities, Value Objects, and Domain Repository Protocols. It has zero external dependencies, containing no references to databases, HTTP frameworks, or external libraries.",
            "2. Application Layer: Encapsulates Application Business Rules through Use Cases. Use cases orchestrate domain entities to execute specific business workflows (e.g., PredictUseCase, EvaluateAlertsUseCase, CalculatePortfolioPnlUseCase). It interacts with external persistence solely through domain protocol interfaces.",
            "3. Infrastructure Layer: Contains external implementations and drivers, including PostgreSQL database access via SQLAlchemy 2, Redis caching and Pub/Sub brokers, the yfinance market data connector, PyTorch neural network checkpoints, and the SHAP TreeExplainer engine.",
            "4. Presentation Layer: The outermost boundary exposing the application to external consumers, comprising FastAPI routers, Pydantic request/response Data Transfer Objects (DTOs), and custom HTTP/WebSocket middleware."
        ]),
        ("4.2 Microservice Decomposition and Bounded Contexts", [
            "The INVEST IQ monorepo decomposes into three independently scalable services:",
            "1. Presentation Tier (apps/web): A modern, reactive client built on Next.js 15, React 19, TypeScript, and Tailwind CSS. It communicates with the backend via REST endpoints for command/query operations and maintains a persistent WebSocket connection for real-time price ticks, portfolio re-calculations, and toast alerts. It implements TanStack Query for client-side caching and state synchronization.",
            "2. Core API Gateway Tier (apps/core-api): The central orchestrator running on Python 3.11 and FastAPI. It encapsulates six primary domain bounded contexts: Auth (Argon2 hashing, JWT rotation), Portfolio (double-entry ledger with 8 transaction types and Decimal precision), Market Data (OHLCV bars, corporate actions, Redis caching), Watchlists (multi-list management and pinning), Alerts (asynchronous condition evaluation), and Realtime (WebSocket connection manager and Redis Pub/Sub dispatcher).",
            "3. Predictive Intelligence Tier (apps/ai-service): An isolated computational microservice housing the 6 machine learning model families, the 10-indicator feature engineering engine, the Hybrid Decision Engine, and the SHAP TreeExplainer. It persists model artifacts and prediction runs locally and exposes internal endpoints accessible solely by the Core API."
        ]),
        ("4.3 Security Architecture and AI Gateway Pattern", [
            "INVEST IQ implements the AI Gateway Pattern to ensure that machine learning models and inference pipelines are never exposed directly to the public internet:",
            "- Internal Service Authentication: apps/ai-service implements InternalServiceAuthMiddleware, which intercepts all incoming requests to /api/v1/ml/* and strictly enforces the presence of an X-Internal-Service-Token header matching a private shared secret. Any direct request from external clients is immediately rejected with HTTP 403 Forbidden.",
            "- Core API Proxy: apps/core-api acts as the API Gateway. All client requests for predictions (/api/v1/ai/predict), recommendations, forecasts, and sentiment pass through the ai_proxy_router, where user authentication, session validation, and Role-Based Access Control are enforced before routing to the AI microservice via an internal HTTP client.",
            "- Role-Based Access Control (RBAC): The system enforces four roles: USER (Basic access), PRO_USER (Premium access), ADMIN, and SUPER_ADMIN. Read-only AI endpoints are available to all authenticated users, while administrative endpoints (model training, retraining, status inspection, and version deletion) strictly require ADMIN or SUPER_ADMIN privileges.",
            "- Token Blacklisting & Rate Limiting: On user logout, the unique JWT identifier (jti) is blacklisted in Redis with a Time-To-Live (TTL) matching its remaining lifespan. RateLimitMiddleware enforces fixed-window rate limiting in Redis, preventing abuse while failing open in the event of temporary Redis unavailability."
        ]),
        ("4.4 Unified Real-Time Architecture (WebSockets and Redis Pub/Sub)", [
            "To support real-time market updates without inefficient client polling, INVEST IQ implements a unified real-time streaming engine powered by WebSockets and Redis Pub/Sub:",
            "- ConnectionManager: Maintained in core-api, ConnectionManager tracks active WebSocket connections per authenticated user, supporting multiple simultaneous browser tabs. Each connection is paired with a SubscriptionRegistry tracking subscribed topic channels.",
            "- Single Shared Endpoint: Clients connect to a single endpoint (/api/v1/realtime/ws?token=<jwt>), which executes authentication during the handshake, initiates a concurrent 15-second heartbeat loop, and processes topic subscriptions (e.g., quote:RELIANCE.NS, watchlist, portfolio).",
            "- Redis Pub/Sub Fan-Out: Market data polling services, portfolio recalculation jobs, and alert evaluators publish updates to designated Redis channels. RealtimeService subscribes to Redis channels and dispatches frames to locally connected clients across horizontally scaled core-api instances."
        ]),
        ("4.5 Database and Persistence Design", [
            "The relational database schema is implemented in PostgreSQL 16 using SQLAlchemy 2.0 async ORM and versioned via Alembic migrations. The schema comprises eleven core tables:",
            "- users: Primary identity table (UUID primary key, email, hashed_password, role, is_active, token_version).",
            "- login_history: Audit table tracking IP address, user agent, login timestamp, and success status.",
            "- instruments: Reference equity table (symbol, exchange, name, sector, currency, is_active).",
            "- ohlcv_bars: Historical daily price bars (instrument_id, bar_time, open, high, low, close, volume).",
            "- portfolios: User portfolio entity (user_id, name, cash_balance, currency).",
            "- transactions: Double-entry ledger (portfolio_id, instrument_id, type [BUY, SELL, etc.], quantity, price, fees, executed_at).",
            "- holdings: Derived aggregate holding positions (portfolio_id, instrument_id, quantity, cost_basis).",
            "- watchlists & watchlist_items: Multi-list watchlist management with item pinning and ordering.",
            "- alerts: User-configured alert rules (instrument_id, condition, threshold, is_active, last_triggered_at).",
            "- notifications: Generated in-app alert notifications with read-state tracking.",
            "Model Registry Persistence: In the AI service, model versions and immutable prediction runs are persisted using structured local JSON and append-only JSONL files, maintaining full provenance without database coupling."
        ]),
        ("4.6 Detailed UML Design Models", [
            "The structural and behavioral design of INVEST IQ is documented through standardized UML diagrams:",
            "- Use Case Model: Captures interactions between primary actors (Guest, Retail Investor, System Administrator) and core system capabilities (Authentication, Watchlist Management, Real-Time Streaming, AI Prediction, Model Retraining).",
            "- Component Diagram: Illustrates the physical packaging of Next.js web components, FastAPI Core API routers, Redis Pub/Sub message broker, PostgreSQL storage, and the internal AI Service ML modules.",
            "- Data Flow Diagrams (DFD): DFD Level 0 (Context Diagram) depicts high-level data flow between the user, external market APIs, and INVEST IQ. DFD Level 1 decomposes the pipeline into Authentication, Market Data Ingestion, ML Feature Engineering, Decision Synthesis, and WebSocket Streaming.",
            "- Sequence Diagrams: Document step-by-step messaging for: (1) End-to-end user authentication and JWT issuance; (2) AI prediction request proxied through Core API with SHAP attribution generation; (3) Real-time price tick broadcast and asynchronous alert triggering.",
            "- Activity Diagrams: Detail the sequential operational workflow executed by the Hybrid Decision Engine when reconciling continuous price forecasts and classification probabilities."
        ])
    ]
}

CHAPTER_5 = {
    "title": "CHAPTER 5: METHODOLOGY AND MACHINE LEARNING DESIGN",
    "sections": [
        ("5.1 Market Data Acquisition and Pipeline Engineering", [
            "The market data ingestion pipeline acquires historical and daily OHLCV bar data for equities listed on the National Stock Exchange of India (NSE) via the yfinance provider abstraction. The ingestion module implements robust validation, cleaning, and causal alignment:",
            "1. Integrity Validation: Every ingested bar is subjected to structural sanity checks: High >= max(Open, Close), Low <= min(Open, Close), Low > 0, Volume >= 0. Corrupted or unaligned bars are quarantined.",
            "2. Handling Missing Data: Exchange holidays and trading halts are handled via causal forward-filling (ffill) of price series and zero-filling of trading volume. Backward-filling is strictly prohibited to prevent look-ahead bias.",
            "3. Temporal Splitting: Data splitting for training, calibration, and out-of-sample testing is strictly chronological, eliminating standard k-fold random shuffling to preserve the arrow of time."
        ]),
        ("5.2 Technical Indicator Feature Engineering", [
            "INVEST IQ implements a feature engineering engine calculating 10 technical indicators as pure vectorized pandas operations across four analytical dimensions:",
            "1. Trend Indicators: Simple Moving Average (SMA_10, SMA_20, SMA_50, SMA_200), Exponential Moving Average (EMA_12, EMA_26), and Average Directional Index (ADX_14) measuring trend strength.",
            "2. Momentum Indicators: Relative Strength Index (RSI_14) using Wilder's exponential smoothing method: RSI = 100 - (100 / (1 + RS)), where RS = Average Gain / Average Loss; Moving Average Convergence Divergence (MACD): MACD Line = EMA_12 - EMA_26, Signal Line = EMA_9(MACD Line), Histogram = MACD Line - Signal Line; and Rate of Change (ROC_10): ROC = ((Close_t - Close_{t-10}) / Close_{t-10}) * 100.",
            "3. Volatility Indicators: Bollinger Bands (20-period SMA +/- 2 * 20-period standard deviation), and Average True Range (ATR_14) modeling market volatility.",
            "4. Volume-Price Indicators: Volume-Weighted Average Price (VWAP): VWAP = sum(Price * Volume) / sum(Volume), and On-Balance Volume (OBV) measuring cumulative volume pressure.",
            "Feature Matrix Construction: Indicators are aligned into an immutable FeatureMatrix. Minimum lookback requirements (e.g., 200 bars for SMA_200) are enforced as burn-in windows, discarding initial NaN rows while preserving full causal alignment."
        ]),
        ("5.3 Machine Learning and Time-Series Model Implementation", [
            "The platform implements six distinct algorithmic model families:",
            "1. PyTorch LSTM Forecaster: A multi-layer recurrent neural network (nn.LSTM) with a 60-day historical lookback window, hidden size of 64, and 2 recurrent layers. It outputs continuous multi-step price trajectories across 7-day and 30-day forecast horizons.",
            "2. statsmodels ARIMA: An econometric autoregressive integrated moving average model configured with order (5, 1, 0), capturing linear temporal autocorrelation and short-term autoregressive trends.",
            "3. Facebook Prophet: A decomposable Generalized Additive Model implemented with CmdStan, modeling structural trend changepoints and multi-period seasonality (weekly day-of-week and annual cycles).",
            "4. Scikit-Learn Random Forest Classifier: An ensemble of 100 decorrelated decision trees predicting next-day directional movement (Up vs. Down) based on the 10 technical indicators.",
            "5. XGBoost Classifier: An extreme gradient-boosted decision tree ensemble (XGBClassifier) optimizing regularized logistic loss to compute directional price movement probabilities.",
            "6. HuggingFace FinBERT Sentiment Engine: The ProsusAI/finbert transformer model fine-tuned on Financial PhraseBank, classifying financial text into Positive, Negative, or Neutral sentiment with calibrated softmax confidence scores."
        ]),
        ("5.4 The Hybrid Decision Engine and Recommendation Synthesis", [
            "The Hybrid Decision Engine synthesizes the outputs of all six models into an explainable investment verdict (BUY, SELL, or HOLD):",
            "- Dynamic Weighting Matrix: Models are assigned base confidence weights summing to 1.0: Random Forest = 0.22, XGBoost = 0.22, LSTM = 0.20, Prophet = 0.14, ARIMA = 0.12, FinBERT = 0.10.",
            "- Degradation & Exclusion Logic: The engine dynamically excludes models that fail minimum history thresholds, models with missing data (e.g., FinBERT when no news text is provided), or classifiers where training data exhibits single-class distribution. The remaining weights are re-normalized to 1.0.",
            "- Disagreement Veto & Volatility Filtering: If tree classifiers indicate an upward movement but continuous regression models (LSTM/ARIMA) forecast an impending decline, or if ATR volatility exceeds historical norms, the engine issues a defensive HOLD verdict to protect capital.",
            "- Confidence Calibration: The aggregate confidence score combines average model confidence with an inter-model agreement factor, rewarding consensus and penalizing high signal variance."
        ]),
        ("5.5 Explainable AI Module (SHAP Feature Attributions)", [
            "To resolve the black-box opacity of machine learning recommendations, INVEST IQ integrates Shapley Additive Explanations:",
            "- TreeExplainer Integration: ShapExplainerService wraps shap.TreeExplainer for the Random Forest and XGBoost classifiers, evaluating exact marginal contributions across all 10 technical indicators in polynomial time O(T L D^2).",
            "- Client-Facing Payload: The top 8 feature attributions are packaged into an ExplainabilityPayload indicating whether each indicator pushed the recommendation toward a BUY or SELL verdict.",
            "- User Transparency: The Next.js frontend renders these attributions as an interactive visual waterfall chart, allowing retail investors to understand the exact technical indicators driving the recommendation."
        ]),
        ("5.6 Leakage Prevention and Chronological Validation", [
            "In quantitative time series, look-ahead leakage invalidates empirical results. INVEST IQ enforces strict leakage prevention measures:",
            "1. StandardScaler is fit exclusively on training data and applied causally to validation and test windows.",
            "2. Technical indicators are computed using backward-looking rolling windows only.",
            "3. Validation follows a 3-window nested expanding walk-forward architecture, ensuring that model parameters are frozen before evaluating out-of-sample test bars."
        ])
    ]
}

CHAPTER_6 = {
    "title": "CHAPTER 6: IMPLEMENTATION",
    "sections": [
        ("6.1 Technology Stack and Toolchain Integration", [
            "The complete technology stack across the INVEST IQ monorepo comprises:",
            "- Presentation Layer: Next.js 15, React 19, TypeScript, Tailwind CSS, TanStack Query, Framer Motion, lightweight-charts.",
            "- Application & Gateway Layer: Python 3.11, FastAPI, Pydantic v2, Starlette Middleware, httpx async client.",
            "- Machine Learning Engine: PyTorch 2.3, Scikit-Learn 1.4, XGBoost 2.0, statsmodels 0.14, Facebook Prophet 1.1 (CmdStan), HuggingFace Transformers, SHAP 0.45.",
            "- Persistence & Caching: PostgreSQL 16 (relational database), Async SQLAlchemy 2.0, Alembic (migrations), Redis 7.2 (Pub/Sub message broker, session cache, rate-limiting store).",
            "- Quality Assurance: pytest 8.x, pytest-asyncio, Playwright (end-to-end testing), Vitest."
        ]),
        ("6.2 Monorepo Directory and Module Organization", [
            "The codebase is structured as a Turborepo monorepo enforcing Clean Architecture boundaries:",
            "- apps/web: Next.js frontend application containing route handlers, features (ai, auth, market-data, portfolio, watchlist, alerts), and UI components.",
            "- apps/core-api: Enterprise backend service containing domain bounded contexts (auth, portfolio, market_data, watchlist, alerts, notifications), application use cases, infrastructure adapters (database, redis, realtime), and presentation routers.",
            "- apps/ai-service: Predictive intelligence microservice containing ML domain entities, feature engineering pipelines, model implementations, Decision Engine, and SHAP explainer.",
            "- packages/ui, packages/config, packages/validation: Shared TypeScript packages providing reusable design tokens, configuration schemas, and validation utilities."
        ]),
        ("6.3 Backend Core API Implementation", [
            "apps/core-api implements Clean Architecture across domain, application, infrastructure, and presentation layers:",
            "- Asynchronous Use Cases: All business operations are encapsulated as standalone use case classes (e.g., RegisterUserUseCase, CreateTransactionUseCase, EvaluateAlertsUseCase).",
            "- Double-Entry Financial Accounting: Portfolio operations strictly enforce double-entry ledger bookkeeping. Every asset purchase or sale updates cash balances and holding quantities atomically with Decimal precision.",
            "- Security & Middleware: Enforces SecurityHeadersMiddleware (HSTS, CSP, X-Frame-Options), RateLimitMiddleware (fixed-window Redis rate limiter), and RBAC dependencies (require_role)."
        ]),
        ("6.4 Machine Learning Predictive Service Implementation", [
            "apps/ai-service operates as an independent microservice dedicated to machine learning execution:",
            "- InternalServiceAuthMiddleware: Enforces private service token verification (X-Internal-Service-Token) on all ML endpoints.",
            "- Model Registry & Persistence: Models are managed via FileSystemModelRegistryRepository, persisting model metadata, hyperparameters, and artifact paths as structured JSON records.",
            "- Prediction Runs: Historical prediction runs and forecasts are stored in append-only JSONL files per symbol, maintaining a tamper-evident record of all algorithmic outputs."
        ]),
        ("6.5 Unified WebSocket & Real-Time Engine Implementation", [
            "The real-time streaming infrastructure in core-api bridges Redis Pub/Sub to browser WebSocket clients:",
            "- ConnectionManager tracks active user connections and subscribed topic channels.",
            "- Background streaming services (MarketDataStreamingService, WatchlistStreamingService, PortfolioStreamingService, AiPredictionStreamingService) periodically poll data and publish delta frames to Redis.",
            "- AlertEvaluationStreamingService listens to real-time quote ticks on Redis Pub/Sub, evaluates active user alerts asynchronously, and dispatches instant push notifications when thresholds are crossed."
        ]),
        ("6.6 Frontend Presentation Client Implementation", [
            "apps/web delivers a modern, responsive user experience for retail investors:",
            "- AI Analytics Dashboard (/dashboard/ai): Displays the aggregate BUY/SELL/HOLD recommendation card, calibrated confidence percentage, multi-model forecast comparison charts (LSTM vs. ARIMA vs. Prophet), FinBERT sentiment gauge, and interactive SHAP feature explanation panel.",
            "- Portfolio Ledger (/dashboard/portfolios): Interactive portfolio manager tracking double-entry holdings, unrealized/realized P&L, transaction history, and dynamic sector allocation charts.",
            "- Real-Time Synchronization: useRealtime WebSocket hook manages persistent connections, automatic reconnects, and reactive UI state updates upon receiving tick frames."
        ]),
        ("6.7 Verified Application Screens and Visual Evidence", [
            "The implemented INVEST IQ application screens provide verifiable evidence of operational readiness:",
            "- Figure 6.1 (UI Screenshot): Next.js 15 Reactive Dashboard displaying real-time market overview, live portfolio allocation breakdown, and recent stock price trajectories.",
            "- Figure 6.2 (UI Screenshot): AI Predictive Analytics Interface displaying multi-model price forecasts, FinBERT sentiment breakdown, and the interactive SHAP feature explanation panel.",
            "- Figure 6.3 (UI Screenshot): Core API Interactive Swagger Documentation (OpenAPI) showcasing authenticated endpoints across Auth, Market Data, Portfolio, AI Proxy, and Real-Time WebSockets."
        ])
    ]
}
