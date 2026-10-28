# INVEST IQ: An Intelligent Stock Market Prediction System Using Hybrid Machine Learning and Sentiment Analysis for Investment Decision Support

**MD Salman A**  
Department of Artificial Intelligence and Machine Learning  
Email: candidate@investiq.ai  

---

### ABSTRACT
Quantitative equity forecasting in emerging markets is constrained by non-stationarity, low signal-to-noise ratios, and structural regime shifts. This paper presents INVEST IQ, an intelligent investment decision-support framework that evaluates multi-model machine learning consensus under realistic market frictions. We distinguish between an operational four-model linear consensus engine and an experimental two-layer risk-gated architecture that couples tree-based probability classification (Random Forest and XGBoost) with continuous return confirmation, protected by inter-model disagreement vetoes and volatility thresholds. The framework is validated on five major National Stock Exchange of India (NSE) equities (RELIANCE, TCS, INFY, HDFCBANK, ICICIBANK) across 1,240 historical trading bars using a 3-window expanding walk-forward out-of-sample design (300 test bars per asset; 1,500 total asset-day observations). Under transaction costs of 10 basis points per one-way execution (20 basis points per complete round trip), empirical results demonstrate that the risk-gated architecture functions primarily as an asymmetric capital preservation mechanism: during a prolonged bear market on TCS.NS, it reduced maximum drawdown from 42.05% to 9.96%, achieving +9.53% net return compared to -25.09% for Buy-and-Hold. Conversely, the system exhibits performance degradation during range-bound, mean-reverting regimes (HDFCBANK.NS: -17.60% net return), demonstrating that directional machine learning consensus requires explicit regime-switching gating before execution.

**Index Terms:** Financial Machine Learning, Decision Engine, Walk-Forward Validation, Non-Negative Platt Scaling, Risk Gating, FinBERT.

---

### I. INTRODUCTION
Financial time-series forecasting represents one of the most challenging domains for statistical learning due to low signal-to-noise ratios, time-varying return distributions, and abrupt macroeconomic regime shifts. Conventional financial machine learning approaches frequently oscillate between pure statistical models (e.g., ARIMA), deep sequence networks (e.g., LSTM), and gradient-boosted tree ensembles. However, individual architectures exhibit divergent failure modes across varying market environments: recurrent neural networks often lag structural trend turning points, autoregressive models struggle with non-linear feature interactions, and tree classifiers produce uncalibrated probability scores that trigger excessive portfolio turnover under realistic trading friction.

To address these challenges, this paper presents INVEST IQ, an intelligent investment decision-support system designed for emerging equity markets. Rather than deploying an unconstrained probability average or relying on a monolithic model, INVEST IQ implements a two-layer consensus architecture that enforces strict causal separation between feature extraction, directional probability estimation, continuous price forecasting, and execution risk gating.

---

### II. RELATED WORK
Contemporary quantitative finance literature encompasses four primary methodological paradigms:
1. **Econometric Time Series:** Box-Jenkins autoregressive integrated moving average (ARIMA) models capture linear autocorrelation structures but cannot incorporate complex non-linear feature interactions.
2. **Deep Sequence Modeling:** Long Short-Term Memory (LSTM) networks capture multi-step temporal dependencies, yet frequently suffer from phase lag and over-parameterization on noisy daily financial series.
3. **Tree-Based Ensembles:** Random Forests and XGBoost demonstrate state-of-the-art predictive performance on tabular financial features, but do not directly output calibrated investment probabilities.
4. **Domain-Specific Language Models:** Pre-trained financial transformers, notably FinBERT, extract qualitative sentiment polarity from unstructured financial news, providing information orthogonal to price-volume data.

While existing literature frequently demonstrates theoretical model combinations, empirical studies rarely evaluate such systems under rigorous walk-forward validation with transaction cost frictions across divergent emerging market assets.

---

### III. DATASET AND METHODOLOGY

#### A. Empirical Equities
The empirical evaluation was conducted on five high-liquidity equities listed on the National Stock Exchange of India (NSE): RELIANCE.NS, TCS.NS, INFY.NS, HDFCBANK.NS, and ICICIBANK.NS. Exactly 1,240 daily bars per asset were retrieved from October 4, 2021 to October 1, 2026. A 200-bar rolling warm-up is reserved for initializing the 200-day Simple Moving Average (SMA-200), leaving $N = 1,040$ usable supervised feature samples.

#### B. Directional Classification Layer
Class probabilities $P(Y_{t+1}=1 \mid X_t)$ are generated by Random Forest and XGBoost classifiers fitted strictly on historical training folds. To address probability distortion on tabular financial features, raw tree probabilities are calibrated out-of-fold using Non-Negative Platt Scaling:
$$P_{\text{cal}} = \frac{1}{1 + \exp(-(w P_{\text{raw}} + b))}, \quad \text{subject to } w \ge 0$$

#### C. Directional Consensus and Conviction Threshold
The directional probability consensus aggregates member predictions:
$$P_{\text{dir}} = 0.50 \cdot P_{\text{RF,cal}} + 0.50 \cdot P_{\text{XGB,cal}}$$
The conviction delta relative to the training base rate is $\Delta = P_{\text{dir}} - \text{Base\_Rate}$. To account for Platt calibration compression, the directional threshold is set to $|\Delta| > 0.02$.

#### D. Two-Layer Risk Gating and Veto Policy
To mitigate false breakouts, execution is governed by three veto filters:
1. **Inter-Model Disagreement Veto:** If $|P_{\text{RF,cal}} - P_{\text{XGB,cal}}| > \tau_{\text{disagree}}$, models are deemed unaligned and the position defaults to cash (HOLD).
2. **Volatility Regime Veto:** If 20-day rolling realized volatility exceeds the validated threshold ($\tau_{\text{vol}}$), trading is suppressed.
3. **Continuous Sign Confirmation:** A long position requires $\Delta > +0.02$ and $r_{\text{exp}} > 0$; a short position requires $\Delta < -0.02$ and $r_{\text{exp}} < 0$. In long-horizon walk-forward backtests, $r_{\text{exp}}$ was evaluated using a causal 5-day rolling return proxy to maintain computational tractability across 1,500 walk-forward iterations.

---

### IV. EXPERIMENTAL PROTOCOL

Validation follows an expanding walk-forward architecture across three non-overlapping out-of-sample windows of 100 test bars each:
- **Window 1:** Train `[0:440]`, Calibrate `[440:590]`, Validate `[590:740]`, Test `[740:840]`
- **Window 2:** Train `[0:540]`, Calibrate `[540:690]`, Validate `[690:840]`, Test `[840:940]`
- **Window 3:** Train `[0:640]`, Calibrate `[640:790]`, Validate `[790:940]`, Test `[940:1040]`

Total out-of-sample evaluation comprises 300 test bars per asset (1,500 pooled asset-day observations across 300 concurrent calendar trading days). Transaction costs of 10 basis points per one-way turn (20 bps per complete round-trip trade) are deducted on every position change.

---

### V. RESULTS AND DISCUSSION

#### A. Cross-Asset Performance Comparison

| Asset Symbol | Strategy Architecture | Directional Accuracy | Exposure (% Days) | Annualized Turnover | Net Return (10 bps fee) | Net Return (20 bps fee) | Sharpe Ratio ($R_f=0$) | Max Drawdown (Additive) | Benchmark Return (B&H) | Benchmark Drawdown |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **RELIANCE.NS** | Architecture E | 54.2% | 8.0% | 8.33% | **+1.16%** | -1.34% | 0.17 | **4.03%** | +11.52% | 17.66% |
| **TCS.NS** | Architecture E | 56.1% | 35.7% | 13.00% | **+9.53%** | +5.63% | 0.73 | **9.96%** | -25.09% | 42.05% |
| **INFY.NS** | Architecture E | 42.9% | 7.0% | 6.67% | **-7.41%** | -9.41% | -1.08 | **7.74%** | -13.12% | 34.66% |
| **HDFCBANK.NS**| Architecture E | 23.1% | 8.7% | 8.00% | **-17.60%** | -20.00% | -3.18 | **17.60%** | +17.25% | 13.65% |
| **ICICIBANK.NS**| Architecture E | 61.9% | 7.0% | 4.67% | **+6.97%** | +5.57% | 1.21 | **1.88%** | +8.96% | 11.75% |

#### B. Asymmetric Capital Preservation
On TCS.NS, the underlying asset declined -25.09% with a maximum drawdown of 42.05%. Architecture E achieved a **+9.53% net return** (Sharpe 0.73) with maximum drawdown capped at **9.96%**, preserving over 34% of capital. By enforcing disagreement and volatility vetoes, the system remained in cash for 64.3% of trading bars.

#### C. Failure Mode in Choppy Regimes
On HDFCBANK.NS, Architecture E failed severely, returning **-17.60%** with a 23.1% directional win rate while Buy-and-Hold gained +17.25%. Range-bound sideways action triggered false breakout entries, while vetoes suppressed participation in subsequent rebounds.

---

### VI. STATISTICAL EVALUATION

Hypothesis testing evaluated daily excess returns ($\Delta r_t = r_{\text{strategy}, t} - r_{\text{BH}, t}$) over 300 test bars:

| Asset Symbol | Mean Daily Excess Return | Paired $t$-test ($p$-value) | Newey-West HAC ($q=5$) $t$-stat ($p$-value) | Wilcoxon Signed-Rank ($p$-value) | Brier Forecast Loss DM Stat ($p$-value) | Statistical Inference ($\alpha = 0.05$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **RELIANCE.NS** | -0.0337% | $p = 0.635$ | $t = -0.452$ ($p = 0.652$) | $p = 0.976$ | $t = -0.571$ ($p = 0.569$) | Not Significant |
| **TCS.NS** | **+0.1185%** | $p = 0.240$ | $t = +1.029$ ($p = 0.304$) | $p = 0.092$ | $t = -0.889$ ($p = 0.375$) | Marginal significance at 10% under Wilcoxon; $H_0$ not rejected at 5% due to 64% cash days. |
| **INFY.NS** | +0.0194% | $p = 0.827$ | $t = +0.236$ ($p = 0.814$) | $p = 0.746$ | $t = -1.597$ ($p = 0.111$) | Not Significant |
| **HDFCBANK.NS**| **-0.1162%** | $p = 0.055$ | $\mathbf{t = -2.025}$ ($\mathbf{p = 0.044}$) | $p = 0.090$ | $t = -1.538$ ($p = 0.125$) | **Significant at unadjusted $\alpha = 0.05$ ($p = 0.044$); does not survive multiple-comparison control ($\alpha_{\text{Bonf}} = 0.010$).** |
| **ICICIBANK.NS**| -0.0066% | $p = 0.914$ | $t = -0.120$ ($p = 0.904$) | $p = 0.839$ | $t = -1.879$ ($p = 0.061$) | Not Significant |

*Multiple Testing and Econometric Interpretation:*
1. **Multiple Testing Correction:** When controlling the family-wise error rate across $m = 5$ asset hypothesis tests using Bonferroni correction ($\alpha_{\text{adjusted}} = 0.05 / 5 = 0.010$), HDFCBANK's nominal $p$-value of $0.044$ does not survive the adjusted threshold. It must be interpreted as an individual-asset finding rather than an asset-wide market law.
2. **Forecast Accuracy vs. Capital Preservation:** The Diebold-Mariano Brier forecast loss tests (evaluating probability calibration error $(P_t - y_t)^2$ against the historical base rate) show no statistically significant superiority over a naive constant prediction ($p$-values range from $0.061$ to $0.569$). This formally demonstrates that INVEST IQ's empirical edge does **not** stem from high-precision directional point forecasting ($P > 0.65$); rather, it stems from **defensive risk gating and drawdown reduction** achieved by remaining in cash during high-volatility regime phases.

---

### VII. ABLATION STUDY

| Architecture Variant | Mean Net Return (10 bps fee) | Mean Exposure (% of Days) | Mean Turnover (%) | Cross-Sectional Mean Max Drawdown | Causal Takeaway |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **1. RF Only** | +0.37% | 51.6% | 4.73% | 15.77% | High turnover, unmitigated whipsaws |
| **2. XGB Only** | -1.79% | 63.3% | 8.27% | 19.10% | Deep single-model drawdowns |
| **3. RF + XGB (Arch B)** | -3.12% | 58.7% | 7.93% | 19.01% | Ensembling reduces variance but retains drawdown |
| **4. Two-Layer (Arch C)**| -5.11% | 29.5% | 14.73% | 16.96% | Return filter halves exposure but lacks chop veto |
| **5. Full Veto (Arch E)**| **-1.47%** | **13.3%** | **8.13%** | **8.24%** | **Vetoes cut average asset drawdown by 56.6%** |

*Ablation Analysis Note:* All ablation variants were evaluated across identical out-of-sample test windows (Bars 740–1040) under identical 10 bps one-way (20 bps round-trip) transaction friction. Mean maximum drawdown represents the cross-sectional arithmetic average of the five individual asset drawdowns, not a diversified multi-asset portfolio drawdown (as multi-asset portfolio optimization was outside the experimental scope). The primary causal effect of the disagreement and volatility vetoes is a 56.6% reduction in individual asset peak-to-trough drawdown (from 19.01% to 8.24%), achieved by reducing active market exposure from 58.7% to 13.3%.

---

### VIII. LIMITATIONS AND THREATS TO VALIDITY
1. **Sample Size & Cross-Sectional Dependence:** Evaluation spans 1,240 bars across five large-cap Indian equities. While comprising 1,500 pooled evaluations, concurrency across the 300 test bars limits cross-sectional statistical independence.
2. **FinBERT Decoupling:** News sentiment functions as an auxiliary qualitative indicator for human oversight (weight 0.00 in numerical voting) to prevent news archive latency leakage.
3. **Distributional Assumptions:** Standard normal CDF transformations do not account for return leptokurtosis.
4. **Execution Timing:** Calculations assume Market-On-Close (MOC) execution at $C_t$. Real-world execution at the subsequent opening print ($O_{t+1}$) introduces overnight gap risk and was not modeled in this study.
5. **Diagnostic Regime Leakage:** Post-hoc regime classification diagnostics used a full-sample median volatility threshold across all 1,040 bars. While this did not affect causal walk-forward model training or policy execution, it represents a diagnostic lookahead limitation.

---

### IX. CONCLUSION AND FUTURE WORK
This study demonstrates that multi-model machine learning ensembles provide clear defensive utility in emerging equity markets, primarily by mitigating severe drawdowns rather than generating continuous market outperformance. Future research will explore end-to-end regime-switching Hidden Markov Models (HMM) to suppress trend-following entries during mean-reverting chop.

---

### REFERENCES
1. H. Araci, "FinBERT: Financial Sentiment Analysis with Pre-trained Language Models," *arXiv preprint arXiv:1908.10063*, 2019.
2. L. Breiman, "Random Forests," *Machine Learning*, vol. 45, no. 1, pp. 5–32, 2001.
3. T. Chen and C. Guestrin, "XGBoost: A Scalable Tree Boosting System," in *Proc. 22nd ACM SIGKDD Int. Conf. Knowl. Discovery Data Min.*, 2016, pp. 785–794.
4. S. Hochreiter and J. Schmidhuber, "Long Short-Term Memory," *Neural Computation*, vol. 9, no. 8, pp. 1735–1780, 1997.
5. G. E. P. Box, G. M. Jenkins, G. C. Reinsel, and G. M. Ljung, *Time Series Analysis: Forecasting and Control*, 5th ed. Hoboken, NJ: Wiley, 2015.
6. M. López de Prado, *Advances in Financial Machine Learning*. Hoboken, NJ: Wiley, 2018.
7. F. X. Diebold and R. S. Mariano, "Comparing Predictive Accuracy," *Journal of Business & Economic Statistics*, vol. 13, no. 2, pp. 253–263, 1995.
8. D. I. Harvey, S. J. Leybourne, and P. Newbold, "Testing the Equality of Prediction Mean Squared Errors," *International Journal of Forecasting*, vol. 13, no. 2, pp. 281–291, 1997.
9. W. K. Newey and K. D. West, "A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix," *Econometrica*, vol. 55, no. 3, pp. 703–708, 1987.
10. J. C. Platt, "Probabilistic Outputs for Support Vector Machines and Comparisons to Regularized Likelihood Methods," *Advances in Large Margin Classifiers*, vol. 10, no. 3, pp. 61–74, 1999.
