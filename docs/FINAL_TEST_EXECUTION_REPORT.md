# INVEST IQ — FINAL TEST EXECUTION REPORT

**Document:** Comprehensive Automated & Integration Test Verification Report  
**Test Harness:** Pytest (Backend services), Vitest (Web frontend), React Testing Library  
**Target Platform:** INVEST IQ Local Execution Environment  
**Date:** November 2026  

---

## 1. Test Suite Summary Table

| Service / Subsystem | Test Suite Framework | Total Tests | Passed | Failed | Skipped / Warn | Pass Rate |
|---|---|---|---|---|---|---|
| **Core API Gateway** | Pytest + Asyncio | 602 | 602 | 0 | 0 | **100.0%** |
| **AI Machine Learning Microservice** | Pytest + Asyncio | 387 | 387 | 0 | 0 | **100.0%** |
| **Web Frontend Components & Hooks** | Vitest + React Testing Library | 196 | 196 | 0 | 0 | **100.0%** |
| **Deterministic Invariant Suite** | Python Live Verification | 10 | 10 | 0 | 0 | **100.0%** |
| **Next.js Production Build** | Next.js Compiler (`pnpm build`) | 1 | 1 | 0 | 0 | **100.0%** |
| **TOTALS** | | **1,196** | **1,196** | **0** | **0** | **100.0%** |

---

## 2. Core API Test Suite Breakdown (602 Tests)

- **Authentication & RBAC:** User registration, duplicate email rejection, Argon2id verification, JWT signing & verification, expired token rejection, invalid secret rejection, token version revocation, RBAC role guard enforcement (`User`, `Admin`, `Super Admin`).
- **Portfolio Management:** Portfolio creation, update, deletion, listing, multi-currency support, user scoping, resource ownership isolation.
- **Transactions & Ledger Accounting:** Buy execution, sell execution, average cost basis calculation, realized gain tracking, dividend recording, stock split adjustments, cash movement (deposit, withdrawal), overselling validation (cannot sell more shares than held).
- **Portfolio Intelligence & Risk:** CAPM Beta calculation, Jensen's Alpha, Treynor Ratio, historical 95% VaR, parametric 95% VaR, CVaR / Expected Shortfall, cash dilution invariance, sector allocation, Herfindahl-Hirschman Index (HHI).
- **Market Data & Instruments:** Quote retrieval, historical bar querying, corporate actions listing, symbol canonicalization, graceful fallback on third-party outage.
- **Financial News & Sentiment:** Market-wide news feed, ticker-filtered company news, FinBERT NLP scoring proxy, honest "No Coverage" handling.
- **AI Proxy Router:** Admin-gated MLOps background job queueing, model version promotion, model rollback, worker heartbeat status, prediction history proxy.
- **Real-Time Streaming:** WebSocket protocol upgrade, heartbeat ping/pong, real-time price tick broadcasting, portfolio PnL push streaming.

---

## 3. AI Service Test Suite Breakdown (387 Tests)

- **Deep Recurrent Neural Networks (PyTorch LSTM):** Tensor construction, sequence sliding windows, train-only MinMaxScaler normalization, loss minimization, forward-step inference.
- **Econometric Time-Series (ARIMA):** ADF stationarity test, autoregressive order fitting, differencing transformation, inverse transform reconstruction.
- **Tree-Based Ensembles (Random Forest & XGBoost):** Technical indicator engineering (RSI, MACD, Bollinger Bands, ATR), training pipeline, cross-validation, feature importances.
- **NLP Sentiment Analysis (FinBERT):** Batch tokenization, attention masking, logit softmax calculation, volume-weighted aggregate scoring.
- **Decision Engine & Explainability:** Multi-model consensus weighting, dynamic ATR volatility filtering, TreeSHAP Shapley value computation.
- **Modern Portfolio Theory (MPT) & Optimization:** Efficient frontier derivation, Max Sharpe portfolio optimization, Minimum Variance portfolio optimization, Capital Allocation Line (CAL).
- **Monte Carlo Simulation Engine:** Geometric Brownian Motion (GBM) stochastic simulation across 100, 500, 1,000, and 5,000 runs; confidence interval fan generation (p5, p25, p50, p75, p95).
- **MLOps Job Queue & Registry:** Redis distributed locking, job lifecycle state transitions (`queued` → `running` → `validating` → `completed`), worker heartbeat emission, orphan job recovery, model promotion, and rollback.

---

## 4. Web Frontend Test Suite Breakdown (196 Tests)

- **Model Administration Center (`ModelStatus.test.tsx`):** Worker heartbeat badge, online/offline detection, background job enqueue form, live job progress bars, promote button, rollback confirmation dialog.
- **Market Data & Technical Charts (`TradingViewWidget.test.tsx`, `InstrumentDetails.test.tsx`):** TradingView container mounting, symbol formatting (`NSE:`, `BSE:`, `NASDAQ:`), script load error detection, automated fallback to native `lightweight-charts`.
- **Portfolio Analytics & Performance:** Asset allocation pie charts, historical performance curves, correlation heatmap matrix, risk gauge cards.
- **Stock News & Sentiment Card (`NewsSentimentCard.tsx`):** Bullish/Bearish sentiment meter, confidence percentage, "NO COVERAGE" fallback badge.

