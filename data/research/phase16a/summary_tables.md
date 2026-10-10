# Phase 16A — Calibration Sharpness, Discrimination & Drift Investigation Summary
**Generated:** 2026-10-04T09:32:49.087769+00:00 | **Status:** RESEARCH / AUDIT ONLY

## 1. Theoretical Platt Bounds & Decision Band (0.40–0.60) Reachability

| Asset | Model | w (Slope) | b (Intercept) | Min Poss Cal P | Max Poss Cal P | Theoretical Span | Raw P for 0.60 | Can Reach 0.60? | Raw P for 0.40 | Can Reach 0.40? |
|---|---|---|---|---|---|---|---|---|---|---|
| `RELIANCE.NS` | RF | 0.3807 | -0.3650 | 0.4098 | 0.5039 | 0.0942 | 2.0235 | **IMPOSSIBLE** | -0.1063 | **IMPOSSIBLE** |
| `RELIANCE.NS` | XGB | 0.2550 | -0.3086 | 0.4235 | 0.4866 | 0.0632 | 2.7999 | **IMPOSSIBLE** | -0.3798 | **IMPOSSIBLE** |
| `TCS.NS` | RF | -0.5361 | 0.0543 | 0.3818 | 0.5136 | 0.1317 | -0.6551 | **IMPOSSIBLE** | 0.8575 | **YES** |
| `TCS.NS` | XGB | -0.4614 | 0.0115 | 0.3894 | 0.5029 | 0.1135 | -0.8538 | **IMPOSSIBLE** | 0.9038 | **YES** |
| `INFY.NS` | RF | -0.2908 | -0.1438 | 0.3930 | 0.4641 | 0.0711 | -1.8891 | **IMPOSSIBLE** | 0.8997 | **YES** |
| `INFY.NS` | XGB | -0.3935 | -0.0707 | 0.3860 | 0.4823 | 0.0963 | -1.21 | **IMPOSSIBLE** | 0.8507 | **YES** |
| `HDFCBANK.NS` | RF | 0.7491 | -0.8257 | 0.3046 | 0.4809 | 0.1763 | 1.6435 | **IMPOSSIBLE** | 0.561 | **YES** |
| `HDFCBANK.NS` | XGB | 0.6436 | -0.8054 | 0.3089 | 0.4596 | 0.1508 | 1.8814 | **IMPOSSIBLE** | 0.6214 | **YES** |
| `ICICIBANK.NS` | RF | 1.1789 | -0.7927 | 0.3116 | 0.5954 | 0.2838 | 1.0163 | **IMPOSSIBLE** | 0.3285 | **YES** |
| `ICICIBANK.NS` | XGB | 0.9684 | -0.7438 | 0.3222 | 0.5559 | 0.2338 | 1.1867 | **IMPOSSIBLE** | 0.3494 | **YES** |

> **Critical Invariant:** In all 5 assets, Platt calibrators have slopes $w \ll 1$ (or even negative for TCS/INFY), compressing output probabilities into an interval of width $\Delta p \le 0.28$. For RELIANCE, TCS, and INFY, reaching a calibrated probability $\ge 0.60$ or $\le 0.40$ is mathematically impossible within $p_{raw} \in [0, 1]$.

## 2. Probability Compression Analysis (Holdout Fold 4)

| Asset | Model | Raw Std | Calibrated Std | Compression Ratio (Cal/Raw) | Raw Range | Cal Range | Raw Frac >0.60 | Cal Frac >0.60 | Raw Frac <0.40 | Cal Frac <0.40 | Raw In-Band [0.45,0.55] | Cal In-Band [0.45,0.55] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `RELIANCE.NS` | RF | 0.1279 | 0.0087 | **0.0679** | 0.4484 | 0.0304 | 44.07% | 0.00% | 13.56% | 0.00% | 18.64% | **98.31%** |
| `RELIANCE.NS` | XGB | 0.2162 | 0.0184 | **0.0851** | 0.7282 | 0.0619 | 49.15% | 0.00% | 23.73% | 0.00% | 15.25% | **74.58%** |
| `TCS.NS` | RF | 0.0726 | 0.0145 | **0.1993** | 0.3263 | 0.0650 | 3.45% | 0.00% | 43.10% | 0.00% | 25.86% | **96.55%** |
| `TCS.NS` | XGB | 0.1183 | 0.0207 | **0.1754** | 0.4346 | 0.0762 | 5.17% | 0.00% | 51.72% | 0.00% | 20.69% | **96.55%** |
| `INFY.NS` | RF | 0.0879 | 0.0078 | **0.0887** | 0.3411 | 0.0303 | 18.97% | 0.00% | 12.07% | 0.00% | 36.21% | **17.24%** |
| `INFY.NS` | XGB | 0.2203 | 0.0183 | **0.0830** | 0.7371 | 0.0613 | 43.10% | 0.00% | 22.41% | 0.00% | 18.97% | **31.03%** |
| `HDFCBANK.NS` | RF | 0.0462 | 0.0087 | **0.1880** | 0.2119 | 0.0398 | 91.38% | 0.00% | 0.00% | 0.00% | 3.45% | **0.00%** |
| `HDFCBANK.NS` | XGB | 0.0951 | 0.0152 | **0.1603** | 0.4648 | 0.0743 | 91.38% | 0.00% | 0.00% | 5.17% | 1.72% | **17.24%** |
| `ICICIBANK.NS` | RF | 0.1032 | 0.0230 | **0.2224** | 0.4531 | 0.1009 | 15.25% | 0.00% | 20.34% | 0.00% | 40.68% | **59.32%** |
| `ICICIBANK.NS` | XGB | 0.1895 | 0.0164 | **0.0867** | 0.7061 | 0.0612 | 35.59% | 0.00% | 30.51% | 0.00% | 22.03% | **72.88%** |


## 3. Calibration vs Discrimination Comparison across Probability States (Holdout Fold 4)

| Asset | Model | State | Brier Score | Log Loss | ECE | Directional Acc | ROC-AUC | PR-AUC | Sharpness Std | Binary Entropy (bits) |
|---|---|---|---|---|---|---|---|---|---|---|
| `RELIANCE.NS` | RF | **A: Raw** | 0.2632 | 0.7240 | 0.1713 | 49.15% | 0.5683 | 0.5065 | 0.1279 | 0.9398 |
| `RELIANCE.NS` | RF | **B: Platt** | 0.2475 | 0.6881 | 0.0054 | 54.24% | 0.5683 | 0.5065 | 0.0087 | 0.9958 |
| `RELIANCE.NS` | RF | C: Isotonic | 0.2602 | 0.7396 | 0.0563 | 50.85% | 0.5376 | 0.4849 | 0.1060 | 0.9600 |
| `RELIANCE.NS` | RF | C: TempScaling | 0.2496 | 0.6924 | 0.0474 | 49.15% | 0.5683 | 0.5065 | 0.0103 | 0.9996 |
| `RELIANCE.NS` | XGB | **A: Raw** | 0.2972 | 0.8166 | 0.2553 | 54.24% | 0.5475 | 0.5322 | 0.2162 | 0.8371 |
| `RELIANCE.NS` | XGB | **B: Platt** | 0.2476 | 0.6884 | 0.0053 | 54.24% | 0.5475 | 0.5322 | 0.0184 | 0.9950 |
| `RELIANCE.NS` | XGB | C: Isotonic | 0.2519 | 0.6970 | 0.0720 | 52.54% | 0.548 | 0.5319 | 0.0847 | 0.9720 |
| `RELIANCE.NS` | XGB | C: TempScaling | 0.2500 | 0.6931 | 0.0488 | 54.24% | 0.5475 | 0.5322 | 0.0178 | 0.9990 |
| `TCS.NS` | RF | **A: Raw** | 0.2382 | 0.6692 | 0.0659 | 55.17% | 0.5553 | 0.4794 | 0.0726 | 0.9693 |
| `TCS.NS` | RF | **B: Platt** | 0.2489 | 0.6910 | 0.0892 | 51.72% | 0.4447 | 0.3542 | 0.0145 | 0.9988 |
| `TCS.NS` | RF | C: Isotonic | 0.2428 | 0.6787 | 0.0591 | 60.34% | 0.5 | 0.6983 | 0.0000 | 0.9943 |
| `TCS.NS` | RF | C: TempScaling | 0.2577 | 0.7086 | 0.1252 | 44.83% | 0.4447 | 0.3542 | 0.0220 | 0.9972 |
| `TCS.NS` | XGB | **A: Raw** | 0.2505 | 0.6955 | 0.1042 | 58.62% | 0.5081 | 0.4322 | 0.1183 | 0.9332 |
| `TCS.NS` | XGB | **B: Platt** | 0.2485 | 0.6901 | 0.0907 | 51.72% | 0.4919 | 0.3828 | 0.0207 | 0.9983 |
| `TCS.NS` | XGB | C: Isotonic | 0.2422 | 0.6776 | 0.0543 | 60.34% | 0.5 | 0.6983 | 0.0000 | 0.9930 |
| `TCS.NS` | XGB | C: TempScaling | 0.2555 | 0.7043 | 0.1225 | 41.38% | 0.4919 | 0.3828 | 0.0245 | 0.9972 |
| `INFY.NS` | RF | **A: Raw** | 0.2606 | 0.7148 | 0.1386 | 50.00% | 0.4886 | 0.4171 | 0.0879 | 0.9765 |
| `INFY.NS` | RF | **B: Platt** | 0.2397 | 0.6725 | 0.0638 | 62.07% | 0.5114 | 0.358 | 0.0078 | 0.9905 |
| `INFY.NS` | RF | C: Isotonic | 0.2386 | 0.6702 | 0.0560 | 62.07% | 0.5 | 0.6897 | 0.0000 | 0.9879 |
| `INFY.NS` | RF | C: TempScaling | 0.2498 | 0.6928 | 0.1175 | 50.00% | 0.5114 | 0.358 | 0.0155 | 0.9993 |
| `INFY.NS` | XGB | **A: Raw** | 0.3474 | 0.9572 | 0.2823 | 50.00% | 0.4609 | 0.3355 | 0.2203 | 0.8115 |
| `INFY.NS` | XGB | **B: Platt** | 0.2381 | 0.6692 | 0.0583 | 62.07% | 0.5391 | 0.3777 | 0.0183 | 0.9878 |
| `INFY.NS` | XGB | C: Isotonic | 0.2508 | 0.6953 | 0.0790 | 51.72% | 0.4545 | 0.3486 | 0.0627 | 0.9835 |
| `INFY.NS` | XGB | C: TempScaling | 0.2450 | 0.6830 | 0.1029 | 50.00% | 0.5391 | 0.3777 | 0.0348 | 0.9956 |
| `HDFCBANK.NS` | RF | **A: Raw** | 0.3149 | 0.8317 | 0.2792 | 39.66% | 0.554 | 0.4109 | 0.0462 | 0.9021 |
| `HDFCBANK.NS` | RF | **B: Platt** | 0.2396 | 0.6722 | 0.0327 | 60.34% | 0.554 | 0.4109 | 0.0087 | 0.9853 |
| `HDFCBANK.NS` | RF | C: Isotonic | 0.2476 | 0.6883 | 0.0986 | 51.72% | 0.5323 | 0.5934 | 0.0467 | 0.9936 |
| `HDFCBANK.NS` | RF | C: TempScaling | 0.2486 | 0.6904 | 0.0954 | 60.34% | 0.446 | 0.3448 | 0.0022 | 0.9998 |
| `HDFCBANK.NS` | XGB | **A: Raw** | 0.4323 | 1.2022 | 0.4278 | 41.38% | 0.5031 | 0.3992 | 0.0951 | 0.6308 |
| `HDFCBANK.NS` | XGB | **B: Platt** | 0.2414 | 0.6760 | 0.0420 | 60.34% | 0.5031 | 0.3992 | 0.0152 | 0.9884 |
| `HDFCBANK.NS` | XGB | C: Isotonic | 0.2655 | 0.7695 | 0.1357 | 60.34% | 0.4783 | 0.4145 | 0.0986 | 0.9672 |
| `HDFCBANK.NS` | XGB | C: TempScaling | 0.2468 | 0.6867 | 0.0869 | 58.62% | 0.4969 | 0.3987 | 0.0059 | 0.9991 |
| `ICICIBANK.NS` | RF | **A: Raw** | 0.2420 | 0.6768 | 0.1263 | 57.63% | 0.6131 | 0.5824 | 0.1032 | 0.9686 |
| `ICICIBANK.NS` | RF | **B: Platt** | 0.2432 | 0.6794 | 0.0157 | 55.93% | 0.6131 | 0.5824 | 0.0230 | 0.9930 |
| `ICICIBANK.NS` | RF | C: Isotonic | 0.2663 | 0.8803 | 0.1127 | 62.71% | 0.5862 | 0.6109 | 0.1902 | 0.7950 |
| `ICICIBANK.NS` | RF | C: TempScaling | 0.2449 | 0.6829 | 0.0585 | 57.63% | 0.6131 | 0.5824 | 0.0346 | 0.9965 |
| `ICICIBANK.NS` | XGB | **A: Raw** | 0.2608 | 0.7188 | 0.1762 | 49.15% | 0.5769 | 0.5539 | 0.1895 | 0.8902 |
| `ICICIBANK.NS` | XGB | **B: Platt** | 0.2449 | 0.6829 | 0.0209 | 55.93% | 0.5769 | 0.5539 | 0.0164 | 0.9949 |
| `ICICIBANK.NS` | XGB | C: Isotonic | 0.2485 | 0.7316 | 0.0521 | 57.63% | 0.6166 | 0.5828 | 0.1310 | 0.9024 |
| `ICICIBANK.NS` | XGB | C: TempScaling | 0.2491 | 0.6914 | 0.0595 | 49.15% | 0.5769 | 0.5539 | 0.0065 | 0.9999 |


## 4. Return Forecast (LSTM/ARIMA) vs Classifier (RF/XGB) Live Consistency

| Asset | Sample Count | Mean Return P | Mean Tree P | Correlation | Sign Agreement | Disagreement Freq | Mean Abs Diff |
|---|---|---|---|---|---|---|---|
| `RELIANCE.NS` | 82 | 0.4785 | 0.4660 | -1.0000 | 95.12% | 4.88% | 0.0210 |
| `TCS.NS` | 1 | N/A | N/A | N/A | N/A | N/A | N/A (INSUFFICIENT_DATA) |
| `INFY.NS` | 1 | N/A | N/A | N/A | N/A | N/A | N/A (INSUFFICIENT_DATA) |
| `HDFCBANK.NS` | 1 | N/A | N/A | N/A | N/A | N/A | N/A (INSUFFICIENT_DATA) |
| `ICICIBANK.NS` | 1 | N/A | N/A | N/A | N/A | N/A | N/A (INSUFFICIENT_DATA) |

