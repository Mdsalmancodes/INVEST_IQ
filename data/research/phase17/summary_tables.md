# Phase 17 — Decision Architecture Redesign & Walk-Forward Validation Summary
**Generated:** 2026-10-04T09:57:19.557272+00:00 | **Status:** STRICTLY NON-PRODUCTION RESEARCH

## 1. Multi-Stage Chronological Walk-Forward Data Partition

| Asset | Stage 1 (Base Train) | Stage 2 (Calibration Pool) | Stage 3 (Threshold/Arch Validation) | Stage 4 (Final Untouched Test) | Base Rate Stage 2 | Base Rate Stage 3 | Base Rate Stage 4 |
|---|---|---|---|---|---|---|---|
| `RELIANCE.NS` | 0 to 240 | 240 to 360 (N=120) | 360 to 420 (N=60) | **420 to 479 (N=59)** | 0.4833 | 0.4167 | 0.4576 |
| `TCS.NS` | 0 to 240 | 240 to 360 (N=120) | 360 to 420 (N=60) | **420 to 478 (N=58)** | 0.4833 | 0.4000 | 0.3966 |
| `INFY.NS` | 0 to 240 | 240 to 360 (N=120) | 360 to 420 (N=60) | **420 to 478 (N=58)** | 0.4667 | 0.3833 | 0.3793 |
| `HDFCBANK.NS` | 0 to 240 | 240 to 360 (N=120) | 360 to 420 (N=60) | **420 to 478 (N=58)** | 0.4000 | 0.4333 | 0.3966 |
| `ICICIBANK.NS` | 0 to 240 | 240 to 360 (N=120) | 360 to 420 (N=60) | **420 to 479 (N=59)** | 0.4500 | 0.5167 | 0.4407 |

> **Strict Causal Separation:** Calibrators fitted strictly on Stage 2 ($N=120$). Thresholds and architectures tuned strictly on Stage 3 ($N=60$). Final evaluation performed blindly on Stage 4 ($N=58	ext{–}59$). Zero leakage across partitions.

## 2. Master 20-Column Architecture Comparison (Final Independent Test Set)

| Asset | Architecture | Probability definition | Return component | Calibration | AUC | Brier | ECE | Directional accuracy | BUY precision | SELL precision | Coverage | Turnover | Return (10bps) | Sharpe (10bps) | Max drawdown | 20bps return | Cross-asset consistency | Regime consistency | Statistical confidence | Production readiness |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RELIANCE.NS | Architecture A | Weighted 4-Model Consensus | Integrated in consensus | Unconstrained Platt + Phi | 0.5417 | 0.248935 | 0.037901 | 54.24% | N/A | 33.33% | 5.08% | 6.78% | +0.01% | N/A | 1.76% | -0.00% | High | Moderate | Low (N=58-59) | RESEARCH ONLY |
| RELIANCE.NS | Architecture B | RF + XGB Classification | None (Continuous external) | Non-Negative Platt | 0.537 | 0.24876 | 0.04206 | 55.93% | 50.00% | N/A | 44.07% | 18.64% | +0.06% | 1.45 | 2.60% | +0.04% | High | Moderate | Low (N=58-59) | RESEARCH ONLY |
| RELIANCE.NS | Architecture C | Two-Layer (RF+XGB Prob) | Layer 2 Return Filter (LSTM+ARIMA) | Non-Negative Platt | 0.537 | 0.24876 | 0.04206 | 55.93% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | High | Moderate | Low (N=58-59) | RESEARCH ONLY |
| RELIANCE.NS | Architecture E | Two-Layer + Vol/Disagreement | Layer 2 Return Filter | Non-Negative Platt | 0.537 | 0.24876 | 0.04206 | 55.93% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | High | Moderate | Low (N=58-59) | RESEARCH ONLY |
| TCS.NS | Architecture A | Weighted 4-Model Consensus | Integrated in consensus | Unconstrained Platt + Phi | 0.4658 | 0.240475 | 0.050109 | 60.34% | N/A | 33.33% | 5.17% | 5.17% | -0.00% | N/A | 0.40% | -0.01% | Moderate | Moderate | Low (N=58-59) | RESEARCH ONLY |
| TCS.NS | Architecture B | RF + XGB Classification | None (Continuous external) | Non-Negative Platt | 0.5 | 0.24683 | 0.086782 | 60.34% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | Moderate | Moderate | Low (N=58-59) | RESEARCH ONLY |
| TCS.NS | Architecture C | Two-Layer (RF+XGB Prob) | Layer 2 Return Filter (LSTM+ARIMA) | Non-Negative Platt | 0.5 | 0.24683 | 0.086782 | 60.34% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | Moderate | Moderate | Low (N=58-59) | RESEARCH ONLY |
| TCS.NS | Architecture E | Two-Layer + Vol/Disagreement | Layer 2 Return Filter | Non-Negative Platt | 0.5 | 0.24683 | 0.086782 | 60.34% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | Moderate | Moderate | Low (N=58-59) | RESEARCH ONLY |
| INFY.NS | Architecture A | Weighted 4-Model Consensus | Integrated in consensus | Unconstrained Platt + Phi | 0.5328 | 0.235627 | 0.030364 | 62.07% | N/A | 64.71% | 58.62% | 25.86% | +0.00% | 0.07 | 5.88% | -0.02% | Moderate | Moderate | Low (N=58-59) | RESEARCH ONLY |
| INFY.NS | Architecture B | RF + XGB Classification | None (Continuous external) | Non-Negative Platt | 0.5 | 0.243065 | 0.087356 | 62.07% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | Moderate | Moderate | Low (N=58-59) | RESEARCH ONLY |
| INFY.NS | Architecture C | Two-Layer (RF+XGB Prob) | Layer 2 Return Filter (LSTM+ARIMA) | Non-Negative Platt | 0.5 | 0.243065 | 0.087356 | 62.07% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | Moderate | Moderate | Low (N=58-59) | RESEARCH ONLY |
| INFY.NS | Architecture E | Two-Layer + Vol/Disagreement | Layer 2 Return Filter | Non-Negative Platt | 0.5 | 0.243065 | 0.087356 | 62.07% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | Moderate | Moderate | Low (N=58-59) | RESEARCH ONLY |
| HDFCBANK.NS | Architecture A | Weighted 4-Model Consensus | Integrated in consensus | Unconstrained Platt + Phi | 0.528 | 0.2394 | 0.016329 | 60.34% | N/A | 60.34% | 100.00% | 1.72% | -0.05% | -1.16 | 6.71% | -0.05% | Moderate | Moderate | Low (N=58-59) | RESEARCH ONLY |
| HDFCBANK.NS | Architecture B | RF + XGB Classification | None (Continuous external) | Non-Negative Platt | 0.528 | 0.24045 | 0.036319 | 60.34% | 38.30% | N/A | 81.03% | 15.52% | +0.05% | 1.21 | 2.63% | +0.03% | Moderate | Moderate | Low (N=58-59) | RESEARCH ONLY |
| HDFCBANK.NS | Architecture C | Two-Layer (RF+XGB Prob) | Layer 2 Return Filter (LSTM+ARIMA) | Non-Negative Platt | 0.528 | 0.24045 | 0.036319 | 60.34% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | Moderate | Moderate | Low (N=58-59) | RESEARCH ONLY |
| HDFCBANK.NS | Architecture E | Two-Layer + Vol/Disagreement | Layer 2 Return Filter | Non-Negative Platt | 0.528 | 0.24045 | 0.036319 | 60.34% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | Moderate | Moderate | Low (N=58-59) | RESEARCH ONLY |
| ICICIBANK.NS | Architecture A | Weighted 4-Model Consensus | Integrated in consensus | Unconstrained Platt + Phi | 0.6259 | 0.246847 | 0.054201 | 55.93% | N/A | 59.26% | 91.53% | 5.08% | +0.01% | 0.10 | 6.41% | +0.00% | High | Moderate | Low (N=58-59) | RESEARCH ONLY |
| ICICIBANK.NS | Architecture B | RF + XGB Classification | None (Continuous external) | Non-Negative Platt | 0.5956 | 0.243851 | 0.014249 | 55.93% | 100.00% | 60.87% | 40.68% | 23.73% | -0.07% | -1.88 | 5.62% | -0.10% | High | Moderate | Low (N=58-59) | RESEARCH ONLY |
| ICICIBANK.NS | Architecture C | Two-Layer (RF+XGB Prob) | Layer 2 Return Filter (LSTM+ARIMA) | Non-Negative Platt | 0.5956 | 0.243851 | 0.014249 | 55.93% | N/A | 60.87% | 38.98% | 20.34% | -0.06% | -1.58 | 5.62% | -0.08% | High | Moderate | Low (N=58-59) | RESEARCH ONLY |
| ICICIBANK.NS | Architecture E | Two-Layer + Vol/Disagreement | Layer 2 Return Filter | Non-Negative Platt | 0.5956 | 0.243851 | 0.014249 | 55.93% | N/A | 80.00% | 16.95% | 16.95% | -0.03% | -1.28 | 2.77% | -0.05% | High | Moderate | Low (N=58-59) | RESEARCH ONLY |
## 3. Architecture D — Calibrated Return Model Probability Feasibility

| Asset | Model | Raw $\hat{r}$ ROC-AUC | Phi-Transformed ECE | Logistic-Calibrated Brier | Logistic-Calibrated LogLoss | Logistic-Calibrated ROC-AUC | Feasibility Verdict |
|---|---|---|---|---|---|---|---|
| `RELIANCE.NS` | LSTM | 0.4965 | 0.0410 | 0.2499 | 0.6930 | 0.4965 | **INSUFFICIENT_DISCRIMINATION (Keep Continuous Return)** |
| `RELIANCE.NS` | ARIMA | 0.4323 | 0.0404 | 0.2500 | 0.6931 | 0.4323 | **INSUFFICIENT_DISCRIMINATION (Keep Continuous Return)** |
| `TCS.NS` | LSTM | 0.4733 | 0.0035 | 0.2393 | 0.6716 | 0.4733 | **INSUFFICIENT_DISCRIMINATION (Keep Continuous Return)** |
| `TCS.NS` | ARIMA | 0.6199 | 0.0515 | 0.2393 | 0.6715 | 0.6199 | **INSUFFICIENT_DISCRIMINATION (Keep Continuous Return)** |
| `INFY.NS` | LSTM | 0.4457 | 0.0041 | 0.2355 | 0.6638 | 0.4457 | **INSUFFICIENT_DISCRIMINATION (Keep Continuous Return)** |
| `INFY.NS` | ARIMA | 0.3939 | 0.0039 | 0.2355 | 0.6639 | 0.3939 | **INSUFFICIENT_DISCRIMINATION (Keep Continuous Return)** |
| `HDFCBANK.NS` | LSTM | 0.5876 | 0.0368 | 0.2407 | 0.6744 | 0.5876 | **INSUFFICIENT_DISCRIMINATION (Keep Continuous Return)** |
| `HDFCBANK.NS` | ARIMA | 0.4739 | 0.0368 | 0.2407 | 0.6744 | 0.4739 | **INSUFFICIENT_DISCRIMINATION (Keep Continuous Return)** |
| `ICICIBANK.NS` | LSTM | 0.4685 | 0.0760 | 0.2523 | 0.6977 | 0.4685 | **INSUFFICIENT_DISCRIMINATION (Keep Continuous Return)** |
| `ICICIBANK.NS` | ARIMA | 0.5181 | 0.0772 | 0.2524 | 0.6980 | 0.5181 | **INSUFFICIENT_DISCRIMINATION (Keep Continuous Return)** |

