# INVEST IQ — AI MODEL ARCHITECTURE REPORT

**Document:** AI & Machine Learning Architecture Specification  
**System:** INVEST IQ Artificial Intelligence Microservice  
**Core Equities:** `RELIANCE.NS`, `TCS.NS`, `INFY.NS`, `HDFCBANK.NS`, `ICICIBANK.NS`  
**Frameworks:** PyTorch, Statsmodels, Scikit-Learn, XGBoost, Transformers (Hugging Face), SHAP  

---

## 1. Architectural Overview

INVEST IQ employs a hybrid ensemble forecasting architecture that combines deep recurrent neural networks, classical statistical econometric models, non-linear machine learning ensembles, and natural language sentiment transformers.

```
                           Market Data Feed (OHLCV)
                                       │
                ┌──────────────────────┼──────────────────────┐
                ▼                      ▼                      ▼
         [PyTorch LSTM]        [Statsmodels ARIMA]   [Random Forest & XGBoost]
      Deep Sequence Model     Statistical Dynamics   Technical Indicators
                │                      │                      │
                └──────────────────────┼──────────────────────┘
                                       ▼
                             [Hybrid Decision Engine]
                         Dynamic Volatility Weighting
                                       │
               ┌───────────────────────┴───────────────────────┐
               ▼                                               ▼
     Directional Forecast                             [SHAP Explainability]
   & Price Target Projections                       Feature Attribution Analysis
               ▲
               │
      [FinBERT Transformer]
     Financial News Sentiment
```

---

## 2. Model Family Specifications

### 2.1 Deep Learning LSTM (`PyTorch`)
- **Objective:** Multi-step forward price prediction capturing long-range temporal dependencies and non-linear market memory.
- **Network Topology:**
  - Input Layer: Normalized sequence tensor `(batch_size, sequence_length, feature_dim)` with features: Close, High, Low, Open, Volume, Returns.
  - Recurrent Layers: 2-layer stacked Long Short-Term Memory (`nn.LSTM`) with hidden dimension of 64 units.
  - Regularization: Dropout rate of 0.20 between recurrent layers to prevent overfitting on market noise.
  - Dense Head: Linear layer `nn.Linear(64, 1)` projecting final hidden state to next-day normalized price.
  - Normalization: Fit-on-train-only MinMaxScaler preventing future data leakage. Inverse scaling applied to reconstruct rupee/dollar price forecasts.

### 2.2 Classical Statistical ARIMA (`Statsmodels`)
- **Objective:** Baseline statistical time-series forecasting capturing autoregressive momentum and moving-average mean reversion.
- **Formulation:** $ARIMA(p, d, q)$:
  - $p$ (Autoregressive order): 1 to 3 lag terms.
  - $d$ (Differencing order): Automatically determined via Augmented Dickey-Fuller (ADF) unit root test for stationarity ($d \in \{0, 1\}$).
  - $q$ (Moving Average order): 1 to 2 error shock lag terms.
- **Optimization:** Maximum Likelihood Estimation (MLE) with Akaike Information Criterion (AIC) minimization for hyperparameter selection.

### 2.3 Non-Linear ML Ensembles: Random Forest & XGBoost
- **Objective:** Robust directional classification and volatility-filtered trend forecasting.
- **Engineered Feature Space:**
  - RSI (Relative Strength Index, 14-day): Momentum oscillator bounded [0, 100].
  - MACD (Moving Average Convergence Divergence): 12-day EMA, 26-day EMA, 9-day signal line.
  - Bollinger Bands: 20-day SMA ± 2 standard deviations measuring bandwidth volatility.
  - ATR (Average True Range, 14-day): Volatility measure based on true range.
  - Moving Average Ratios: SMA 20 / SMA 50, SMA 50 / SMA 200.
  - Volume Momentum: 5-day volume moving average ratio.
- **Random Forest:** 100 estimator trees, max depth 12, min samples split 5, bootstrap sampling.
- **XGBoost:** Gradient boosted tree ensemble, learning rate 0.05, max depth 6, subsample 0.8, colsample_bytree 0.8, L1/L2 regularization (`reg_alpha=0.1`, `reg_lambda=1.0`).

### 2.4 Natural Language Processing: FinBERT Sentiment Transformer
- **Objective:** Contextual financial news sentiment classification.
- **Architecture:** Pre-trained BERT base model fine-tuned on the Financial PhraseBank corpus.
- **Output Classes:** Positive, Negative, Neutral with calibrated softmax confidence probabilities.
- **Aggregated Index:** Volume-weighted rolling average mapping sentiment to $[-1.0, +1.0]$:
  $$\text{Score} = \sum_{i=1}^N w_i \times \text{confidence}_i \times \text{sign}_i$$
  where $\text{sign}_i \in \{+1 \text{ (positive)}, -1 \text{ (negative)}, 0 \text{ (neutral)}\}$.

---

## 3. Decision Engine & Explainability

### 3.1 Hybrid Consensus Weighting
The `DecisionEngine` aggregates individual model signals into a unified investment recommendation (Strong Buy, Buy, Hold, Sell, Strong Sell).
- **Weight Calibration:** Weights are dynamically adjusted based on recent out-of-sample directional accuracy and rolling Sharpe ratio.
- **Volatility Sizing:** In high-volatility regimes (ATR > 90th percentile), model weight shifts toward conservative trend-following (ARIMA and XGBoost) and reduces position conviction.
- **Conservative Fallback:** If directional consensus between models is less than 60%, the decision engine defaults to "Hold" to protect capital.

### 3.2 SHAP (SHapley Additive exPlanations)
To eliminate black-box opacity, TreeSHAP computes exact Shapley values for tree-based models:
- Each technical feature receives a signed attribution score indicating whether it pushed the prediction toward bullish or bearish.
- Top feature attributions are returned alongside predictions and visualized in the frontend UI.

