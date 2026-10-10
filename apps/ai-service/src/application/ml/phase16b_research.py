"""
Phase 16B — Calibration Constraint & Decision-Band Research Utilities.

INVEST IQ PREDICTIVE INTELLIGENCE PLATFORM
STATUS: RESEARCH / AUDIT ONLY (Strictly Non-Production)
"""

import math
from typing import Any
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    brier_score_loss,
    log_loss,
    accuracy_score,
    roc_auc_score,
    precision_recall_curve,
    auc,
    balanced_accuracy_score,
)

from src.infrastructure.ml.features.engineer import FeatureEngineer
from src.application.ml.phase16a_investigation import (
    compute_ece,
    compute_reliability_curve,
    compute_binary_entropy,
    compute_sharpness_metrics,
    compute_discrimination_metrics,
    compute_calibration_metrics,
    compute_compression_metrics,
    compute_theoretical_platt_bounds,
)


def fit_non_negative_platt(
    p_raw: np.ndarray, y: np.ndarray, c_reg: float = 1.0
) -> tuple[float, float]:
    """
    Fit Platt logistic calibration P = 1 / (1 + exp(-(w * p + b)))
    strictly subject to the non-negativity constraint w >= 0.

    When the empirical raw signal is negatively correlated with the target,
    w shrinks to 0.0, collapsing safely to the base-rate prior b = logit(mean(y))
    and completely preventing ranking inversion.
    """
    p_raw = np.asarray(p_raw, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)

    def nll(params):
        w, b = params
        z = np.clip(w * p_raw + b, -30.0, 30.0)
        p_cal = 1.0 / (1.0 + np.exp(-z))
        eps = 1e-12
        p_cal = np.clip(p_cal, eps, 1.0 - eps)
        loss = -np.sum(y * np.log(p_cal) + (1.0 - y) * np.log(1.0 - p_cal))
        reg = (0.5 / c_reg) * (w**2)
        return loss + reg

    # Initial guess: slight positive slope with intercept matching base rate
    p_mean = float(np.mean(y))
    p_mean = max(1e-4, min(1.0 - 1e-4, p_mean))
    b_init = math.log(p_mean / (1.0 - p_mean))

    res = minimize(
        nll,
        x0=[0.5, b_init],
        bounds=[(0.0, None), (None, None)],
        method="L-BFGS-B",
    )
    w_opt = float(res.x[0])
    b_opt = float(res.x[1])
    return round(w_opt, 6), round(b_opt, 6)


def evaluate_threshold_band(
    probabilities: np.ndarray,
    targets: np.ndarray,
    realized_returns_1d: np.ndarray,
    threshold: float,
    center_point: float = 0.50,
    cost_per_trade_bps: float = 5.0,
) -> dict[str, Any]:
    """
    Research evaluation of a candidate DecisionEngine threshold band.

    Decision Rule:
        delta = P - center_point
        BUY  if delta > +threshold
        SELL if delta < -threshold
        HOLD otherwise
    """
    p = np.asarray(probabilities, dtype=np.float64)
    y = np.asarray(targets, dtype=int)
    r = np.asarray(realized_returns_1d, dtype=np.float64)
    n = len(p)
    if n == 0:
        return {"threshold": threshold, "coverage": 0.0}

    deltas = p - center_point
    buy_mask = deltas > threshold
    sell_mask = deltas < -threshold
    hold_mask = (~buy_mask) & (~sell_mask)

    buy_count = int(np.sum(buy_mask))
    sell_count = int(np.sum(sell_mask))
    hold_count = int(np.sum(hold_mask))
    active_count = buy_count + sell_count

    coverage = active_count / n
    buy_coverage = buy_count / n
    sell_coverage = sell_count / n
    hold_coverage = hold_count / n

    # Active Accuracy: did the trade predict directional sign of next day?
    # BUY correct if y == 1 (r > 0), SELL correct if y == 0 (r < 0)
    buy_correct = int(np.sum((y == 1) & buy_mask))
    sell_correct = int(np.sum((y == 0) & sell_mask))

    buy_precision = (buy_correct / buy_count) if buy_count > 0 else None
    sell_precision = (sell_correct / sell_count) if sell_count > 0 else None
    active_accuracy = (
        ((buy_correct + sell_correct) / active_count) if active_count > 0 else None
    )

    # Strategy PnL simulation (1-day hold)
    # Positions: +1 for BUY, -1 for SELL, 0 for HOLD
    positions = np.zeros(n, dtype=np.float64)
    positions[buy_mask] = 1.0
    positions[sell_mask] = -1.0

    raw_pnl = positions * r
    cost_drag = (cost_per_trade_bps / 10000.0) * np.abs(positions)
    net_pnl = raw_pnl - cost_drag

    avg_realized_return = float(np.mean(net_pnl))
    vol = float(np.std(net_pnl))
    sharpe = (
        (avg_realized_return / vol * math.sqrt(252.0))
        if vol > 1e-8 and active_count >= 5
        else None
    )

    # Max Drawdown
    cum_ret = np.cumsum(net_pnl)
    cum_max = np.maximum.accumulate(cum_ret)
    drawdowns = cum_max - cum_ret
    max_dd = float(np.max(drawdowns)) if len(drawdowns) > 0 else 0.0

    return {
        "threshold": round(threshold, 4),
        "center_point": round(center_point, 4),
        "total_samples": n,
        "active_trades": active_count,
        "coverage": round(coverage, 4),
        "buy_count": buy_count,
        "buy_coverage": round(buy_coverage, 4),
        "sell_count": sell_count,
        "sell_coverage": round(sell_coverage, 4),
        "hold_count": hold_count,
        "hold_coverage": round(hold_coverage, 4),
        "active_accuracy": round(active_accuracy, 4) if active_accuracy is not None else None,
        "buy_precision": round(buy_precision, 4) if buy_precision is not None else None,
        "sell_precision": round(sell_precision, 4) if sell_precision is not None else None,
        "avg_realized_return_pct": round(avg_realized_return * 100.0, 4),
        "annualized_vol_pct": round(vol * math.sqrt(252.0) * 100.0, 4) if vol > 1e-8 else 0.0,
        "sharpe_ratio": round(sharpe, 4) if sharpe is not None else None,
        "max_drawdown_pct": round(max_dd * 100.0, 4),
        "cost_drag_bps": cost_per_trade_bps,
    }


def compute_empirical_distribution_summary(values: np.ndarray) -> dict[str, Any]:
    """Compute exact empirical summary statistics without Gaussian assumptions."""
    arr = np.asarray(values, dtype=np.float64)
    arr = arr[~np.isnan(arr)]
    n = len(arr)
    if n == 0:
        return {"status": "INSUFFICIENT_DATA", "sample_count": 0}

    return {
        "status": "VALID",
        "sample_count": n,
        "mean": round(float(np.mean(arr)), 6),
        "median": round(float(np.median(arr)), 6),
        "std": round(float(np.std(arr)), 6),
        "min": round(float(np.min(arr)), 6),
        "max": round(float(np.max(arr)), 6),
        "p5": round(float(np.percentile(arr, 5)), 6),
        "p25": round(float(np.percentile(arr, 25)), 6),
        "p75": round(float(np.percentile(arr, 75)), 6),
        "p95": round(float(np.percentile(arr, 95)), 6),
        "skewness": round(float(pd.Series(arr).skew()), 4) if n > 2 else 0.0,
        "kurtosis": round(float(pd.Series(arr).kurtosis()), 4) if n > 3 else 0.0,
    }
