# INVEST IQ — Final ML & Scientific Validation Report

**Release:** `INVEST IQ TERMINAL V2.7.0`  
**Governance Status:** `Research / Shadow Mode` (retained)  
**Validation Date:** 2026-11-18 (IST)  
**Submitted Academic Reports:** Preserved untouched.

---

## 1. Authoritative Ensemble Architecture

| Model Family | Architectural Role | Directional Consensus Weight | Notes |
|---|---|---|---|
| **XGBoost** | Gradient-Boosted Classifier | **35%** | Primary TreeSHAP explained model (log-odds margin) |
| **Random Forest** | Bagged Tree Classifier | **30%** | Non-linear indicator ensemble |
| **LSTM** | Deep Recurrent Forecaster | **20%** | Sequential price trajectory forecaster |
| **ARIMA** | Stochastic Time-Series | **15%** | Rolling autoregressive baseline |
| **Prophet** | Additive Decomposition | **0%** (Isolated) | Independent experimental forecast (Phase 7 isolated) |
| **FinBERT** | Pretrained Transformer NLP | **0%** (Auxiliary) | `ProsusAI/finbert-pretrained` financial news sentiment; never trained on OHLCV |

**Recommendation Thresholds (Live Verified):**
- `BUY` if calibrated consensus probability $P_{\text{up}} > 0.60$
- `SELL` if $P_{\text{up}} < 0.40$
- `HOLD` otherwise ($0.40 \le P_{\text{up}} \le 0.60$)

---

## 2. Five-Equity Final Scientific Verification Table

### 2.1 Live Inference, Ensemble Status, Risk, TreeSHAP & OOS Backtest (`2026-11-18`)

| Equity | Ref Close (INR) | Active Price Models | Verdict (`Conf / P_up`) | Unified FinBERT | 252d Realized Risk (`Vol / MaxDD / VaR95P / HistVaR / Disagr / Gate`) | TreeSHAP (`Model / E[f(x)]`) | Strict Zero-Lookahead Walk-Forward OOS Backtest (`2025-09-02..2026-09-30`, 272 bars) |
|---|---|---|---|---|---|---|---|
| **RELIANCE.NS** | `₹1,367.00` | `4/4 Full` | `BUY` (`33.0% / 0.6911`) | `-0.1184` | `24.15% / -27.28% / 2.53% / 2.22% / 0.144 / caution` | `xgboost / -0.1834` | Strat `-4.24%` · B&H `-14.22%` · Sharpe `-0.65` · MaxDD `-9.45%` (B&H `-25.51%`) |
| **TCS.NS** | `₹2,406.60` | `4/4 Full` | `SELL` (`21.3% / 0.3827`) | `+0.3964` | `29.74% / -40.37% / 3.16% / 2.77% / 0.093 / caution` | `xgboost / -0.3958` | Strat `+3.42%` · B&H `-31.80%` · Sharpe `-0.71` · MaxDD `-1.17%` (B&H `-38.47%`) |
| **INFY.NS** | `₹1,130.00` | `4/4 Full` | `HOLD` (`12.2% / 0.4360`) | `+0.0374` | `31.65% / -41.69% / 3.37% / 3.25% / 0.052 / elevated` | `xgboost / -0.1962` | Strat `-6.99%` · B&H `-28.81%` · Sharpe `-0.74` · MaxDD `-15.80%` (B&H `-39.85%`) |
| **HDFCBANK.NS** | `₹814.95` | `4/4 Full` | `BUY` (`28.4% / 0.6566`) | `+0.5353` | `23.28% / -32.62% / 2.48% / 2.26% / 0.098 / caution` | `xgboost / -0.3699` | Strat `-20.02%` · B&H `-23.72%` · Sharpe `-1.81` · MaxDD `-25.26%` (B&H `-30.41%`) |
| **ICICIBANK.NS** | `₹1,598.70` | `4/4 Full` | `HOLD` (`14.0% / 0.5727`) | `-0.0119` | `20.84% / -16.08% / 2.09% / 2.06% / 0.042 / passed` | `xgboost / -0.2077` | Strat `-15.00%` · B&H `-6.78%` · Sharpe `-1.57` · MaxDD `-22.03%` (B&H `-15.29%`) |

### 2.2 Active Classifier & Regressor Validation Metrics (Chronological Splits)

*Note on Scientific Integrity: "Registry True OOS Val" records each active model's strictly chronological validation split at training time (`2026-11-17`). Models with `accuracy < majority_baseline` are explicitly flagged in the UI (`Governance Flag: Below majority baseline`) rather than masked or replaced with unvalidated challengers. Historical 96-bar CSV diagnostics are reported separately for transparency and overlap the `2025-10-13..2026-11-16` training window.*

| Equity | XGBoost (Registry True OOS Acc vs Maj Baseline) | Random Forest (Registry True OOS Acc vs Maj Baseline) | Historical 96-Bar Diagnostic (`XGB: BalAcc / F1 / Brier` · `RF: BalAcc / F1 / Brier`) | LSTM (`MAE / RMSE vs Persistence`) | ARIMA (`MAE / RMSE vs Persistence`) | Prophet (`MAE / RMSE`, Isolated) |
|---|---|---|---|---|---|---|
| **RELIANCE.NS** | `18.75%` vs `52.73%` **[Flagged]** | `80.00%` | `0.6907 / 0.6739 / 0.2114` · `0.5072 / 0.6176 / 0.2721` | `14.55 / 24.10` (`24.12`) | `63.90 / 73.71` (`24.12`) | `51.16 / 57.40` |
| **TCS.NS** | `60.00%` vs `62.96%` **[Flagged]** | `75.00%` | `0.7193 / 0.6667 / 0.2267` · `0.5000 / 0.5778 / 0.2934` | `29.15 / 41.11` (`40.85`) | `151.55 / 169.13` (`40.85`) | `319.72 / 381.25` |
| **INFY.NS** | `53.33%` vs `59.26%` **[Flagged]** | `40.00%` vs `59.26%` **[Flagged]** | `0.7000 / 0.6000 / 0.1759` · `0.6944 / 0.6216 / 0.1731` | `17.64 / 22.61` (`22.37`) | `56.78 / 64.31` (`22.37`) | `80.50 / 100.52` |
| **HDFCBANK.NS** | `66.67%` vs `51.85%` | `26.67%` vs `51.85%` **[Flagged]** | `0.5714 / 0.2500 / 0.2784` · `0.6548 / 0.4727 / 0.1990` | `9.14 / 11.08` (`11.03`) | `23.40 / 37.30` (`11.03`) | `30.27 / 35.64` |
| **ICICIBANK.NS** | `40.00%` vs `51.85%` **[Flagged]** | `40.00%` vs `51.85%` **[Flagged]** | `0.6091 / 0.3810 / 0.2141` · `0.6583 / 0.5143 / 0.2031` | `15.29 / 21.14` (`21.34`) | `80.42 / 90.50` (`21.34`) | `107.74 / 110.02` |

---

## 3. Root-Cause Findings & Governance Controls

1. **RELIANCE.NS XGBoost 18.75% Root Cause:** Verified zero label inversion or feature-ordering defect. Rather, `sma_200` warmup dropped 200 of 283 fetched daily bars leaving 83 rows (`66` downtrend train / `17` November V-rally validation rows with 76.5% UP) while splitting on raw price-level features (`ema_12`, `sma_200`, `bb_upper`).
2. **Governance Safeguards Applied:**
   - Tightened Champion-vs-Challenger gate in `train_model_use_case.py` to reject auto-promotion whenever `accuracy < majority_baseline_accuracy`.
   - Added explicit UI governance banner (`Governance Flag: Below majority baseline (Research / Shadow Mode)`) on `ModelStatus.tsx` for existing sub-baseline models without deleting or fabricating artifacts.
   - Zero-lookahead backtest proof verified by `test_backtest_no_lookahead.py`: perturbing future OHLCV bars (`×4.0`) after any cutoff produces bit-for-bit identical past signals; `t+1` open execution and exact Buy & Hold reconciliation verified 10/10 across all 5 equities.
3. **FinBERT Isolation & Softmax Proof:** Manual inference verified `positive` (`94.87%`), `negative` (`96.64%`), and `neutral` (`81.60%`) with zero contamination of live `RELIANCE.NS` headline sentiment (`-0.1184`).
4. **Automated Lifecycle & Rollback:** Verified ARIMA rollback (`ef2980ba` → `1ba477c6`), restore via promote, Redis job deduplication, and zero retraining on `GET /forecast`.
5. **Scientific Conclusion:** Retain **`Research / Shadow Mode`**. Recommended future research work (out of scope for release freeze): expand training fetch window beyond 500 bars and train classifiers strictly on stationary returns/ratios rather than raw price-level indicators.

