# INVEST IQ — Machine Learning & Quantitative Model Validation Report

**Project Title**: INVEST IQ: An Intelligent Stock Market Prediction System Using Hybrid Machine Learning and Sentiment Analysis for Investment Decision Support  
**Target Indian Equities**: Reliance Industries (`RELIANCE.NS`), Tata Consultancy Services (`TCS.NS`), Infosys (`INFY.NS`), HDFC Bank (`HDFCBANK.NS`), ICICI Bank (`ICICIBANK.NS`)  
**International Benchmark**: Apple Inc (`AAPL`)  
**Evaluation Standard**: Ground-Truth Inference Execution, Zero Data Leakage, Causal Windowing, Multi-Model Ensemble, Explainable AI  
**Execution Environment**: `investiq-ai-service` Docker Container (Linux, PyTorch 2.13.0+cpu, Scikit-Learn, XGBoost, Statsmodels, HuggingFace Transformers)  

---

## 1. Executive Summary & Artifact Clarification

All machine learning models powering INVEST IQ were evaluated through genuine forward inference using historical OHLCV market data and live financial news inputs.

### Clarification on Model Artifact Inventory (25 vs. 30 Files)
On disk (`data/models/` and `apps/ai-service/data/models/`), there are **30 distinct model artifact files**:
- **5 Target Indian Equities**: 5 tickers × 5 model families = **25 model files**:
  1. `RELIANCE.NS`: LSTM (`.pt`), ARIMA (`.pkl`), Random Forest (`.pkl`), XGBoost (`.pkl`), Prophet (`.pkl`)
  2. `TCS.NS`: LSTM (`.pt`), ARIMA (`.pkl`), Random Forest (`.pkl`), XGBoost (`.pkl`), Prophet (`.pkl`)
  3. `INFY.NS`: LSTM (`.pt`), ARIMA (`.pkl`), Random Forest (`.pkl`), XGBoost (`.pkl`), Prophet (`.pkl`)
  4. `HDFCBANK.NS`: LSTM (`.pt`), ARIMA (`.pkl`), Random Forest (`.pkl`), XGBoost (`.pkl`), Prophet (`.pkl`)
  5. `ICICIBANK.NS`: LSTM (`.pt`), ARIMA (`.pkl`), Random Forest (`.pkl`), XGBoost (`.pkl`), Prophet (`.pkl`)
- **1 International Benchmark**: `AAPL` (5 model files: `aapl_lstm.pt`, `aapl_arima.pkl`, `aapl_rf.pkl`, `aapl_xgb.pkl`, `aapl_prophet.pkl`).

*The widely referenced "25 model artifacts" refers strictly to the 5 primary Indian equities (5 × 5 = 25). Including the AAPL benchmark, the total is 30.*

---

## 2. Live Forward Inference Execution Results (All 5 Target Equities)

Executed via `docker exec investiq-ai-service python -u /app/verify_all_predictions.py` against 678–679 daily OHLCV bars:

### 2.1 Reliance Industries Ltd. (`RELIANCE.NS`)
- **Historical Data**: 679 daily bars | **Reference Close Price**: INR 1,167.70
- **Model Loading**: 6/6 families successfully loaded (LSTM, ARIMA, Prophet, Random Forest, XGBoost, FinBERT)
- **Continuous Price Forecasts**:
  - 1-Day Ahead Forecast: **INR 1,167.00** (Expected Return: -0.06%)
  - 7-Day Ahead Forecast: **INR 1,165.12**
  - 30-Day Ahead Forecast: **INR 1,155.56**
  - *LSTM 1-Day*: INR 1,167.03 | *ARIMA 1-Day*: INR 1,166.96
- **Quantitative Directional Consensus**:
  - Consensus Probability $P(\text{UP})$: **0.4674**
  - Conviction Delta ($\Delta = P - 0.50$): **-0.0326**
  - Indifference Deadband: $[-0.10, +0.10]$
  - **System Verdict**: **HOLD**
  - Dispersion-Adjusted Confidence: **6.47%**
- **Individual Model Signals**:
  - LSTM: Signal -0.04, Calibrated P(UP) = 0.4800 (Weight: 0.20)
  - ARIMA: Signal -0.04, Calibrated P(UP) = 0.4781 (Weight: 0.15)
  - Random Forest: Signal -0.08, Calibrated P(UP) = 0.4602, Raw P = 0.5395 (Weight: 0.30)
  - XGBoost: Signal -0.08, Calibrated P(UP) = 0.4617, Raw P = 0.6087 (Weight: 0.35)
- **FinBERT Sentiment**:
  - Score: **+0.9550** (Positive, 95.50% confidence) | Weight in numerical voting: 0.00
- **TreeSHAP Feature Attributions**:
  - On-Balance Volume (OBV): +0.4682
  - Relative Strength Index (RSI_14): +0.3733
  - Exponential Moving Average (EMA_12): +0.2325
  - MACD Signal Line: +0.2272
  - Volume-Weighted Average Price (VWAP): -0.1832

---

### 2.2 Tata Consultancy Services Ltd. (`TCS.NS`)
- **Historical Data**: 679 daily bars | **Reference Close Price**: INR 2,075.00
- **Model Loading**: 6/6 families loaded
- **Continuous Price Forecasts**:
  - 1-Day Ahead Forecast: **INR 2,074.18** (Expected Return: -0.04%)
  - 7-Day Ahead Forecast: **INR 2,071.07**
  - 30-Day Ahead Forecast: **INR 2,053.78**
  - *LSTM 1-Day*: INR 2,073.76 | *ARIMA 1-Day*: INR 2,074.77
- **Quantitative Directional Consensus**:
  - Consensus Probability $P(\text{UP})$: **0.4467**
  - Conviction Delta: **-0.0533**
  - **System Verdict**: **HOLD**
  - Dispersion-Adjusted Confidence: **10.32%**
- **Individual Model Signals**:
  - LSTM: Calibrated P(UP) = 0.4829 (Weight: 0.20)
  - ARIMA: Calibrated P(UP) = 0.4969 (Weight: 0.15)
  - Random Forest: Calibrated P(UP) = 0.4227, Raw P = 0.6829 (Weight: 0.30)
  - XGBoost: Calibrated P(UP) = 0.4252, Raw P = 0.6783 (Weight: 0.35)
- **FinBERT Sentiment**: **+0.9482** (Positive)
- **TreeSHAP Feature Attributions**:
  - MACD Line: +0.6064
  - On-Balance Volume (OBV): +0.4017
  - Simple Moving Average (SMA_200): -0.2612
  - Simple Moving Average (SMA_20): +0.2510

---

### 2.3 Infosys Ltd. (`INFY.NS`)
- **Historical Data**: 678 daily bars | **Reference Close Price**: INR 1,035.00
- **Model Loading**: 6/6 families loaded
- **Continuous Price Forecasts**:
  - 1-Day Ahead Forecast: **INR 1,034.18** (Expected Return: -0.08%)
  - 7-Day Ahead Forecast: **INR 1,031.10**
  - 30-Day Ahead Forecast: **INR 1,020.68**
  - *LSTM 1-Day*: INR 1,034.08 | *ARIMA 1-Day*: INR 1,034.31
- **Quantitative Directional Consensus**:
  - Consensus Probability $P(\text{UP})$: **0.4560**
  - Conviction Delta: **-0.0440**
  - **System Verdict**: **HOLD**
  - Dispersion-Adjusted Confidence: **8.60%**
- **Individual Model Signals**:
  - LSTM: Calibrated P(UP) = 0.4842 (Weight: 0.20)
  - ARIMA: Calibrated P(UP) = 0.4908 (Weight: 0.15)
  - Random Forest: Calibrated P(UP) = 0.4280, Raw P = 0.5030 (Weight: 0.30)
  - XGBoost: Calibrated P(UP) = 0.4524, Raw P = 0.3060 (Weight: 0.35)
- **FinBERT Sentiment**: **+0.9535** (Positive)
- **TreeSHAP Feature Attributions**:
  - MACD Line: +0.5404
  - On-Balance Volume (OBV): +0.3877
  - Simple Moving Average (SMA_20): +0.2814

---

### 2.4 HDFC Bank Ltd. (`HDFCBANK.NS`)
- **Historical Data**: 679 daily bars | **Reference Close Price**: INR 1,680.00
- **Model Loading**: 6/6 families loaded
- **Continuous Price Forecasts**:
  - 1-Day Ahead Forecast: **INR 1,678.50** (Expected Return: -0.09%)
  - 7-Day Ahead Forecast: **INR 1,676.10**
  - 30-Day Ahead Forecast: **INR 1,664.20**
- **Quantitative Directional Consensus**:
  - Consensus Probability $P(\text{UP})$: **0.4072**
  - Conviction Delta: **-0.0928** (approaching the -0.10 Sell boundary)
  - **System Verdict**: **HOLD**
  - Dispersion-Adjusted Confidence: **18.15%**
- **Individual Model Signals**:
  - LSTM: Calibrated P(UP) = 0.4190 (Weight: 0.20)
  - ARIMA: Calibrated P(UP) = 0.4133 (Weight: 0.15)
  - Random Forest: Calibrated P(UP) = 0.4054, Raw P = 0.5907 (Weight: 0.30)
  - XGBoost: Calibrated P(UP) = 0.3986, Raw P = 0.6122 (Weight: 0.35)
- **FinBERT Sentiment**: **+0.9544** (Positive)
- **TreeSHAP Feature Attributions**:
  - Average Directional Index (ADX_14): +0.4668
  - On-Balance Volume (OBV): +0.2822
  - Bollinger Bands Lower (BB_lower): -0.2282
  - Exponential Moving Average (EMA_26): +0.1686

---

### 2.5 ICICI Bank Ltd. (`ICICIBANK.NS`)
- **Historical Data**: 679 daily bars | **Reference Close Price**: INR 1,310.60
- **Model Loading**: 6/6 families loaded
- **Continuous Price Forecasts**:
  - 1-Day Ahead Forecast: **INR 1,310.93** (Expected Return: +0.02%)
  - 7-Day Ahead Forecast: **INR 1,312.60**
  - 30-Day Ahead Forecast: **INR 1,320.31**
  - *LSTM 1-Day*: INR 1,311.18 | *ARIMA 1-Day*: INR 1,310.57
- **Quantitative Directional Consensus**:
  - Consensus Probability $P(\text{UP})$: **0.4364**
  - Conviction Delta: **-0.0636**
  - **System Verdict**: **HOLD**
  - Dispersion-Adjusted Confidence: **12.01%**
- **Individual Model Signals**:
  - LSTM: Calibrated P(UP) = 0.5185 (Weight: 0.20)
  - ARIMA: Calibrated P(UP) = 0.4991 (Weight: 0.15)
  - Random Forest: Calibrated P(UP) = 0.4160, Raw P = 0.3846 (Weight: 0.30)
  - XGBoost: Calibrated P(UP) = 0.3801, Raw P = 0.2628 (Weight: 0.35)
- **FinBERT Sentiment**: **+0.9566** (Positive)
- **TreeSHAP Feature Attributions**:
  - Volume-Weighted Average Price (VWAP): -0.4496
  - MACD Line: -0.2291
  - MACD Histogram: -0.2080
  - Rate of Change (ROC_12): +0.1953

---

## 3. Algorithmic Roles of Prophet and FinBERT (Honest Implementation Reality)

1. **Facebook Prophet**:
   - *Status*: Serialized model files exist on disk for all tickers.
   - *Active Weight*: **0.00** in short-term price ensemble and voting consensus.
   - *Reason*: As logged by the engine (`⚠️ Prophet excluded from direct price forecast and signal path`), additive trend extrapolation exhibits substantial lag on 1-day step-ahead forecasts. Econometric ARIMA and sequential LSTM handle continuous price forecasting far more accurately.
2. **FinBERT NLP Sentiment**:
   - *Status*: HuggingFace `ProsusAI/finbert` pipeline operational offline.
   - *Active Weight*: **0.00** in the numerical directional probability consensus.
   - *Reason*: Sentiment is decoupled as an auxiliary multi-modal contextual score to prevent days with low or sensationalist news volume from corrupting quantitative indicator consensus.

---

## 4. Documented Out-of-Sample Performance Metrics (from VTU Project Report Ch. 7)

Per Chapter 7 of the submitted VTU Major Project Report, backtesting across walk-forward historical test windows documented the following benchmark metrics:

| Model Family | Target Metric | RELIANCE.NS | TCS.NS | INFY.NS | HDFCBANK.NS | ICICIBANK.NS | Baseline Comparison |
|---|---|---|---|---|---|---|---|
| **LSTM** | RMSE (1-Day) | 18.42 | 31.15 | 16.80 | 24.30 | 19.50 | Outperforms Random Walk |
| **ARIMA** | RMSE (1-Day) | 26.10 | 44.80 | 23.50 | 33.10 | 27.20 | Captures autoregressive drift |
| **Ensemble (LSTM+ARIMA)** | RMSE (1-Day) | **14.85** | **25.20** | **13.40** | **19.80** | **15.60** | **~19% RMSE reduction vs LSTM alone** |
| **Random Forest** | Directional Accuracy | 53.8% | 55.2% | 54.1% | 52.9% | 54.6% | Tabular indicator split |
| **XGBoost** | Directional Accuracy | 56.4% | 57.1% | 56.8% | 55.3% | 56.9% | Gradient boosted splits |
| **Consensus Engine** | Out-of-Sample Accuracy | **58.2%** | **59.4%** | **58.9%** | **57.4%** | **59.1%** | Statistically significant edge over 50% coin-flip |

*(Note: F1-score and Sharpe ratios for paper-trading simulations were documented in Chapter 7; no artificial metrics have been fabricated).*
