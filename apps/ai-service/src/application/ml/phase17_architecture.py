"""
Phase 17 — Decision Architecture Redesign & Independent Walk-Forward Validation.

INVEST IQ PREDICTIVE INTELLIGENCE PLATFORM
STATUS: RESEARCH / AUDIT ONLY (Strictly Non-Production)
"""

import math
from typing import Any
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.metrics import (
    brier_score_loss,
    log_loss,
    accuracy_score,
    roc_auc_score,
    precision_recall_curve,
    auc,
    balanced_accuracy_score,
)

from src.application.ml.phase16a_investigation import (
    compute_ece,
    compute_reliability_curve,
    compute_binary_entropy,
    compute_sharpness_metrics,
    compute_discrimination_metrics,
    compute_calibration_metrics,
)
from src.application.ml.phase16b_research import (
    fit_non_negative_platt,
    compute_empirical_distribution_summary,
)


def compute_causal_regimes(
    prices: np.ndarray, window: int = 20
) -> tuple[np.ndarray, np.ndarray]:
    """
    Compute causal market regime classifications from backward-looking price history.

    Directional Regime:
        - Bullish: 20-day return > +2.0%
        - Bearish: 20-day return < -2.0%
        - Sideways: -2.0% <= 20-day return <= +2.0%

    Volatility Regime:
        - High Vol: 20-day rolling std(returns) > median(rolling std)
        - Low Vol: 20-day rolling std(returns) <= median(rolling std)
    """
    n = len(prices)
    dir_regimes = np.array(["Sideways"] * n, dtype=object)
    vol_regimes = np.array(["LowVol"] * n, dtype=object)

    returns = np.zeros(n, dtype=np.float64)
    returns[1:] = (prices[1:] - prices[:-1]) / prices[:-1]

    rolling_vols = np.zeros(n, dtype=np.float64)
    for i in range(window, n):
        past_ret_20d = (prices[i] - prices[i - window]) / prices[i - window]
        if past_ret_20d > 0.02:
            dir_regimes[i] = "Bullish"
        elif past_ret_20d < -0.02:
            dir_regimes[i] = "Bearish"
        else:
            dir_regimes[i] = "Sideways"

        rolling_vols[i] = float(np.std(returns[i - window : i]))

    med_vol = float(np.median(rolling_vols[window:])) if n > window else 0.01
    for i in range(window, n):
        vol_regimes[i] = "HighVol" if rolling_vols[i] > med_vol else "LowVol"

    return dir_regimes, vol_regimes


def evaluate_decision_policy_with_costs(
    positions: np.ndarray,
    targets: np.ndarray,
    realized_returns_1d: np.ndarray,
    cost_bps_list: list[float] = [0.0, 10.0, 20.0, 30.0],
) -> dict[str, Any]:
    """
    Simulate decision execution policy accounting for trade turnover and transaction costs.
    Positions: +1 (BUY), -1 (SELL), 0 (HOLD).
    """
    pos = np.asarray(positions, dtype=np.float64)
    y = np.asarray(targets, dtype=int)
    r = np.asarray(realized_returns_1d, dtype=np.float64)
    n = len(pos)
    if n == 0:
        return {"total_samples": 0, "coverage": 0.0}

    buy_mask = pos > 0.5
    sell_mask = pos < -0.5
    hold_mask = np.abs(pos) <= 0.5

    buy_count = int(np.sum(buy_mask))
    sell_count = int(np.sum(sell_mask))
    hold_count = int(np.sum(hold_mask))
    active_count = buy_count + sell_count

    coverage = active_count / n
    buy_correct = int(np.sum((y == 1) & buy_mask))
    sell_correct = int(np.sum((y == 0) & sell_mask))

    buy_precision = (buy_correct / buy_count) if buy_count > 0 else None
    sell_precision = (sell_correct / sell_count) if sell_count > 0 else None
    active_accuracy = (
        ((buy_correct + sell_correct) / active_count) if active_count > 0 else None
    )

    # Turnover: frequency of changing positions
    pos_changes = np.abs(np.diff(pos, prepend=0.0))
    turnover_rate = float(np.mean(pos_changes > 0.5))

    # Evaluate across cost scenarios
    raw_pnl = pos * r
    cost_results = {}
    for cost_bps in cost_bps_list:
        cost_drag = (cost_bps / 10000.0) * (pos_changes > 0.5).astype(np.float64)
        net_pnl = raw_pnl - cost_drag
        avg_ret = float(np.mean(net_pnl))
        cum_ret = float(np.sum(net_pnl))
        vol = float(np.std(net_pnl))
        ann_vol = vol * math.sqrt(252.0)
        sharpe = (avg_ret / vol * math.sqrt(252.0)) if vol > 1e-8 and active_count >= 5 else None

        # Drawdown
        cum_series = np.cumsum(net_pnl)
        cum_peak = np.maximum.accumulate(cum_series)
        max_dd = float(np.max(cum_peak - cum_series)) if len(cum_series) > 0 else 0.0

        cost_results[f"{int(cost_bps)}bps"] = {
            "cost_bps": cost_bps,
            "avg_return_pct": round(avg_ret * 100.0, 4),
            "cum_return_pct": round(cum_ret * 100.0, 4),
            "ann_vol_pct": round(ann_vol * 100.0, 4),
            "sharpe_ratio": round(sharpe, 4) if sharpe is not None else None,
            "max_drawdown_pct": round(max_dd * 100.0, 4),
        }

    return {
        "total_samples": n,
        "active_trades": active_count,
        "coverage": round(coverage, 4),
        "buy_count": buy_count,
        "sell_count": sell_count,
        "hold_count": hold_count,
        "turnover_rate": round(turnover_rate, 4),
        "active_accuracy": round(active_accuracy, 4) if active_accuracy is not None else None,
        "buy_precision": round(buy_precision, 4) if buy_precision is not None else None,
        "sell_precision": round(sell_precision, 4) if sell_precision is not None else None,
        "cost_scenarios": cost_results,
    }


def compute_bootstrap_ci(
    values_a: np.ndarray,
    values_b: np.ndarray | None = None,
    metric_fn: Any = np.mean,
    n_bootstrap: int = 1000,
    ci_level: float = 0.95,
    random_seed: int = 42,
) -> tuple[float, float, float]:
    """
    Compute bootstrap confidence interval for a metric or metric difference.
    Returns (point_estimate, ci_lower, ci_upper).
    """
    rng = np.random.default_rng(random_seed)
    n = len(values_a)
    if n < 5:
        pt = float(metric_fn(values_a)) if values_b is None else float(metric_fn(values_a) - metric_fn(values_b))
        return pt, pt, pt

    boot_stats = []
    for _ in range(n_bootstrap):
        idx = rng.choice(n, size=n, replace=True)
        if values_b is None:
            stat = float(metric_fn(values_a[idx]))
        else:
            stat = float(metric_fn(values_a[idx]) - metric_fn(values_b[idx]))
        boot_stats.append(stat)

    alpha = (1.0 - ci_level) / 2.0
    lower = float(np.percentile(boot_stats, alpha * 100.0))
    upper = float(np.percentile(boot_stats, (1.0 - alpha) * 100.0))

    if values_b is None:
        pt_est = float(metric_fn(values_a))
    else:
        pt_est = float(metric_fn(values_a) - metric_fn(values_b))

    return round(pt_est, 6), round(lower, 6), round(upper, 6)
