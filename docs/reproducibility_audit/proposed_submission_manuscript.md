# INVEST IQ: An Intelligent Stock Market Prediction System Using Hybrid Machine Learning and Sentiment Analysis for Investment Decision Support

**MD Salman A**  
Department of Artificial Intelligence and Machine Learning  
Email: candidate@investiq.ai  

---

### ABSTRACT
Quantitative equity forecasting in emerging markets is constrained by non-stationarity, low signal-to-noise ratios, and structural regime shifts. This paper presents INVEST IQ, an intelligent investment decision-support framework that evaluates multi-model machine learning consensus under realistic market frictions. We delineate between an operational four-model linear consensus engine and an experimental two-layer risk-gated architecture that couples tree-based probability classification (Random Forest and XGBoost) with continuous return confirmation, protected by inter-model disagreement vetoes and volatility thresholds. The framework is evaluated on five major National Stock Exchange of India (NSE) equities (RELIANCE.NS, TCS.NS, INFY.NS, HDFCBANK.NS, ICICIBANK.NS) across 1,240 historical trading bars using a 3-window expanding walk-forward out-of-sample design (300 test bars per asset; 1,500 total pooled asset-day observations). Under transaction costs of 10 basis points per one-way execution (20 basis points per complete round trip), empirical results demonstrate that the risk-gated architecture functions primarily as an asymmetric capital preservation mechanism: during a prolonged bear market on TCS.NS, it reduced maximum drawdown from 42.05% to 9.96%, achieving a +9.53% net return compared to -25.09% for Buy-and-Hold. Econometric hypothesis testing confirms that daily excess returns do not achieve statistically significant market-beating alpha after Newey–West HAC adjustment and Bonferroni family-wise multiple testing control, and Brier forecast loss scores do not surpass historical base rates. Furthermore, the system exhibits severe performance degradation during range-bound, mean-reverting regimes (HDFCBANK.NS: -17.60% net return), demonstrating that directional machine learning consensus requires explicit regime-switching gating before execution.

**Index Terms:** Financial Machine Learning, Decision Engine, Walk-Forward Validation, Non-Negative Platt Scaling, Risk Gating, FinBERT, Capital Preservation.

---

### I. INTRODUCTION
Financial time-series forecasting represents one of the most challenging domains for statistical learning due to low signal-to-noise ratios, time-varying return distributions, and abrupt macroeconomic regime shifts [6]. Conventional financial machine learning approaches frequently oscillate between pure statistical models (e.g., ARIMA [5]), deep sequence networks (e.g., LSTM [4]), and gradient-boosted tree ensembles [2], [3]. However, individual architectures exhibit divergent failure modes across varying market environments: recurrent neural networks often lag structural trend turning points, autoregressive models struggle with non-linear feature interactions, and tree classifiers produce uncalibrated probability scores that trigger excessive portfolio turnover under realistic trading frictions.

To address these challenges, this paper presents INVEST IQ, an intelligent investment decision-support system designed for emerging equity markets. Rather than deploying an unconstrained probability average or relying on a single monolithic model, INVEST IQ implements a two-layer consensus architecture that enforces strict causal separation between feature extraction, directional probability estimation, continuous price forecasting, and execution risk gating.

Crucially, this paper establishes a rigorous boundary between:
1. An **operational application architecture** (Architecture A) featuring a four-model linear consensus engine with visual sentiment integration deployed in the production decision engine; and
2. An **experimental risk-gated architecture** (Architecture E) evaluated across 1,500 walk-forward trading observations under realistic transaction costs.

Through rigorous out-of-sample backtesting and econometric validation, we demonstrate that the primary utility of machine learning consensus in emerging markets is not the generation of persistent excess alpha, but rather **asymmetric downside protection and capital preservation** during secular market declines.

---

### II. RELATED WORK
Contemporary quantitative finance and financial machine learning literature encompasses four primary methodological paradigms:

1. **Econometric Time Series:** Box-Jenkins Autoregressive Integrated Moving Average (ARIMA) models [5] capture linear autocorrelation structures and conditional mean dynamics but cannot incorporate high-dimensional, non-linear feature interactions.
2. **Deep Sequence Modeling:** Long Short-Term Memory (LSTM) recurrent networks [4] capture multi-step temporal dependencies, yet frequently suffer from phase lag, over-parameterization, and severe performance degradation on noisy daily financial series [6].
3. **Tree-Based Ensembles:** Random Forests [2] and XGBoost [3] demonstrate state-of-the-art predictive performance on tabular financial features, but their raw ensemble vote proportions do not represent calibrated posterior class probabilities [10].
4. **Domain-Specific Language Models:** Pre-trained financial transformers, notably FinBERT [1], extract qualitative sentiment polarity from unstructured financial news disclosures, providing sentiment signals orthogonal to price-volume data.
5. **Econometric Forecast Evaluation:** Statistical validation of predictive superiority requires controlling for autocorrelation and heteroskedasticity using Newey–West estimators [9] and evaluating forecast loss differentials via Diebold–Mariano [7] and Harvey–Leybourne–Newbold [8] frameworks.

While existing literature frequently demonstrates theoretical model combinations in idealized, frictionless backtests, empirical studies rarely evaluate such systems under strict expanding walk-forward validation with transaction cost frictions across divergent emerging market assets [6].

---

### III. SYSTEM ARCHITECTURE AND METHODOLOGY

#### A. Operational Decision Engine (Architecture A)
The production implementation of INVEST IQ (`decision_engine.py`) employs a multi-model linear consensus design:
- **Numerical Member Models:** Fuses four predictive streams with fixed weights: XGBoost ($w=0.35$), Random Forest ($w=0.30$), LSTM ($w=0.20$), and Auto-ARIMA ($w=0.15$).
- **Continuous-to-Probability Mapping:** Individual model predicted returns $\hat{r}_m$ are mapped into pseudo-directional probabilities via a standard normal cumulative distribution function (Gaussian CDF):
  $$P_m(Y=1 \mid \hat{r}_m) = \Phi\left(\frac{\hat{r}_m}{\sigma_r}\right)$$
- **Conviction Delta:** Consensus probability $P_{\text{ens}} = \sum_m w_m P_m$ is compared against a fixed conviction threshold $\Delta_{\text{th}} = \pm 0.10$ relative to 0.50.
- **FinBERT Sentiment Decoupling:** FinBERT sentiment scores [1] are ingested via an asynchronous NLP pipeline to provide visual qualitative indicators on the user dashboard. In the automated numerical consensus, FinBERT is assigned a weight of 0.00 to prevent historical news archive latency and lookahead bias.
- **Prophet Exclusion:** Facebook Prophet was evaluated during development but was explicitly excluded (`excluded.append("prophet")`) from short-term consensus due to severe trend miscalibration during rapid market turnarounds.
- **Operational Limitation:** Empirical analysis revealed that the Gaussian CDF transformation severely compresses probability values toward $0.50 \pm 0.03$. Consequently, consensus scores rarely breach the $\pm 0.10$ conviction threshold, defaulting almost entirely to cash (HOLD).

```
+-----------------------------------------------------------------------------------+
|               OPERATIONAL DECISION ENGINE (ARCHITECTURE A)                        |
|                                                                                   |
|  [ XGBoost (0.35) ]  [ RF (0.30) ]  [ LSTM (0.20) ]  [ ARIMA (0.15) ]             |
|          |                 |               |                 |                    |
|          +--------+--------+---------------+--------+        |                    |
|                   |                                 |        v                    |
|                   v                                 |   [ FinBERT (Weight 0.0) ]  |
|         Gaussian CDF Mapping: \Phi(r / \sigma)      |   (Visual UI Metadata Only) |
|                   |                                 +-------------+               |
|                   v                                               |               |
|     Linear Weighted Consensus (P_ens)                             |               |
|                   |                                               |               |
|     Fixed Threshold Delta: |\Delta| > 0.10                        |               |
|                   |                                               v               |
|                   +----------------------------------> [ User Dashboard UI ]      |
+-----------------------------------------------------------------------------------+
```

#### B. Experimental Risk-Gated Architecture (Architecture E)
To resolve the probability compression of Architecture A, an advanced two-layer consensus architecture (`phase18_architecture.py`) was formulated for empirical research:

```
+-----------------------------------------------------------------------------------+
|               EXPERIMENTAL RISK-GATED ARCHITECTURE (ARCHITECTURE E)               |
|                                                                                   |
|  [ Input Features: 200-SMA, RSI-14, MACD, Bollinger Bands, ATR (Zero Lookahead) ]|
|                                     |                                             |
|                                     v                                             |
|  +-----------------------------------------------------------------------------+  |
|  | LAYER 1: DIRECTIONAL CLASSIFICATION & NON-NEGATIVE PLATT CALIBRATION        |  |
|  |   - Random Forest Classifier (Weight: 0.50)                                 |  |
|  |   - XGBoost Classifier       (Weight: 0.50)                                 |  |
|  |   - Platt Scaling: P_cal = 1 / (1 + exp(-(w*P_raw + b))), subject to w >= 0  |  |
|  |   - Consensus Direction: P_dir = 0.50 * P_RF,cal + 0.50 * P_XGB,cal         |  |
|  |   - Conviction Delta: \Delta = P_dir - Base_Rate; Threshold |\Delta| > 0.02 |  |
|  +-----------------------------------------------------------------------------+  |
|                                     |                                             |
|                                     v                                             |
|  +-----------------------------------------------------------------------------+  |
|  | LAYER 2: CONTINUOUS CONFIRMATION FILTER                                     |  |
|  |   - Causal 5-Day Rolling Return Proxy: r_exp = (1/5) \sum_{k=1}^5 r_{t-k}   |  |
|  |   - Directional Agreement Rule: Sign(\Delta) == Sign(r_exp)                 |  |
|  +-----------------------------------------------------------------------------+  |
|                                     |                                             |
|                                     v                                             |
|  +-----------------------------------------------------------------------------+  |
|  | EXECUTION RISK GATING & VETO POLICY                                         |  |
|  |   1. Disagreement Veto: |P_RF,cal - P_XGB,cal| > \tau_disagree  --> CASH    |  |
|  |   2. Volatility Veto:   20-Day Realized Volatility > \tau_vol    --> CASH    |  |
|  |   3. Fee Friction Gate: Deduct 10 bps one-way (20 bps round trip)           |  |
|  +-----------------------------------------------------------------------------+  |
|                                     |                                             |
|                                     v                                             |
|               [ Filtered Market Position: {-1, 0, +1} ]                           |
+-----------------------------------------------------------------------------------+
```

1. **Layer 1 Directional Probability:** Random Forest [2] and XGBoost [3] classifiers are trained strictly on historical training folds. Raw ensemble tree probabilities are calibrated out-of-fold using Non-Negative Platt Scaling [10]:
   $$P_{\text{cal}} = \frac{1}{1 + \exp(-(w P_{\text{raw}} + b))}, \quad \text{subject to } w \ge 0$$
   The directional probability consensus is:
   $$P_{\text{dir}} = 0.50 \cdot P_{\text{RF,cal}} + 0.50 \cdot P_{\text{XGB,cal}}$$
   Conviction delta relative to the training base rate is $\Delta = P_{\text{dir}} - \text{Base\_Rate}$. To account for Platt calibration compression, the conviction threshold is set to $|\Delta| > 0.02$.

2. **Layer 2 Continuous Confirmation:** Directional signals require sign confirmation from continuous expected return ($r_{\text{exp}}$). A long position requires $\Delta > +0.02$ and $r_{\text{exp}} > 0$; a short position requires $\Delta < -0.02$ and $r_{\text{exp}} < 0$. In long-horizon walk-forward backtests, $r_{\text{exp}}$ was evaluated using a causal 5-day rolling return proxy ($r_{\text{exp}} = \frac{1}{5}\sum_{k=1}^5 r_{t-k}$) to maintain computational tractability across 1,500 walk-forward iterations.

3. **Risk Gating and Veto Policy:**
   - **Inter-Model Disagreement Veto:** If $|P_{\text{RF,cal}} - P_{\text{XGB,cal}}| > \tau_{\text{disagree}}$, models are unaligned and the position defaults to cash (HOLD).
   - **Volatility Regime Veto:** If 20-day rolling realized volatility exceeds the validated threshold ($\tau_{\text{vol}}$), trading is suppressed.

---

### IV. EXPERIMENTAL PROTOCOL

#### A. Empirical Equities and Feature Pipeline
The empirical evaluation was conducted on five high-liquidity equities listed on the National Stock Exchange of India (NSE): RELIANCE.NS, TCS.NS, INFY.NS, HDFCBANK.NS, and ICICIBANK.NS. Exactly 1,240 daily bars per asset were retrieved from October 4, 2021 to October 1, 2026. A 200-bar rolling warm-up is reserved for initializing the 200-day Simple Moving Average (SMA-200), leaving $N = 1,040$ usable supervised feature samples. Features include RSI-14, MACD (12, 26, 9), Bollinger Bands (20, 2), Average True Range (ATR-14), and rolling return momentum. All features are strictly backward-looking with zero future lookahead.

#### B. Walk-Forward Expanding Windows
To avoid lookahead bias and control for market non-stationarity [6], an expanding walk-forward design was implemented across three non-overlapping out-of-sample testing windows of 100 bars each:
- **Window 1:** Train `[0:440]`, Calibrate `[440:590]`, Validate `[590:740]`, Test `[740:840]`
- **Window 2:** Train `[0:540]`, Calibrate `[540:690]`, Validate `[690:840]`, Test `[840:940]`
- **Window 3:** Train `[0:640]`, Calibrate `[640:790]`, Validate `[790:940]`, Test `[940:1040]`

Total out-of-sample evaluation comprises 300 test bars per asset (1,500 pooled asset-day observations across 300 concurrent calendar trading days).

#### C. Transaction Cost and Return Conventions
- **Transaction Costs:** A realistic friction of 10 basis points (0.10%) per one-way execution (20 basis points per complete round-trip trade) is deducted on every position change ($|pos_t - pos_{t-1}| > 0.5$). Performance is also evaluated under 20 basis points one-way (40 bps round trip).
- **Return Convention:** Primary reported cumulative returns represent the linear arithmetic sum of daily net percentage returns: $R_{\text{arith}} = \sum_{t=1}^T r_{\text{net}, t}$, assuming daily fixed-notional capital rebalancing. Compounded geometric returns $R_{\text{comp}} = \prod_{t=1}^T (1 + r_{\text{net}, t}) - 1$ are reported side-by-side.
- **Drawdown Convention:** Maximum drawdown is computed as additive points on cumulative arithmetic returns ($\max_{s \le t} \sum_{i=1}^s r_i - \sum_{i=1}^t r_i$) and as percentage equity curve drawdown.
- **Sharpe Ratio Convention:** Sharpe ratios assume a zero risk-free benchmark rate ($R_f = 0.0\%$), annualized via $\sqrt{252} \cdot \frac{\text{mean}(r)}{\text{std}(r)}$. Sensitivity to an annualized Indian sovereign risk-free rate ($R_f = 6.5\%$) is also evaluated.

---

### V. RESULTS AND EMPIRICAL PERFORMANCE

#### A. Cross-Asset Performance Comparison

**TABLE I: OUT-OF-SAMPLE PERFORMANCE ACROSS FIVE NSE EQUITIES (300 TEST BARS PER ASSET)**

| Asset Symbol | Strategy Architecture | Directional Accuracy | Exposure (% Days) | Annualized Turnover | Net Return (10 bps fee) | Compounded Net Return | Net Return (20 bps fee) | Sharpe Ratio ($R_f=0$) | Sharpe ($R_f=6.5\%$) | Max Drawdown (Additive) | Equity Max DD | Benchmark B&H Return | Benchmark Additive DD |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **RELIANCE.NS** | Architecture E | 54.2% | 8.0% | 8.33% | **+1.16%** | +1.27% | -1.34% | 0.17 | -1.07 | **4.03%** | 4.83% | +11.52% | 17.66% |
| **TCS.NS** | Architecture E | 56.1% | 35.7% | 13.00% | **+9.53%** | +10.23% | +5.63% | 0.73 | +0.21 | **9.96%** | 9.72% | -25.09% | 42.05% |
| **INFY.NS** | Architecture E | 42.9% | 7.0% | 6.67% | **-7.41%** | -7.22% | -9.41% | -1.08 | -2.23 | **7.74%** | 7.58% | -13.12% | 34.66% |
| **HDFCBANK.NS**| Architecture E | 23.1% | 8.7% | 8.00% | **-17.60%** | -16.25% | -20.00% | -3.18 | -4.58 | **17.60%** | 16.25% | +17.25% | 13.65% |
| **ICICIBANK.NS**| Architecture E | 61.9% | 7.0% | 4.67% | **+6.97%** | +7.07% | +5.57% | 1.21 | -0.13 | **1.88%** | 1.88% | +8.96% | 11.75% |

#### B. Asymmetric Capital Preservation
On TCS.NS, the underlying asset suffered a severe secular decline of -25.09% with an additive drawdown of 42.05% (35.44% equity drawdown). Architecture E achieved a **+9.53% net return** (+10.23% compounded; Sharpe 0.73) with maximum drawdown strictly capped at **9.96%** (9.72% equity drawdown), preserving over 34% of investor capital relative to Buy-and-Hold. By enforcing disagreement and volatility vetoes, the system remained safely in cash for 64.3% of trading bars.

#### C. Failure Modes in Mean-Reverting Regimes
On HDFCBANK.NS, Architecture E degraded severely, returning **-17.60%** (-16.25% compounded) with an abysmal 23.1% directional win rate while Buy-and-Hold gained +17.25%. Range-bound sideways price action triggered repeated false breakout entries, while vetoes suppressed participation in subsequent sharp mean-reverting rebounds. On INFY.NS, the strategy incurred -7.41% net return due to whipsaw losses. Furthermore, on RELIANCE.NS, extreme defensiveness (holding cash for 92.0% of days) resulted in cash drag (+1.16% net return vs +11.52% for Buy-and-Hold).

---

### VI. ECONOMETRIC AND STATISTICAL EVALUATION

To assess whether strategy returns statistically outperform Buy-and-Hold, econometric hypothesis tests were conducted on daily excess returns:
$$d_t = r_{\text{strategy}, t} - r_{\text{BH}, t}, \quad t = 1, \dots, 300$$
We test $H_0: \mathbb{E}[d_t] = 0$ using paired Student's $t$-tests, Newey–West Heteroskedasticity and Autocorrelation Consistent (HAC) $t$-tests [9] with lag truncation $q = 5$ ($\approx \lfloor 4(T/100)^{2/9} \rfloor$), and Wilcoxon signed-rank tests. In addition, genuine forecast probability accuracy is evaluated using Diebold–Mariano [7], [8] Brier score loss differentials:
$$d_{\text{Brier}, t} = (P_{\text{base}} - y_t)^2 - (\hat{P}_{\text{model}} - y_t)^2$$

**TABLE II: ECONOMETRIC HYPOTHESIS TESTS ON DAILY EXCESS RETURNS (300 OUT-OF-SAMPLE TEST BARS)**

| Asset Symbol | Mean Daily Excess Return | Paired $t$-test ($p$-value) | Newey-West HAC ($q=5$) $t$-stat ($p$-value) | Wilcoxon Signed-Rank ($p$-value) | Diebold-Mariano Brier Stat ($p$-value) | Model Brier Score | Base-Rate Brier Score | Econometric Conclusion ($\alpha = 0.05$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **RELIANCE.NS** | -0.0337% | $p = 0.635$ | $t = -0.452$ ($p = 0.652$) | $p = 0.976$ | $t = -0.571$ ($p = 0.569$) | 0.2509 | 0.2495 | Indistinguishable from B&H |
| **TCS.NS** | **+0.1185%** | $p = 0.240$ | $t = +1.029$ ($p = 0.304$) | $p = 0.092$ | $t = -0.889$ ($p = 0.375$) | 0.2479 | 0.2456 | $H_0$ not rejected at 5%; capital preservation driven by 64% cash days |
| **INFY.NS** | +0.0194% | $p = 0.827$ | $t = +0.236$ ($p = 0.814$) | $p = 0.746$ | $t = -1.597$ ($p = 0.111$) | 0.2538 | 0.2446 | Indistinguishable from B&H |
| **HDFCBANK.NS**| **-0.1162%** | $p = 0.055$ | $\mathbf{t = -2.025}$ ($\mathbf{p = 0.044}$) | $p = 0.090$ | $t = -1.538$ ($p = 0.125$) | 0.2537 | 0.2441 | Significant underperformance at nominal $\alpha=0.05$; does not survive multiple-testing control |
| **ICICIBANK.NS**| -0.0066% | $p = 0.914$ | $t = -0.120$ ($p = 0.904$) | $p = 0.839$ | $t = -1.879$ ($p = 0.061$) | 0.2591 | 0.2475 | Indistinguishable from B&H |

#### Econometric Findings and Multiple Testing Control:
1. **Multiple Testing Correction:** When testing across $m = 5$ simultaneous asset hypotheses, unadjusted testing inflates the family-wise error rate ($\text{FWER} \le 1 - (1 - 0.05)^5 \approx 22.6\%$). Applying Bonferroni correction:
   $$\alpha_{\text{Bonferroni}} = \frac{0.05}{5} = 0.010$$
   HDFCBANK's nominal $p$-value ($p = 0.0438$) is strictly greater than $0.010$. Therefore, nominal underperformance on HDFCBANK **does not survive family-wise multiple testing control**. It must be reported as an individual-stock empirical observation rather than an asset-wide statistical certainty.
2. **Absence of Statistically Significant Alpha:** On TCS.NS, despite a +34.62% arithmetic spread over Buy-and-Hold, the Newey–West HAC test ($t = +1.029, p = 0.304$) does not reject $H_0$. The strategy remained in cash for 64.3% of days, yielding identical zero returns on cash days and resulting in a high variance of excess return differences.
3. **Forecast Accuracy vs. Risk Gating:** Diebold–Mariano tests comparing model Brier probability error against historical base rates indicate no statistically significant predictive superiority ($p$-values range from 0.061 to 0.569; model Brier scores are slightly worse than base rates). This proves that INVEST IQ's empirical edge does **not** arise from superior directional point prediction, but from **defensive risk gating and drawdown truncation**.

---

### VII. ABLATION STUDY

To quantify the marginal contribution of each architectural component, an ablation study was conducted across all five equities under identical out-of-sample test splits (Bars 740–1040) and transaction frictions (10 bps one-way / 20 bps round trip).

**TABLE III: ABLATION ANALYSIS OF CONSENSUS AND RISK-GATING LAYERS**

| Architecture Variant | RELIANCE Return | TCS Return | INFY Return | HDFCBANK Return | ICICIBANK Return | Cross-Sectional Mean Net Return | Mean Exposure (% Days) | Mean Turnover | Cross-Sectional Mean Max Drawdown | Primary Causal Takeaway |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1. RF Only (Uncalibrated)** | -8.20% | +11.77% | -8.49% | -13.38% | +20.15% | +0.37% | 51.6% | 4.73% | 15.77% | High turnover, unmitigated whipsaws |
| **2. XGB Only (Uncalibrated)**| -25.27%| +11.77% | +0.00% | -17.29% | +21.86% | -1.79% | 63.3% | 8.27% | 19.10% | Extreme single-model drawdowns |
| **3. RF + XGB (Arch B)**      | -24.01%| +11.77% | -3.40% | -17.29% | +17.36% | -3.12% | 58.7% | 7.93% | 19.01% | Ensembling reduces variance but retains deep drawdowns |
| **4. Two-Layer (Arch C)**     | -3.17% | +9.53%  | -18.65%| -19.07% | +5.81%  | -5.11% | 29.5% | 14.73%| 16.96% | Return confirmation halves exposure but lacks chop veto |
| **5. Full Veto (Arch E)**     | **+1.16%**| **+9.53%**| **-7.41%**| **-17.60%**| **+6.97%**| **-1.47%** | **13.3%** | **8.13%**| **8.24%** | **Vetoes cut average asset drawdown by 56.6%** |

*Ablation Analysis Interpretation:*
Mean maximum drawdown represents the cross-sectional arithmetic average of the five individual asset drawdowns, not a diversified multi-asset portfolio drawdown (as multi-asset portfolio optimization was outside the experimental scope). The primary causal effect of the disagreement and volatility vetoes is a **56.6% reduction in individual asset peak-to-trough drawdown** (from 19.01% down to 8.24%), achieved by pruning active market exposure from 58.7% to 13.3%.

---

### VIII. THREATS TO VALIDITY AND PRACTICAL LIMITATIONS

1. **Execution Timing Assumption:** Backtests assume Market-On-Close (MOC) execution at price $C_t$ with returns earned over $(C_t, C_{t+1}]$. In live market operations, automated signals computed after the official market close (15:30 IST) cannot be executed until the subsequent opening print ($O_{t+1}$). This introduces overnight gap risk and execution slippage that were not modeled.
2. **Diagnostic Regime Volatility Lookahead:** In post-hoc diagnostic analysis (`phase17_architecture.py`), the median volatility threshold was computed across the full 1,040-bar series. While walk-forward model training and trading decisions were strictly causal and isolated, post-hoc regime classification diagnostics contain full-sample lookahead.
3. **Cross-Sectional Dependence:** Evaluation spans 1,500 pooled asset-day observations across five large-cap Indian equities. Because the 300 out-of-sample test bars coincide across identical calendar dates, the observations share macroeconomic covariance and are not cross-sectionally independent.
4. **Prophet and FinBERT Decoupling:** Facebook Prophet was excluded from the consensus engine due to empirical miscalibration during market corrections. FinBERT operates solely as an auxiliary qualitative indicator for human oversight (weight 0.00 in numerical consensus) to prevent historical news archive latency.
5. **Sovereign Benchmark Rate Sensitivity:** All primary Sharpe ratios assume a zero risk-free benchmark ($R_f = 0.0\%$). Incorporating a realistic Indian sovereign 10-year benchmark rate ($R_f = 6.5\%$ annualized) reduces the strategy Sharpe ratio from 0.73 to 0.21 on TCS.NS and from 1.21 to -0.13 on ICICIBANK.NS.
6. **Random-Seed Sensitivity:** Re-fitting Random Forest classifiers with varying random seeds introduces minor stochastic variations in out-of-sample net returns ($\le 0.9\%$ variation on TCS and RELIANCE) due to bootstrap subsampling.

---

### IX. CONCLUSION AND FUTURE WORK
This study evaluated multi-model machine learning consensus under realistic emerging market frictions. The empirical evidence demonstrates that machine learning consensus does not provide statistically significant predictive alpha over Buy-and-Hold. Instead, its demonstrable utility lies in **asymmetric downside protection and capital preservation** during secular market crashes. Conversely, in mean-reverting, range-bound markets, directional classification suffers from severe whipsaw losses. Future research will explore end-to-end regime-switching Hidden Markov Models (HMM) to automatically suppress trend-following entries during sideways consolidation.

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
10. J. C. Platt, "Probabilistic Outputs for Support Vector Machines and Comparisons to Regularized Likelihood Methods," in *Advances in Large Margin Classifiers*, A. J. Smola, P. Bartlett, B. Schölkopf, and D. Schuurmans, Eds. Cambridge, MA: MIT Press, 2000, pp. 61–74.
