# INVEST IQ — PORTFOLIO ACCOUNTING & RISK VALIDATION

**Document:** Mathematical Invariant Proof & Empirical Verification Report  
**Domain Service:** `PortfolioCalculationService` & `PortfolioRiskCalculationService`  
**Execution Verification Script:** `scratch/verify_phase12_portfolio.py`  
**Verification Date:** November 2026  

---

## 1. Accounting Formulae & Invariants

INVEST IQ enforces exact decimal arithmetic (`Money` value object backed by Python `Decimal`) to eliminate floating-point rounding errors across all portfolio accounting metrics.

### 1.1 Position & Cost Basis Mechanics
1. **Weighted Average Cost Basis:**
   $$\text{Avg Cost}_{\text{new}} = \frac{(\text{Qty}_{\text{old}} \times \text{Avg Cost}_{\text{old}}) + (\text{Qty}_{\text{buy}} \times P_{\text{buy}})}{\text{Qty}_{\text{old}} + \text{Qty}_{\text{buy}}}$$
2. **Realized Profit / Loss on Sell:**
   $$\text{Realized Gain} = \text{Qty}_{\text{sold}} \times (P_{\text{sell}} - \text{Avg Cost})$$
   When a position is partially sold, the remaining position maintains the identical average cost basis.
3. **Unrealized Gain / Loss:**
   $$\text{Unrealized Gain} = \text{Qty}_{\text{remaining}} \times (P_{\text{current}} - \text{Avg Cost})$$
4. **Total Portfolio Value:**
   $$\text{Total Value} = \sum_{i=1}^N (\text{Qty}_i \times P_{\text{current}, i}) + \text{Cash Balance}$$
5. **Net Deposit Return Basis:**
   $$\text{Simple Return \%} = \frac{\text{Realized Gain} + \text{Unrealized Gain} + \text{Dividends}}{\text{Net Deposits}} \times 100$$

---

## 2. Portfolio Risk & Cash Dilution Mathematics

### 2.1 The Cash Dilution Model
Cash yields a deterministic daily return of $0.0\%$ with zero volatility ($\sigma_{\text{cash}} = 0$). In a portfolio containing both risky equities and cash:
- Equity weight: $w_i = \frac{\text{Market Value}_i}{V_{\text{total}}}$ where $V_{\text{total}} = V_{\text{stocks}} + \text{Cash}$.
- Cash weight: $w_{\text{cash}} = \frac{\text{Cash}}{V_{\text{total}}}$.
- Portfolio daily return series:
  $$r_{p, t} = \sum_{i=1}^N w_i r_{i, t} + w_{\text{cash}} \times 0 = \sum_{i=1}^N w_i r_{i, t}$$

### 2.2 Mathematical Proof of Monetary VaR Invariance
Let $V_{\text{stocks}}$ be the value of stock holdings and $C$ be the cash balance, so $V_{\text{total}} = V_{\text{stocks}} + C$.
The 95% historical empirical return quantile is:
$$q_{0.05}(r_p) = q_{0.05}\left(\frac{V_{\text{stocks}}}{V_{\text{total}}} r_{\text{stocks}}\right) = \frac{V_{\text{stocks}}}{V_{\text{total}}} q_{0.05}(r_{\text{stocks}})$$
Percentage VaR is defined as the positive loss:
$$\text{VaR}_{95\%} = -\frac{V_{\text{stocks}}}{V_{\text{total}}} q_{0.05}(r_{\text{stocks}})$$
Monetary VaR is computed as:
$$\text{Monetary VaR}_{95} = V_{\text{total}} \times \text{VaR}_{95\%} = V_{\text{total}} \times \left(-\frac{V_{\text{stocks}}}{V_{\text{total}}} q_{0.05}(r_{\text{stocks}})\right) = -V_{\text{stocks}} q_{0.05}(r_{\text{stocks}})$$

**Theorem:** *Adding cash $C$ increases $V_{\text{total}}$ and decreases $\text{VaR}_{95\%}$ proportionally, but leaves $\text{Monetary VaR}_{95}$ completely invariant.*

---

## 3. Empirical Verification Test Run

The deterministic test suite `scratch/verify_phase12_portfolio.py` executed live against Core API and AI Service with zero mocks:

```
=====================================================================
PHASE 12 DETERMINISTIC PORTFOLIO VERIFICATION
=====================================================================

[Step 1] Authenticating as Admin... SUCCESS.
[Step 2] Resolving RELIANCE.NS instrument ID: b4d637e6-9243-4abe-bec0-270ed4fc0bfc
[Step 3] Creating fresh test portfolio: ID 3c731ef9-42ba-40b3-a81f-25b1b5f15dc5
[Step 4] Depositing 300,000 INR virtual cash: Recorded.
[Step 5] Buying 200 shares of RELIANCE.NS at 1,367.00 INR (Cost: 273,400 INR): Confirmed.
[Step 6] Selling 50 shares of RELIANCE.NS at 1,380.00 INR (Proceeds: 69,000 INR): Confirmed.
[Step 7] Testing Oversell Rejection: Attempting to sell 151 shares...
         Rejected with HTTP 422: "Cannot sell 151 shares; holding only has 150"

[Step 8] Verifying Portfolio Summary:
         - Remaining Quantity: 150.00 (Exact match)
         - Cost Basis: 205,050.00 INR (Exact match)
         - Realized Gain: 650.00 INR (Exact match: 50 * (1380 - 1367))
         - Cash Balance: 95,600.00 INR (Exact match: 300,000 - 273,400 + 69,000)
         - Total Portfolio Value: 300,650.00 INR (Exact match: 205,050 + 95,600)
         - Simple Return: +0.2167% (Exact match: 650 / 300,000)

[Step 9] Verifying Initial Risk & Asset Weights:
         - Stock Weight: 68.2022% (Exact: 205,050 / 300,650)
         - Cash Weight: 31.7978% (Exact: 95,600 / 300,650)
         - Historical VaR 95%: 1.3799%
         - Historical Monetary VaR: 4,148.67 INR
         - Parametric VaR 95%: 1.6075%
         - Parametric Monetary VaR: 4,832.95 INR

[Step 10] Depositing Extra 100,000 INR Cash (Testing Invariance):
         - Total Portfolio Value: 400,650.00 INR
         - Historical VaR 95%: 1.0355% (Decreased from 1.3799%)
         - Historical Monetary VaR: 4,148.73 INR (Invariant: Diff = 0.06 INR)
         - Parametric VaR 95%: 1.2063% (Decreased from 1.6075%)
         - Parametric Monetary VaR: 4,833.04 INR (Invariant: Diff = 0.09 INR)

=====================================================================
ALL PHASE 12 VERIFICATION CHECKS PASSED WITH ZERO DEFECTS!
=====================================================================
```

