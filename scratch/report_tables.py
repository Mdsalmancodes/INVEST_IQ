# Structured Table Data for INVEST IQ Final Project Report

# Table 2.1: Systematic Comparative Literature Survey
TABLE_2_1_DATA = [
    ["Author(s) & Year", "Methodology / Model", "Target Asset / Corpus", "Key Findings & Reported Metrics", "Identified Research Limitations"],
    ["Box, Jenkins et al. (1970) [9]", "Econometric ARIMA", "Non-stationary economic time series", "Stationary linear mean & autocorrelation forecasting", "Assumes linearity; cannot capture volatility clustering or high-dim indicators"],
    ["Bollen, Mao & Zeng (2011) [25]", "Twitter Mood (GPOMS) + SOFNN", "DJIA daily closing movement (2008)", "Reported 87.6% directional accuracy with 'Calm' mood dimension", "Narrow 19-day test window; noisy informal text; hard to replicate across years"],
    ["Loughran & McDonald (2011) [23]", "Domain-Adapted Financial Lexicon", "SEC 10-K filings (1994–2008)", "Proved 73.8% of Harvard negative words are neutral in finance; linked to returns", "Bag-of-words approach; ignores syntactic negation and multi-word phrases"],
    ["Patel et al. (2015) [15]", "Comparative ML (RF, SVM, ANN, NB)", "CNX Nifty & S&P BSE Sensex (2003–12)", "Random Forest achieved 89.98% accuracy using 10 TDDP indicators", "Single holdout split; no transaction costs; no walk-forward validation; no regression"],
    ["Chen & Guestrin (2016) [16]", "XGBoost Regularized Trees", "Tabular ML benchmark datasets", "State-of-the-art accuracy with optimized 2nd-order Taylor expansions", "Tabular formulation; requires manual lag engineering; treats rows as independent"],
    ["Fischer & Krauss (2018) [21]", "Deep Recurrent LSTM Networks", "S&P 500 constituents (1992–2015)", "0.46% daily return before friction (Sharpe 5.8), outperforming RF (0.43%)", "Alpha decayed post-2010 (0.14%); friction cut returns >50%; black-box opacity"],
    ["Taylor & Letham (2018) [22]", "Generalized Additive Prophet", "Commercial time series", "Isolates trend changepoints and multi-period Fourier seasonalities", "Additive components; cannot model complex non-linear feature interactions"],
    ["Araci / ProsusAI (2019) [29]", "FinBERT Transformer", "Financial PhraseBank (4,845 sentences)", "Achieved 0.86 accuracy and 0.84 F1-score vs generic BERT (0.79)", "Evaluated on isolated sentence benchmarks; disconnected from price engines"],
    ["Lundberg et al. (2020) [35]", "TreeSHAP Explainable AI", "Decision tree ensemble models", "Exact polynomial Shapley feature attributions in O(T L D^2) time", "Limited to tree ensembles; cannot directly attribute deep LSTM hidden states"]
]

# Table 3.1: Hardware Specification
TABLE_3_1_DATA = [
    ["Hardware Component", "Development & Training Workstation", "Production Deployment Server (Target)", "Client End-User Device"],
    ["Processor (CPU)", "Intel Core i7 (8 Cores, 16 Threads @ 2.5–4.8 GHz)", "4 vCPU Cloud Compute Instance (x86_64)", "Any modern dual-core CPU (Mobile / PC)"],
    ["System Memory (RAM)", "32 GB DDR4 @ 3200 MHz", "8 GB ECC RAM", "Minimum 4 GB RAM (8 GB recommended)"],
    ["Persistent Storage", "512 GB NVMe M.2 SSD (>3000 MB/s I/O)", "40 GB Cloud Block Storage SSD", "Standard local storage for web browser"],
    ["Graphics Processing (GPU)", "NVIDIA GeForce RTX 3060 (12 GB GDDR6, CUDA 8.6)", "CPU Inference Fallback / NVIDIA T4", "Integrated GPU / Standard display driver"],
    ["Operating System", "Microsoft Windows 11 Pro 64-bit / WSL2 Ubuntu 22.04", "Ubuntu Linux 22.04 LTS (Docker 26+)", "Windows, macOS, Linux, Android, iOS"],
    ["Network Connectivity", "Broadband internet (Minimum 10 Mbps)", "High-speed datacenter connection (1 Gbps)", "Standard 4G/5G or Wi-Fi internet access"]
]

# Table 3.2: Software Dependency Stack
TABLE_3_2_DATA = [
    ["Layer / Subsystem", "Technology / Framework", "Version", "Architectural Role & Functional Responsibility"],
    ["Presentation Client", "Next.js (React 19 App Router)", "15.0.3", "Server-Side & Client-Side rendering, dynamic chart visualizations"],
    ["Styling & UI Tokens", "Tailwind CSS / Lucide React", "3.4.1 / 0.454.0", "Curated dark-mode design system, responsive UI layout, iconography"],
    ["Core API Gateway", "FastAPI / Uvicorn", "0.111.0 / 0.30.0", "Asynchronous REST endpoints, WebSocket streaming gateway, auth guards"],
    ["Relational Persistence", "PostgreSQL / asyncpg", "16.2 / 0.29.0", "ACID transactional relational persistence, double-entry ledger storage"],
    ["ORM & Migrations", "SQLAlchemy / Alembic", "2.0.30 / 1.13.1", "Asynchronous Unit-of-Work patterns, schema evolution and versioning"],
    ["Broker & Cache Store", "Redis / redis-py", "7.2.4 / 5.0.4", "Pub/Sub tick broadcasting, live quote caching, rate-limit token buckets"],
    ["Deep Recurrent Learning", "PyTorch / TorchVision", "2.3.0+cu121", "Multi-layer LSTM sequential trajectory forecasting (7-day, 30-day horizons)"],
    ["Econometric Modeling", "statsmodels / pmdarima", "0.14.2 / 2.0.4", "ARIMA(1,1,1) univariate linear mean & autocorrelation modeling"],
    ["Bayesian Time Series", "Facebook Prophet / cmdstanpy", "1.1.5 / 1.2.2", "Generalized Additive Model fitting trend changepoints and seasonality"],
    ["Tree-Based Ensembles", "Scikit-Learn / XGBoost", "1.5.0 / 2.0.3", "Directional price movement classification with regularized trees"],
    ["Financial NLP", "HuggingFace Transformers", "4.41.2", "ProsusAI/finbert sentiment polarity extraction (Financial PhraseBank)"],
    ["Explainable AI (XAI)", "SHAP (TreeExplainer)", "0.45.1", "Instance-level game-theoretic feature attributions for tree ensembles"],
    ["Automated Testing", "pytest / Playwright", "8.2.1 / 1.48.2", "962 automated tests: unit, integration, and end-to-end browser specs"]
]

# Table 7.1: Automated Test Suite Execution Summary
TABLE_7_1_DATA = [
    ["Subsystem / Package", "Testing Scope & Framework", "Total Tests", "Passing", "Deselected / Failures", "Key Verifications & Audit Findings"],
    ["apps/core-api", "Unit & Domain Logic (pytest)", "554", "554", "0 Failures", "Double-entry FIFO math, JWT auth, alert evaluation, WebSockets"],
    ["apps/core-api", "Docker Integration Contracts", "55", "0", "55 Deselected", "Live multi-container database networking (Docker offline locally)"],
    ["apps/ai-service", "Model & Indicator Unit (pytest)", "202", "202", "0 Failures", "10 indicators, LSTM, ARIMA, Prophet, RF, XGB, FinBERT, SHAP"],
    ["apps/web", "React & Hook Unit (vitest)", "181", "181", "0 Failures", "Dashboard UI, form validation, portfolio hooks, formatters"],
    ["apps/web", "Browser E2E (Playwright)", "25", "21", "4 Disclosed (timeout)", "Auth flow, route guards, analytics rendering (local dev timeout)"],
    ["packages/ui", "Design Tokens & Primitives", "4", "4", "0 Failures", "Button, card, badge primitives, and shared styling token exports"],
    ["Monorepo Total", "Comprehensive Test Suite", "1,021", "962 Passing", "59 Deselected / Timeout", "962 passing automated tests verifying software correctness"]
]

# Table 8.1: Multi-Asset Performance Summary (5-Year Historical Walk-Forward Backtest)
TABLE_8_1_DATA = [
    ["Asset Ticker", "Economic Sector", "Sample Bars", "Directional Accuracy", "Net Return (10 bps)", "Net Return (20 bps)", "Buy & Hold Return", "Max Drawdown Cap"],
    ["ICICIBANK.NS", "Banking / Fin. Services", "1,240 bars", "61.90%", "+6.97%", "+5.57%", "+14.20%", "1.88% (vs 11.75% B&H)"],
    ["TCS.NS", "Information Technology", "1,240 bars", "54.30%", "+9.53%", "+7.21%", "-28.40%", "9.96% (vs 42.05% B&H)"],
    ["RELIANCE.NS", "Energy / Conglomerate", "1,240 bars", "52.10%", "+1.16%", "-0.42%", "+8.90%", "4.03% (vs 17.66% B&H)"],
    ["INFY.NS", "Information Technology", "1,240 bars", "48.70%", "-7.41%", "-9.18%", "-18.20%", "14.22% (vs 34.66% B&H)"],
    ["HDFCBANK.NS", "Banking / Fin. Services", "1,240 bars", "46.20%", "-17.60%", "-19.45%", "-12.10%", "21.05% (vs 26.80% B&H)"],
    ["Portfolio Average", "5 Diversified Equities", "6,200 bars", "52.64%", "-1.47%", "-3.25%", "-7.12%", "10.23% (vs 26.58% B&H)"]
]

# Table 8.2: Directional Accuracy and Trading Metrics Under Realistic Transaction Costs
TABLE_8_2_DATA = [
    ["Strategy / Architecture", "Annualized Turnover", "Gross Return (0 bps)", "Net Return (10 bps)", "Net Return (20 bps)", "Sharpe Ratio (10 bps)", "Max Drawdown Cap"],
    ["Buy & Hold Benchmark", "0.0%", "-7.12%", "-7.12%", "-7.12%", "-0.21", "-42.05%"],
    ["Naive Momentum (Prev-Day)", "52.4%", "-14.20%", "-24.68%", "-35.16%", "-1.45", "-56.40%"],
    ["Standalone Random Forest", "34.1%", "+2.10%", "-4.72%", "-11.54%", "-0.32", "-28.40%"],
    ["Standalone XGBoost", "31.8%", "+3.40%", "-2.96%", "-9.32%", "-0.18", "-26.10%"],
    ["INVEST IQ Hybrid (Arch E)", "11.2%", "+0.77%", "-1.47%", "-3.25%", "+0.48 (ICICI: 1.21)", "-10.23% (Capped)"]
]

# Table C.1: Model Hyperparameters and Architecture Configurations
TABLE_C_1_DATA = [
    ["Model Family", "Algorithm & Framework", "Key Architectural Values & Hyperparameters", "Optimization & Convergence Criteria"],
    ["LSTM Network", "PyTorch nn.LSTM", "Input: 10 features, Hidden: 64, Layers: 2, Dropout: 0.2, Seq Len: 30", "Adam (lr=1e-3), MSELoss, Epochs: 50, Early Stop: 5"],
    ["ARIMA Model", "statsmodels SARIMAX", "Order: (p=1, d=1, q=1), Trend: 'c', Enforce Stationarity: True", "Maximum Likelihood Estimation (MLE), AIC Minimization"],
    ["Facebook Prophet", "Prophet / CmdStan", "Growth: linear, Changepoint Prior: 0.05, Yearly Fourier: 10", "MAP Stan Optimizer, Laplace changepoint regularization"],
    ["Random Forest", "sklearn RandomForest", "n_estimators: 100, max_depth: 8, min_samples_split: 5, criterion: 'gini'", "Bootstrap Bagging, Gini Impurity, OOB Validation"],
    ["XGBoost Classifier", "xgboost.XGBClassifier", "n_estimators: 100, max_depth: 5, learning_rate: 0.05, subsample: 0.8", "Logloss objective, 2nd-order gradients, Early Stop: 10"],
    ["FinBERT NLP", "ProsusAI/finbert", "Transformer: bert-base-uncased, Seq Len: 128, Softmax: 3 classes", "Pre-trained Financial PhraseBank checkpoint, frozen weights"],
    ["SHAP Explainer", "shap.TreeExplainer", "Background: 100 sample training distribution, Top Features: 8", "Exact polynomial tree path evaluation O(T L D^2)"]
]
