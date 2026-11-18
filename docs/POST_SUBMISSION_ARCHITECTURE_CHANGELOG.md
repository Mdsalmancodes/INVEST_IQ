# INVEST IQ — POST-SUBMISSION ARCHITECTURE CHANGELOG

**Subject:** Software, Architectural & Machine Learning Evolution Record  
**Baseline Submission:** VTU University Major Project Report (Submitted October 2026, Preserved Untouched)  
**Current Production Release:** `v2.6.0-ultimate-ready` (November 2026)  

---

## 1. University Report Preservation Notice

> **IMPORTANT:** All submitted university project reports, thesis chapters, and academic deliverables located in `docs/` and repository root directories remain **strictly preserved and immutable**. This changelog documents the professional software engineering, MLOps, and quantitative finance advancements implemented beyond the academic submission baseline.

---

## 2. Chronological Advancement Matrix

### 2.1 Distributed MLOps & Autonomous Job Queue (Phase 3 & 4)
- **Baseline State:** Model retraining was invoked synchronously inside HTTP route handlers, causing browser timeouts (HTTP 504) and memory spikes.
- **Advanced State:**
  - Designed and deployed Redis-backed asynchronous FIFO job queue (`ml:training:queue`).
  - Added distributed lock guards (`ml:training:locks:{symbol}:{family}`) to prevent concurrent duplicate training.
  - Implemented continuous background daemon (`TrainingWorker`) emitting live heartbeats every 5 seconds.
  - Automated startup audit checking health of 25 core model families across 5 equities.

### 2.2 Model Registry Governance, Promotion & Rollback (Phase 5)
- **Baseline State:** Models were unversioned pickled files overwritten on each training run.
- **Advanced State:**
  - Implemented versioned file-system model registry (`data/model_registry/{family}/{uuid}.json`).
  - Enabled Champion-Challenger validation: candidate models are evaluated out-of-sample before promotion.
  - Built instant administrative rollback endpoint (`POST /api/v1/ml/models/rollback`) allowing immediate restoration of prior model checkpoints.

### 2.3 Quantitative Risk Accounting with Cash Dilution (Phase 12)
- **Baseline State:** Risk metrics computed weights across invested stocks only, while monetary VaR scaled by total portfolio value, distorting cash-holding portfolios.
- **Advanced State:**
  - Diluted equity weights by `total_portfolio_value = total_stocks + cash`.
  - Added cash as a zero-risk asset ($r = 0.0, \sigma = 0.0$).
  - Proved and mathematically verified invariant: adding cash reduces percentage VaR while preserving monetary VaR invariance (verified within 0.06 INR).
  - Enforced overselling protection, rejecting sales exceeding held quantity with HTTP 422.

### 2.4 Financial News & FinBERT NLP Sentiment (Phase 8)
- **Baseline State:** Missing news articles defaulted to neutral scores, masking lack of data.
- **Advanced State:**
  - Updated news router to return honest `verdict: "No Coverage"` when article count is zero.
  - Frontend renders clear amber "NO COVERAGE" warning badges.

### 2.5 TradingView Terminal with Automated Native Fallback (Phase 11)
- **Baseline State:** Technical chart relied solely on basic line charts.
- **Advanced State:**
  - Integrated TradingView Advanced Chart widget for professional multi-indicator technical analysis.
  - Implemented automated error detection and fallback button switching to native high-precision Lightweight Charts if external CDN is blocked or offline.

### 2.6 Full Automated Test Suite Scaling (Phase 21)
- **Test Coverage Expansion:**
  - Core API Gateway: 602 tests passing (100%).
  - AI Machine Learning Microservice: 387 tests passing (100%).
  - Web Frontend: 196 tests passing (100%).
  - Deterministic Invariant Suite: Verified live against running containers.
  - Next.js Production Build: Verified clean compilation with exit code 0.

