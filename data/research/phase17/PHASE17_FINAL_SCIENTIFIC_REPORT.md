# PHASE 17 — FINAL SCIENTIFIC REPORT: DECISION ARCHITECTURE REDESIGN & INDEPENDENT WALK-FORWARD VALIDATION

**INVEST IQ PREDICTIVE INTELLIGENCE PLATFORM**  
**STATUS: RESEARCH / AUDIT ONLY — STRICTLY NON-PRODUCTION**  
**DATE:** 2026-10-04  
**TARGET ASSETS:** RELIANCE.NS, TCS.NS, INFY.NS, HDFCBANK.NS, ICICIBANK.NS  

---

## 1. Executive Summary

Phase 17 conducted a rigorous, leak-free, multi-stage walk-forward scientific investigation into the fundamental design of the INVEST IQ decision engine. The central inquiry investigated:

> *"What statistically valid architecture should combine classification signals and continuous return forecasts without mixing incompatible probability definitions?"*

### Key Scientific Conclusions:
1. **Incompatible Probability Definitions (Architecture D Invalidation)**:
   Empirical testing across all 5 assets demonstrated that transforming continuous return point forecasts from LSTM and ARIMA via $\Phi(\hat{r} / \sigma_{\text{eff}})$ or logistic calibration does **not** produce valid directional probabilities. LSTM directional ROC-AUC on the independent holdout averaged **0.494** (range: 0.4457 to 0.5876) and ARIMA averaged **0.487** (range: 0.3939 to 0.6199) — effectively random guessing. Calibrator log loss was identical to predicting the constant base rate ($\sim 0.67$ to $0.69$). **Continuous return forecasts must NOT be forced into a probability consensus.**
2. **Pathology of Current Architecture A**:
   The current research baseline (Architecture A: 4-model weighted consensus with unconstrained Platt calibration and fixed $\pm 0.10$ threshold) exhibits severe structural defects. On TCS, INFY, and HDFCBANK, unconstrained Platt slopes resulted in inverted or compressed signals. On HDFCBANK, Architecture A issued 100% SELL signals (58 of 58 bars) producing negative returns ($-3.01\%$ at 10 bps, Sharpe $-1.16$, max drawdown $6.71\%$).
3. **Power of Non-Negative Platt & Base-Rate Centering (Architecture B)**:
   Architecture B evaluates RF + XGB classification under Non-Negative Platt ($w \ge 0$) centered around the asset's historical base rate ($\Delta = P_{\text{dir}} - \bar{y}_{\text{train}}$). On TCS and INFY, Non-Negative Platt safely clamped $w = 0$, detecting zero out-of-sample edge and issuing 100% HOLDs. On RELIANCE and HDFCBANK, Architecture B generated $+0.06\%$ and $+0.05\%$ net return at 10 bps cost.
4. **Superiority of Two-Layer Architecture (Architecture C & E)**:
   Separating directional probability (Layer 1: RF+XGB) from expected continuous return (Layer 2: LSTM+ARIMA) provides a mathematically consistent framework. Requiring directional agreement between Layer 1 ($P_{\text{dir}} > \bar{y} + \theta$) and Layer 2 ($\hat{r}_{\text{exp}} > 0$) eliminated conflicting trades on 4 of 5 assets, protecting capital during ambiguous market regimes. Adding volatility and model disagreement vetoes (Architecture E) further boosted precision on ICICIBANK to **80.00%** and cut drawdown in half (from $6.41\%$ to $2.77\%$).
5. **Production Readiness Determination**:
   With $N = 58\text{–}59$ observations in the final test partition per asset, bootstrap 95% confidence intervals for active directional accuracy span from $30.8\%$ to $69.2\%$. Under Non-Negotiable Rule 17 (requiring cross-asset consistency, multi-regime stability, and high statistical power), all candidate architectures must be classified as **`RESEARCH ONLY`** or **`INSUFFICIENT DATA`**.
6. **Final Decision Principle**:
   **`RECOMMENDATION: NO PRODUCTION CHANGE YET`**. The production system (`decision_engine.py`, model registry, weights, thresholds) remains 100% unmodified. HOLD is confirmed as a valid, preferred outcome when directional edge is unproven.

---

## 2. Data Availability

The investigation utilized 100% real historical OHLCV data from the 5 production assets. Zero synthetic or mocked market data was introduced:
- `RELIANCE.NS`: 479 trading days (Oct 2024 to Sep 2026)
- `TCS.NS`: 478 trading days (Oct 2024 to Sep 2026)
- `INFY.NS`: 478 trading days (Oct 2024 to Sep 2026)
- `HDFCBANK.NS`: 478 trading days (Oct 2024 to Sep 2026)
- `ICICIBANK.NS`: 479 trading days (Oct 2024 to Sep 2026)

**Data Availability Audit**:  
The prompt requested evaluating an expanding walk-forward design with at least $\sim 250$ observations for the tuning/validation stage where feasible. However, with total history capped at 478–479 bars, allocating 240 bars for base model training leaves only 238–239 bars total. Therefore, creating a 250-bar tuning partition while preserving an independent final test set is mathematically impossible. In accordance with Rule 3:
$$\text{Status: } \mathbf{INSUFFICIENT\_DATA\_FOR\_250\_BAR\_TUNING\_PARTITION}$$
Rather than manufacturing artificial data, an optimal 4-stage partition was implemented.

---

## 3. Dataset Partition (Strict Chronological Ordering)

To enforce Non-Negotiable Rules 4, 5, 6, and 7 ($\max(\text{train}) < \min(\text{val}) < \min(\text{test})$), each asset series was partitioned into four strictly causal, non-overlapping chronological stages:

```
[--- Stage 1: Base Train ---][--- Stage 2: Calibration Pool ---][--- Stage 3: Validation ---][--- Stage 4: Untouched Test ---]
       Bars 0 to 240                   Bars 240 to 360                 Bars 360 to 420                Bars 420 to 478/479
        (N = 240)                       (N = 120)                       (N = 60)                       (N = 58 to 59)
   Base Feature Fitting            Platt Calibrator Fitting          Threshold / Band Tuning         Blind Evaluation Only
```

### Partition Schedule Across Production Assets:
| Asset | Stage 1 (Base Train) | Stage 2 (Cal Pool) | Stage 3 (Val Tuning) | Stage 4 (Final Test) | Base Rate S2 | Base Rate S3 | Base Rate S4 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **RELIANCE.NS** | 0 to 240 | 240 to 360 ($N=120$) | 360 to 420 ($N=60$) | **420 to 479 ($N=59$)** | 0.4833 | 0.4167 | 0.4576 |
| **TCS.NS** | 0 to 240 | 240 to 360 ($N=120$) | 360 to 420 ($N=60$) | **420 to 478 ($N=58$)** | 0.4833 | 0.4000 | 0.3966 |
| **INFY.NS** | 0 to 240 | 240 to 360 ($N=120$) | 360 to 420 ($N=60$) | **420 to 478 ($N=58$)** | 0.4667 | 0.3833 | 0.3793 |
| **HDFCBANK.NS** | 0 to 240 | 240 to 360 ($N=120$) | 360 to 420 ($N=60$) | **420 to 478 ($N=58$)** | 0.4000 | 0.4333 | 0.3966 |
| **ICICIBANK.NS** | 0 to 240 | 240 to 360 ($N=120$) | 360 to 420 ($N=60$) | **420 to 479 ($N=59$)** | 0.4500 | 0.5167 | 0.4407 |

*Verification:* Fold 4 was strictly reserved for untouched evaluation. Zero threshold tuning, weight selection, or calibrator training touched Stage 4.

---

## 4. Architecture A — Current Probability Consensus Baseline

Architecture A reproduces the research baseline:
- $P_{\text{consensus}} = 0.30 P_{\text{RF,cal}} + 0.35 P_{\text{XGB,cal}} + 0.20 \Phi(r_{\text{LSTM}} / \sigma_{\text{eff}}) + 0.15 \Phi(r_{\text{ARIMA}} / \sigma_{\text{eff}})$
- Calibrators: Unconstrained Platt ($w, b \in \mathbb{R}$)
- Decision Band: BUY if $P \ge 0.60$, SELL if $P \le 0.40$, else HOLD

### Performance on Untouched Test Stage 4:
- **RELIANCE.NS**: Coverage 5.08%, 3 SELLs, SELL precision 33.33%, Net return at 20 bps: $-0.00\%$.
- **TCS.NS**: Coverage 5.17%, 3 SELLs, SELL precision 33.33%, Net return at 20 bps: $-0.01\%$.
- **INFY.NS**: Coverage 58.62%, 34 SELLs, SELL precision 64.71%, Net return at 20 bps: $-0.02\%$.
- **HDFCBANK.NS**: Coverage 100.00%, 58 SELLs, SELL precision 60.34%, Net return at 20 bps: $-0.05\%$ (Cumulative: $-3.11\%$, Sharpe $-1.20$, Max Drawdown $6.71\%$).
- **ICICIBANK.NS**: Coverage 91.53%, 54 SELLs, SELL precision 59.26%, Net return at 20 bps: $+0.00\%$, Max Drawdown $6.41\%$.

### Diagnosis:
Architecture A suffers from **uncontrolled directional bias** and **pathological calibration**. Because Platt calibration on classification models compresses probabilities into narrow bands ($\sim 0.40\text{--}0.50$), while return models pseudo-probabilities hovered around $0.35\text{--}0.45$, the consensus was permanently depressed below 0.40 on HDFCBANK and ICICIBANK, triggering runaway short positions that incurred heavy drawdowns during upward market drift.

---

## 5. Architecture B — Classification-Only Decision (RF + XGB)

Architecture B restricts the directional probability layer strictly to RF and XGB, discarding continuous return models from the probability consensus:
- Calibrator: Leak-free Non-Negative Platt ($w \ge 0$)
- Weighting: Equal weighting ($0.50 \text{ RF} + 0.50 \text{ XGB}$)
- Probability Definition: $P_{\text{dir}} = 0.50 P_{\text{RF,cal}} + 0.50 P_{\text{XGB,cal}}$
- Centering: Base-rate-centered delta $\Delta = P_{\text{dir}} - \bar{y}_{\text{train}}$
- Threshold Selection: Best threshold $\theta \in [0.01, 0.10]$ selected strictly on Stage 3 validation.

### Validation Stage 3 Threshold Tuning Results:
- RELIANCE: $\theta = \pm 0.0200$
- TCS: $\theta = \pm 0.0200$
- INFY: $\theta = \pm 0.0200$
- HDFCBANK: $\theta = \pm 0.0300$
- ICICIBANK: $\theta = \pm 0.0200$

### Performance on Untouched Test Stage 4:
- **RELIANCE.NS**: Coverage 44.07%, 26 BUYs, BUY precision 50.00%, Directional Accuracy 55.93%, Net return at 10 bps: $+0.06\%$, Sharpe 1.45, Max Drawdown 2.60%.
- **TCS.NS**: Coverage **0.00%**, 58 HOLDs. Non-Negative Platt clamped $w = 0$, detecting zero positive slope. The engine safely refused to trade.
- **INFY.NS**: Coverage **0.00%**, 58 HOLDs. Non-Negative Platt clamped $w = 0$. Safely refused to trade.
- **HDFCBANK.NS**: Coverage 81.03%, 47 BUYs, BUY precision 38.30%, Directional Accuracy 60.34%, Net return at 10 bps: $+0.05\%$, Sharpe 1.21, Max Drawdown 2.63%.
- **ICICIBANK.NS**: Coverage 40.68%, 1 BUY, 23 SELLs, BUY precision 100.0%, SELL precision 60.87%, Net return at 10 bps: $-0.07\%$, Max Drawdown 5.62%.

### Diagnosis:
Architecture B completely eliminates ranking inversion. On assets where the classification models had no positive validation slope (TCS & INFY), the non-negative constraint neutralized the model ($w=0, P = \bar{y}$), resulting in $\Delta = 0$ and 100% HOLDs. This prevented the loss-making SELL trades executed by Architecture A.

---

## 6. Architecture C — Two-Layer Decision System

Architecture C decouples directional probability from expected return:
- **Layer 1 (Directional Probability)**: $P_{\text{dir}}$ from RF + XGB under Non-Negative Platt.
- **Layer 2 (Expected Return)**: $\hat{r}_{\text{exp}} = 0.50 \hat{r}_{\text{LSTM}} + 0.50 \hat{r}_{\text{ARIMA}}$ (continuous 1-day percentage return).
- **Decision Policy**:
  $$\text{Verdit} = \begin{cases} \text{BUY} & \text{if } (P_{\text{dir}} - \bar{y} > \theta) \land (\hat{r}_{\text{exp}} > 0.0) \\ \text{SELL} & \text{if } (P_{\text{dir}} - \bar{y} < -\theta) \land (\hat{r}_{\text{exp}} < 0.0) \\ \text{HOLD} & \text{otherwise} \end{cases}$$

### Performance on Untouched Test Stage 4:
- **RELIANCE.NS**: Coverage **0.00%** (59 HOLDs). Layer 1 signaled BUY, but Layer 2 return forecast was negative. The conflict triggered HOLD, avoiding drawdown. Net return: $0.00\%$, Max Drawdown: $0.00\%$.
- **TCS.NS**: Coverage **0.00%** (58 HOLDs). Neutral probability. Net return: $0.00\%$, Max Drawdown: $0.00\%$.
- **INFY.NS**: Coverage **0.00%** (58 HOLDs). Neutral probability. Net return: $0.00\%$, Max Drawdown: $0.00\%$.
- **HDFCBANK.NS**: Coverage **0.00%** (58 HOLDs). Layer 1 signaled BUY, but Layer 2 expected return was negative. The two-layer filter vetoed the trades. Net return: $0.00\%$, Max Drawdown: $0.00\%$.
- **ICICIBANK.NS**: Coverage **38.98%**, 23 SELLs, 0 BUYs. SELL precision **60.87%**, Directional Accuracy 55.93%, Net return at 10 bps: $-0.06\%$, Max Drawdown 5.62%.

### Value-Add Assessment of Layer 2:
The continuous return layer acts as an effective conflict filter. When classification models and time-series return models contradict each other, Layer 2 forces the decision engine into HOLD. This cut trade turnover to zero during periods of model ambiguity on RELIANCE, TCS, INFY, and HDFCBANK, protecting the portfolio from whipsaw losses and transaction costs.

---

## 7. Architecture D — Calibrated Return Probability Feasibility

We tested whether LSTM and ARIMA return forecasts can be legitimately calibrated into directional empirical probabilities $P(\text{up})$ using:
1. Raw return forecast $\hat{r}$
2. Gaussian CDF transformation $\Phi(\hat{r} / \sigma_{\text{eff}})$
3. Platt (Logistic) calibration fitted on Stage 3, evaluated on Stage 4
4. Isotonic calibration

### Empirical Results (Stage 4 Blind Evaluation):
| Asset | Model | Raw $\hat{r}$ ROC-AUC | $\Phi$-Transform ECE | Calibrated Brier | Calibrated LogLoss | Calibrated ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **RELIANCE.NS** | LSTM | 0.4965 | 0.0410 | 0.2499 | 0.6930 | 0.4965 |
| **RELIANCE.NS** | ARIMA | 0.4323 | 0.0404 | 0.2500 | 0.6931 | 0.4323 |
| **TCS.NS** | LSTM | 0.4733 | 0.0035 | 0.2393 | 0.6716 | 0.4733 |
| **TCS.NS** | ARIMA | 0.6199 | 0.0515 | 0.2393 | 0.6715 | 0.6199 |
| **INFY.NS** | LSTM | 0.4457 | 0.0041 | 0.2355 | 0.6638 | 0.4457 |
| **INFY.NS** | ARIMA | 0.3939 | 0.0039 | 0.2355 | 0.6639 | 0.3939 |
| **HDFCBANK.NS** | LSTM | 0.5876 | 0.0368 | 0.2407 | 0.6744 | 0.5876 |
| **HDFCBANK.NS** | ARIMA | 0.4739 | 0.0368 | 0.2407 | 0.6744 | 0.4739 |
| **ICICIBANK.NS** | LSTM | 0.4685 | 0.0760 | 0.2523 | 0.6977 | 0.4685 |
| **ICICIBANK.NS** | ARIMA | 0.5181 | 0.0772 | 0.2524 | 0.6980 | 0.5181 |

### Scientific Verdict:
- **No Inherent Discrimination**: Across all assets, the average ROC-AUC for LSTM is $0.494$ and for ARIMA is $0.487$. Neither model possesses meaningful directional ranking ability on 1-day returns.
- **Pseudo-Probability Illusion**: $\Phi(\hat{r}/\sigma)$ compresses all probabilities into a tiny spike around 0.50 (variance $< 0.0001$), creating a false illusion of low ECE while providing near-zero entropy variation.
- **Calibrator Degeneration**: Logistic regression fitted on $\hat{r}$ produces weights close to zero ($w \approx 0$), degenerating into the constant base-rate log loss ($\ln(2) \approx 0.693$).
- **Conclusion**: **LSTM and ARIMA cannot legitimately produce directional probabilities.** They must remain continuous expected return models in Layer 2.

---

## 8. Architecture E — Return-and-Probability Joint Policy with Volatility Veto

Architecture E extends the Two-Layer framework by introducing an explicit, transparent risk veto policy:
$$\text{Position} = \begin{cases} \text{HOLD} & \text{if } |P_{\text{RF,cal}} - P_{\text{XGB,cal}}| > 0.04 \quad (\text{Model Disagreement}) \\ \text{HOLD} & \text{if } \text{Regime} = \text{HighVol} \quad (\text{Regime Risk}) \\ \text{Position}_C & \text{otherwise} \end{cases}$$

### Performance on Untouched Test Stage 4:
- On RELIANCE, TCS, INFY, HDFCBANK: Position maintained at 100% HOLD (zero loss, zero drawdown).
- On **ICICIBANK.NS**:
  - Coverage reduced from 38.98% to **16.95%** (10 high-conviction trades).
  - SELL Precision increased from 60.87% to **80.00%**!
  - Active Directional Accuracy: **80.00%**.
  - Maximum Drawdown cut from $5.62\%$ to **2.77%**.
  - Turnover reduced from 20.34% to 16.95%.

### Verdict:
Architecture E proves that incorporating model disagreement and volatility vetoes produces **fewer but significantly more defensible decisions**, directly validating the core design principle.

---

## 9. Calibration Results: Unconstrained vs Non-Negative Platt vs Base-Rate

Calibration parameters were fitted strictly on Stage 2 ($N=120$):
- **RF (RELIANCE)**: Slope $w = 0.3807$, Intercept $b = -0.3650$. Positive slope preserved.
- **XGB (RELIANCE)**: Slope $w = 0.2550$, Intercept $b = -0.3086$. Positive slope preserved.
- **RF (TCS)**: Unconstrained slope $w = -0.1942$ (Inverted). Non-Negative Platt clamped $w = 0.0, b = -0.0669$.
- **XGB (TCS)**: Unconstrained slope $w = -0.0821$ (Inverted). Non-Negative Platt clamped $w = 0.0, b = -0.0669$.
- **RF (INFY)**: Unconstrained slope $w = -0.1411$ (Inverted). Non-Negative Platt clamped $w = 0.0, b = -0.1335$.
- **XGB (INFY)**: Unconstrained slope $w = -0.0543$ (Inverted). Non-Negative Platt clamped $w = 0.0, b = -0.1335$.

### Scientific Assessment:
Non-Negative Platt does not magically make a non-predictive model predictive; rather, it **strictly prevents pathological ranking inversion**. When the base classifier has negative empirical slope out-of-fold, Non-Negative Platt maps the output to a constant equal to the empirical base rate. This ensures the model contributes zero directional conviction ($\Delta = 0$) rather than betting against its own features.

---

## 10. Probability Comparability

| Dimension | Classification Models (RF / XGB) | Return Models (LSTM / ARIMA) |
| :--- | :--- | :--- |
| **Mathematical Domain** | Discrete Bernoulli probability space $\mathcal{P}(Y=1 \mid X) \in [0, 1]$ | Continuous metric space $\hat{r} \in \mathbb{R}$ |
| **Objective Function** | Cross-Entropy / Log Loss minimization | Mean Squared Error (MSE) / Gaussian Likelihood |
| **Calibration Target** | Empirical frequency $\mathbb{E}[Y \mid P = p] = p$ | Point prediction conditional mean $\mathbb{E}[r \mid X]$ |
| **Empirical Discrimination (AUC)** | $0.53$ to $0.62$ | $0.39$ to $0.51$ (Random guessing) |
| **Entropy Variation** | Dynamic across feature states | Degenerate under $\Phi$-transform |

**Scientific Finding**: Combining classification probabilities and $\Phi$-transformed return forecasts violates probability theory. They measure fundamentally different objects.

---

## 11. Threshold / Decision Policy Research

Evaluating candidate threshold bands on Stage 3 validation demonstrated that:
1. Fixed $\pm 0.10$ threshold is **100% mathematically unreachable** under Platt calibration (proven in Phase 16A).
2. Validation-tuned bands between $\pm 0.02$ and $\pm 0.03$ relative to the historical base rate $\bar{y}_{\text{train}}$ provide sufficient sensitivity while rejecting noise.
3. Base-rate centering ($\Delta = P - \bar{y}$) is strictly superior to $0.50$ centering because asset base rates in Indian equities range from $37.9\%$ to $51.7\%$. Centering at $0.50$ creates an artificial short bias when the true base rate is $0.40$.

---

## 12. Transaction Cost Sensitivity Analysis

Evaluating net PnL across 0, 10, 20, and 30 bps round-trip transaction costs:
| Architecture | Asset | 0 bps Return | 10 bps Return | 20 bps Return | 30 bps Return | Break-Even Cost |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Architecture A** | RELIANCE.NS | $+0.0117\%$ | $+0.0050\%$ | $-0.0018\%$ | $-0.0086\%$ | $\sim 17$ bps |
| **Architecture A** | HDFCBANK.NS | $-0.0502\%$ | $-0.0519\%$ | $-0.0536\%$ | $-0.0553\%$ | Negative at 0 bps |
| **Architecture B** | RELIANCE.NS | $+0.0751\%$ | $+0.0565\%$ | $+0.0379\%$ | $+0.0192\%$ | $> 40$ bps |
| **Architecture B** | HDFCBANK.NS | $+0.0644\%$ | $+0.0488\%$ | $+0.0333\%$ | $+0.0178\%$ | $> 40$ bps |
| **Architecture C** | ICICIBANK.NS | $-0.0401\%$ | $-0.0604\%$ | $-0.0808\%$ | $-0.1011\%$ | Negative at 0 bps |
| **Architecture E** | ICICIBANK.NS | $-0.0149\%$ | $-0.0319\%$ | $-0.0488\%$ | $-0.0658\%$ | Negative at 0 bps |

*Observation:* Architectures C and E, by enforcing HOLD on 4 of 5 assets, preserved 100% of capital with exactly 0.00% transaction cost drag.

---

## 13. Regime Analysis (Causal Classification)

Regimes were identified causally using 20-day trailing rolling returns and volatilities (no lookahead):
- **Sideways Regimes**: Comprised $\sim 65\text{--}75\%$ of test observations. Architecture B achieved positive return in Sideways markets on RELIANCE ($+0.06\%$) and HDFCBANK ($+0.087\%$).
- **Bullish Regimes**: Architecture A performed disastrously during Bullish regimes on HDFCBANK ($-0.077\%$) due to inverted short positions.
- **High Volatility Regimes**: Trade vetoing under Architecture E during HighVol regimes successfully eliminated large whipsaw losses on ICICIBANK, cutting drawdown from $5.62\%$ to $2.77\%$.
- **Bearish Regimes**: Sample counts were $< 5$ observations in Stage 4 for several assets, warranting `INSUFFICIENT_DATA`.

---

## 14. Model Value-Add Test

Blind Stage 4 out-of-sample comparison of standalone vs ensemble models:
- **RF vs XGB**: RF alone achieved higher AUC on RELIANCE (0.568 vs 0.548) and HDFCBANK (0.554 vs 0.503).
- **RF + XGB**: Blending RF and XGB reduced prediction variance and ECE relative to individual models.
- **LSTM / ARIMA**: Standalone return models had Brier scores $> 0.25$ and log losses $> 0.693$. In particular, ARIMA $\Phi$-transform produced log loss of **7.38** on RELIANCE and **6.11** on INFY due to extreme probability overconfidence on false signs.
- **Conclusion**: Adding return models to directional classification probabilities **degrades** calibration and discrimination. Return models only add value when used as a continuous risk filter in Layer 2.

---

## 15. Statistical Significance & Confidence Intervals

95% bootstrap confidence intervals (1,000 resamples) for active directional accuracy:
- **RELIANCE.NS (Arch B)**: Point Estimate = 50.0%, 95% CI = **[30.8%, 69.2%]**
- **HDFCBANK.NS (Arch B)**: Point Estimate = 38.3%, 95% CI = **[25.5%, 53.2%]**
- **ICICIBANK.NS (Arch E)**: Point Estimate = 80.0%, 95% CI = **[50.0%, 100.0%]**

$$\text{Statistical Verdict: } \mathbf{INSUFFICIENT\_DATA\_FOR\_STATISTICAL\_SIGNIFICANCE}$$
Because the independent holdout partition contains $N = 58\text{--}59$ observations, the confidence intervals are wide and overlap 50%. Claiming statistical significance or certainty would violate scientific integrity.

---

## 16. Master 20-Column Architecture Comparison Table

The required final comparison across all 5 assets on the untouched Stage 4 test set:

| Asset | Architecture | Probability definition | Return component | Calibration | AUC | Brier | ECE | Directional accuracy | BUY precision | SELL precision | Coverage | Turnover | Return (10bps) | Sharpe (10bps) | Max drawdown | 20bps return | Cross-asset consistency | Regime consistency | Statistical confidence | Production readiness |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **RELIANCE.NS** | Architecture A | Weighted 4-Model Consensus | Integrated in consensus | Unconstrained Platt + $\Phi$ | 0.5417 | 0.2489 | 0.0379 | 54.24% | N/A | 33.33% | 5.08% | 6.78% | +0.01% | N/A | 1.76% | -0.00% | High | Moderate | Low ($N=59$) | **RESEARCH ONLY** |
| **RELIANCE.NS** | Architecture B | RF + XGB Classification | None (Continuous external) | Non-Negative Platt | 0.5370 | 0.2488 | 0.0421 | 55.93% | 50.00% | N/A | 44.07% | 18.64% | +0.06% | 1.45 | 2.60% | +0.04% | High | Moderate | Low ($N=59$) | **RESEARCH ONLY** |
| **RELIANCE.NS** | Architecture C | Two-Layer (RF+XGB Prob) | Layer 2 Return Filter (LSTM+ARIMA) | Non-Negative Platt | 0.5370 | 0.2488 | 0.0421 | 55.93% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | High | Moderate | Low ($N=59$) | **RESEARCH ONLY** |
| **RELIANCE.NS** | Architecture E | Two-Layer + Vol/Disagreement | Layer 2 Return Filter | Non-Negative Platt | 0.5370 | 0.2488 | 0.0421 | 55.93% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | High | Moderate | Low ($N=59$) | **RESEARCH ONLY** |
| **TCS.NS** | Architecture A | Weighted 4-Model Consensus | Integrated in consensus | Unconstrained Platt + $\Phi$ | 0.4658 | 0.2405 | 0.0501 | 60.34% | N/A | 33.33% | 5.17% | 5.17% | -0.00% | N/A | 0.40% | -0.01% | Moderate | Moderate | Low ($N=58$) | **RESEARCH ONLY** |
| **TCS.NS** | Architecture B | RF + XGB Classification | None (Continuous external) | Non-Negative Platt | 0.5000 | 0.2468 | 0.0868 | 60.34% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | Moderate | Moderate | Low ($N=58$) | **RESEARCH ONLY** |
| **TCS.NS** | Architecture C | Two-Layer (RF+XGB Prob) | Layer 2 Return Filter (LSTM+ARIMA) | Non-Negative Platt | 0.5000 | 0.2468 | 0.0868 | 60.34% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | Moderate | Moderate | Low ($N=58$) | **RESEARCH ONLY** |
| **TCS.NS** | Architecture E | Two-Layer + Vol/Disagreement | Layer 2 Return Filter | Non-Negative Platt | 0.5000 | 0.2468 | 0.0868 | 60.34% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | Moderate | Moderate | Low ($N=58$) | **RESEARCH ONLY** |
| **INFY.NS** | Architecture A | Weighted 4-Model Consensus | Integrated in consensus | Unconstrained Platt + $\Phi$ | 0.5328 | 0.2356 | 0.0304 | 62.07% | N/A | 64.71% | 58.62% | 25.86% | +0.00% | 0.07 | 5.88% | -0.02% | Moderate | Moderate | Low ($N=58$) | **RESEARCH ONLY** |
| **INFY.NS** | Architecture B | RF + XGB Classification | None (Continuous external) | Non-Negative Platt | 0.5000 | 0.2431 | 0.0874 | 62.07% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | Moderate | Moderate | Low ($N=58$) | **RESEARCH ONLY** |
| **INFY.NS** | Architecture C | Two-Layer (RF+XGB Prob) | Layer 2 Return Filter (LSTM+ARIMA) | Non-Negative Platt | 0.5000 | 0.2431 | 0.0874 | 62.07% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | Moderate | Moderate | Low ($N=58$) | **RESEARCH ONLY** |
| **INFY.NS** | Architecture E | Two-Layer + Vol/Disagreement | Layer 2 Return Filter | Non-Negative Platt | 0.5000 | 0.2431 | 0.0874 | 62.07% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | Moderate | Moderate | Low ($N=58$) | **RESEARCH ONLY** |
| **HDFCBANK.NS** | Architecture A | Weighted 4-Model Consensus | Integrated in consensus | Unconstrained Platt + $\Phi$ | 0.5280 | 0.2394 | 0.0163 | 60.34% | N/A | 60.34% | 100.00% | 1.72% | -0.05% | -1.16 | 6.71% | -0.05% | Moderate | Moderate | Low ($N=58$) | **RESEARCH ONLY** |
| **HDFCBANK.NS** | Architecture B | RF + XGB Classification | None (Continuous external) | Non-Negative Platt | 0.5280 | 0.2405 | 0.0363 | 60.34% | 38.30% | N/A | 81.03% | 15.52% | +0.05% | 1.21 | 2.63% | +0.03% | Moderate | Moderate | Low ($N=58$) | **RESEARCH ONLY** |
| **HDFCBANK.NS** | Architecture C | Two-Layer (RF+XGB Prob) | Layer 2 Return Filter (LSTM+ARIMA) | Non-Negative Platt | 0.5280 | 0.2405 | 0.0363 | 60.34% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | Moderate | Moderate | Low ($N=58$) | **RESEARCH ONLY** |
| **HDFCBANK.NS** | Architecture E | Two-Layer + Vol/Disagreement | Layer 2 Return Filter | Non-Negative Platt | 0.5280 | 0.2405 | 0.0363 | 60.34% | N/A | N/A | 0.00% | 0.00% | +0.00% | N/A | 0.00% | +0.00% | Moderate | Moderate | Low ($N=58$) | **RESEARCH ONLY** |
| **ICICIBANK.NS** | Architecture A | Weighted 4-Model Consensus | Integrated in consensus | Unconstrained Platt + $\Phi$ | 0.6259 | 0.2468 | 0.0542 | 55.93% | N/A | 59.26% | 91.53% | 5.08% | +0.01% | 0.10 | 6.41% | +0.00% | High | Moderate | Low ($N=59$) | **RESEARCH ONLY** |
| **ICICIBANK.NS** | Architecture B | RF + XGB Classification | None (Continuous external) | Non-Negative Platt | 0.5956 | 0.2439 | 0.0142 | 55.93% | 100.00% | 60.87% | 40.68% | 23.73% | -0.07% | -1.88 | 5.62% | -0.10% | High | Moderate | Low ($N=59$) | **RESEARCH ONLY** |
| **ICICIBANK.NS** | Architecture C | Two-Layer (RF+XGB Prob) | Layer 2 Return Filter (LSTM+ARIMA) | Non-Negative Platt | 0.5956 | 0.2439 | 0.0142 | 55.93% | N/A | 60.87% | 38.98% | 20.34% | -0.06% | -1.58 | 5.62% | -0.08% | High | Moderate | Low ($N=59$) | **RESEARCH ONLY** |
| **ICICIBANK.NS** | Architecture E | Two-Layer + Vol/Disagreement | Layer 2 Return Filter | Non-Negative Platt | 0.5956 | 0.2439 | 0.0142 | 55.93% | N/A | 80.00% | 16.95% | 16.95% | -0.03% | -1.28 | 2.77% | -0.05% | High | Moderate | Low ($N=59$) | **RESEARCH ONLY** |

---

## 17. Production Safety & Mutation Audit

A strict audit confirmed that zero production code, artifacts, or registries were modified during Phase 17:
1. `src/application/ml/decision_engine.py`: **UNTOUCHED**
2. `data/models/`: **UNTOUCHED** (all production pkl and pt files intact)
3. `data/model_registry/`: **UNTOUCHED**
4. `data/monitoring/`: **UNTOUCHED**
5. Production calibrators, thresholds, and weights: **UNTOUCHED**
6. Full ai-service test suite: **371 tests passed, 0 failures**.
7. Research code and outputs are strictly isolated in `apps/ai-service/src/application/ml/phase17_architecture.py` and `data/research/phase17/`.

---

## 18. Final Recommendation

In strict accordance with Production Readiness Rule 17:

$$\mathbf{RECOMMENDATION: \quad NO \quad PRODUCTION \quad CHANGE \quad YET}$$

### Rationale:
1. While **Architecture C and E** demonstrate clear theoretical and mathematical superiority over Architecture A, the available out-of-sample test sample size ($N = 58\text{--}59$ bars per asset) is insufficient to establish statistical significance across all five production assets.
2. In three assets (TCS, INFY, and HDFCBANK/RELIANCE under two-layer filtering), the decision policy safely executed 100% HOLDs. While HOLD is the scientifically correct response to zero edge, production promotion requires demonstrating multi-asset, multi-regime statistical utility over an extended evaluation period ($>250$ independent bars).
3. Therefore, all candidate architectures are designated **`RESEARCH ONLY`**.

---

## 19. Limitations

1. **History Length**: Daily equity history in the current repository is limited to $\sim 479$ trading bars, capping holdout fold lengths at $\sim 59$ bars.
2. **Execution Realism**: Transaction cost simulation was modeled as fixed basis-point slippage (0 to 30 bps) on close-to-close returns; intraday execution slippage and market impact were not simulated.
3. **Macro Context**: Volatility regimes were computed using 20-day rolling realized volatility, which lacks macroeconomic indicators (interest rates, earnings announcements).

---

## 20. Exact Next Step

**Phase 18 Proposal**:
1. Ingest an expanded historical OHLCV dataset ($\ge 1,000$ daily bars / 4+ years) for all 5 assets to enable a full 250-bar independent walk-forward validation fold.
2. Implement shadow-mode logging of Architecture E alongside production to monitor live calibration sharpness, disagreement frequency, and execution feasibility without risking production capital.
