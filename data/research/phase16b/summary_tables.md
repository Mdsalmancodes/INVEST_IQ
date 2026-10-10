# Phase 16B — Calibration Constraint & Decision-Band Research Summary
**Generated:** 2026-10-04T09:44:17.907587+00:00 | **Status:** STRICTLY NON-PRODUCTION RESEARCH

## 1. Five-Asset Empirical Reference Distributions (Genuine OOF 2024–2026)

| Asset | Uncond Base Rate | RF Raw Mean (Std) | RF Cal Mean (Std) | XGB Raw Mean (Std) | XGB Cal Mean (Std) | Targets (Up / Total) |
|---|---|---|---|---|---|---|
| `RELIANCE.NS` | 0.4823 | 0.5394 (0.1676) | 0.4602 (0.0158) | 0.5571 (0.2804) | 0.4602 (0.0249) | 110 / 239 (0.4603) |
| `TCS.NS` | 0.4289 | 0.5434 (0.1965) | 0.4412 (0.0259) | 0.5468 (0.2765) | 0.4411 (0.0362) | 105 / 238 (0.4412) |
| `INFY.NS` | 0.4582 | 0.5549 (0.1936) | 0.4243 (0.0138) | 0.5931 (0.2534) | 0.4243 (0.0233) | 101 / 238 (0.4244) |
| `HDFCBANK.NS` | 0.4623 | 0.6022 (0.0960) | 0.4076 (0.0173) | 0.6933 (0.2026) | 0.4076 (0.0257) | 97 / 238 (0.4076) |
| `ICICIBANK.NS` | 0.4906 | 0.5511 (0.1020) | 0.4644 (0.0298) | 0.6004 (0.1925) | 0.4644 (0.0272) | 111 / 239 (0.4644) |

> **Correction:** Replaced synthetic normal $N(0.48, 0.015)$ with exact empirical historical OOF observations. Return models (LSTM/ARIMA) documented as `INSUFFICIENT_DATA` for multi-asset OOF walk-forward.

## 2. Negative-Slope & Fold-by-Fold Stability Audit

| Asset | Model | Fold 1 Slope | Fold 2 Slope | Fold 3 Slope | Fold 4 Slope | Folds 1-3 Pooled Slope | Stability Classification |
|---|---|---|---|---|---|---|---|
| `RELIANCE.NS` | RF | +0.2565 | +0.5673 | +0.3178 | +0.2898 | **+0.2731** | **STABLE POSITIVE** |
| `RELIANCE.NS` | XGB | +0.2734 | +1.0814 | +0.7760 | +0.1962 | **+0.3426** | **STABLE POSITIVE** |
| `TCS.NS` | RF | -0.2136 | -0.2699 | +0.1241 | +0.1969 | **-0.7993** | **UNSTABLE** |
| `TCS.NS` | XGB | -0.3970 | -0.2255 | +0.0152 | +0.0705 | **-0.7029** | **UNSTABLE** |
| `INFY.NS` | RF | +0.4606 | +0.5804 | -0.0598 | +0.0450 | **-0.3595** | **UNSTABLE** |
| `INFY.NS` | XGB | +0.3823 | +0.5336 | +0.1029 | -0.2239 | **-0.3373** | **UNSTABLE** |
| `HDFCBANK.NS` | RF | +0.5936 | +0.1549 | +0.0576 | +0.1259 | **+0.7709** | **STABLE POSITIVE** |
| `HDFCBANK.NS` | XGB | +0.6971 | +0.3667 | +0.1008 | -0.0225 | **+0.6569** | **UNSTABLE** |
| `ICICIBANK.NS` | RF | +0.1781 | +0.7315 | +0.2828 | +0.4685 | **+0.8985** | **STABLE POSITIVE** |
| `ICICIBANK.NS` | XGB | +0.0992 | +0.3486 | +0.2429 | +0.5066 | **+0.3492** | **STABLE POSITIVE** |

> **Mechanism Finding:** Negative slopes on TCS and INFY are NOT stable inverse signals; they are regime-unstable fluctuations where the slope sign flips across folds. Non-negative constraint ($w \ge 0$) clamps uninformative slopes safely to $0.0000$.

## 3. Calibration Model Comparison (Holdout Fold 4)

| Asset | Model | Unconstrained Slope w | Unconstrained Brier | Non-Negative Slope w | Non-Negative Brier | Base-Rate Brier | Unconstrained AUC | Non-Negative AUC |
|---|---|---|---|---|---|---|---|---|
| `RELIANCE.NS` | RF | +0.2731 | 0.2475 | +0.2721 | **0.2475** | 0.2482 | 0.5683 | **0.5683** |
| `RELIANCE.NS` | XGB | +0.3426 | 0.2476 | +0.3425 | **0.2476** | 0.2482 | 0.5475 | **0.5475** |
| `TCS.NS` | RF | -0.7993 | 0.2489 | +0.0000 | **0.2428** | 0.2428 | 0.4447 | **0.5** |
| `TCS.NS` | XGB | -0.7029 | 0.2485 | +0.0000 | **0.2428** | 0.2428 | 0.4919 | **0.5** |
| `INFY.NS` | RF | -0.3595 | 0.2397 | +0.0000 | **0.2390** | 0.2390 | 0.5114 | **0.5** |
| `INFY.NS` | XGB | -0.3373 | 0.2381 | +0.0000 | **0.2390** | 0.2390 | 0.5391 | **0.5** |
| `HDFCBANK.NS` | RF | +0.7709 | 0.2396 | +0.7687 | **0.2396** | 0.2395 | 0.554 | **0.554** |
| `HDFCBANK.NS` | XGB | +0.6569 | 0.2414 | +0.6567 | **0.2414** | 0.2395 | 0.5031 | **0.5031** |
| `ICICIBANK.NS` | RF | +0.8985 | 0.2432 | +0.8980 | **0.2432** | 0.2475 | 0.6131 | **0.6131** |
| `ICICIBANK.NS` | XGB | +0.3492 | 0.2449 | +0.3488 | **0.2449** | 0.2475 | 0.5769 | **0.5769** |


## 4. Candidate Architecture Decision Evaluation (Holdout Fold 4)

| Asset | Candidate A (Unc +/-0.10) Coverage | Candidate B (Non-Neg +/-0.10) Coverage | Candidate C (Non-Neg +/-0.02) Coverage | Candidate C Active Acc | Candidate D (Base-Centered +/-0.02) Coverage | Candidate D Active Acc |
|---|---|---|---|---|---|---|
| `RELIANCE.NS` | 0.00% | 0.00% | 84.75% | 56.00% | 18.64% | 45.45% |
| `TCS.NS` | 0.00% | 0.00% | 100.00% | 60.34% | 0.00% | N/A |
| `INFY.NS` | 0.00% | 0.00% | 100.00% | 62.07% | 0.00% | N/A |
| `HDFCBANK.NS` | 3.45% | 3.45% | 100.00% | 60.34% | 81.03% | 38.30% |
| `ICICIBANK.NS` | 0.00% | 0.00% | 83.05% | 61.22% | 37.29% | 59.09% |

