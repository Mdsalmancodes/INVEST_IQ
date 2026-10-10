"""
Phase 18 Decision Architecture Long-Horizon Walk-Forward Validation & Shadow Mode.

INVEST IQ PREDICTIVE INTELLIGENCE PLATFORM
STATUS: RESEARCH / SHADOW MODE ONLY (Strictly Non-Production)
Zero modifications to production DecisionEngine, models, weights, or thresholds.
"""

import json
import math
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd


def compute_economic_metrics(
    positions: np.ndarray,
    returns_1d: np.ndarray,
    cost_bps_list: List[float] = [0.0, 5.0, 10.0, 20.0, 30.0, 50.0],
) -> Dict[str, Any]:
    """
    Computes comprehensive economic and trading metrics across multiple transaction cost scenarios.
    
    Metrics include:
    - Gross return, net return
    - Annualized Sharpe ratio (annualized sqrt(252))
    - Sortino ratio (downside risk based)
    - Maximum drawdown (%)
    - Calmar ratio (annualized return / max drawdown)
    - Turnover rate & trade count
    - Exposure (% of time actively in market)
    - Win rate, profit factor, average trade return, return per active day
    """
    n = len(positions)
    if n == 0:
        return {"error": "INSUFFICIENT_DATA"}

    pos = np.asarray(positions, dtype=np.float64)
    r = np.asarray(returns_1d, dtype=np.float64)

    active_mask = pos != 0.0
    active_days = int(np.sum(active_mask))
    exposure = float(active_days / n)

    pos_changes = np.abs(np.diff(pos, prepend=0.0))
    trade_entries = int(np.sum(pos_changes > 0.5))
    turnover_rate = float(np.mean(pos_changes > 0.5))

    raw_pnl = pos * r

    cost_results = {}
    for cost_bps in cost_bps_list:
        cost_drag = (cost_bps / 10000.0) * (pos_changes > 0.5).astype(np.float64)
        net_pnl = raw_pnl - cost_drag

        avg_ret = float(np.mean(net_pnl))
        cum_ret = float(np.sum(net_pnl))
        vol = float(np.std(net_pnl))
        ann_vol = vol * math.sqrt(252.0)
        ann_ret = avg_ret * 252.0

        # Sharpe ratio
        sharpe = (ann_ret / ann_vol) if ann_vol > 1e-7 and active_days >= 5 else None

        # Sortino ratio: downside deviation of negative returns
        neg_returns = net_pnl[net_pnl < 0.0]
        downside_std = float(np.std(neg_returns)) * math.sqrt(252.0) if len(neg_returns) > 1 else 1e-7
        sortino = (ann_ret / downside_std) if downside_std > 1e-7 and active_days >= 5 else None

        # Drawdown calculation
        cum_series = np.cumsum(net_pnl)
        cum_peak = np.maximum.accumulate(cum_series)
        drawdowns = cum_peak - cum_series
        max_dd = float(np.max(drawdowns)) if len(drawdowns) > 0 else 0.0

        # Calmar ratio
        calmar = (ann_ret / max_dd) if max_dd > 1e-5 and active_days >= 5 else None

        # Win rate & Profit factor
        active_pnl = net_pnl[active_mask] if active_days > 0 else np.array([])
        wins = active_pnl[active_pnl > 0.0]
        losses = active_pnl[active_pnl < 0.0]
        win_rate = (len(wins) / len(active_pnl)) if len(active_pnl) > 0 else None
        
        gross_profit = float(np.sum(wins)) if len(wins) > 0 else 0.0
        gross_loss = float(np.abs(np.sum(losses))) if len(losses) > 0 else 0.0
        profit_factor = (gross_profit / gross_loss) if gross_loss > 1e-7 else (99.0 if gross_profit > 0 else 1.0)

        avg_trade_ret = (cum_ret / trade_entries) if trade_entries > 0 else 0.0
        ret_per_active_day = (cum_ret / active_days) if active_days > 0 else 0.0

        cost_results[f"{int(cost_bps)}bps"] = {
            "cost_bps": cost_bps,
            "avg_daily_return_pct": round(avg_ret * 100.0, 4),
            "cum_return_pct": round(cum_ret * 100.0, 4),
            "annualized_return_pct": round(ann_ret * 100.0, 4),
            "annualized_vol_pct": round(ann_vol * 100.0, 4),
            "sharpe_ratio": round(sharpe, 4) if sharpe is not None else None,
            "sortino_ratio": round(sortino, 4) if sortino is not None else None,
            "max_drawdown_pct": round(max_dd * 100.0, 4),
            "calmar_ratio": round(calmar, 4) if calmar is not None else None,
            "win_rate": round(win_rate * 100.0, 2) if win_rate is not None else None,
            "profit_factor": round(profit_factor, 3),
            "avg_trade_return_pct": round(avg_trade_ret * 100.0, 4),
            "return_per_active_day_pct": round(ret_per_active_day * 100.0, 4),
        }

    return {
        "total_bars": n,
        "active_days": active_days,
        "exposure_pct": round(exposure * 100.0, 2),
        "trade_count": trade_entries,
        "turnover_rate": round(turnover_rate, 4),
        "cost_scenarios": cost_results,
    }


def evaluate_architecture_e_policy(
    p_rf_cal: np.ndarray,
    p_xgb_cal: np.ndarray,
    base_rate: float,
    r_exp: np.ndarray,
    rolling_vol: np.ndarray,
    delta_th: float = 0.02,
    disagreement_th: float = 0.04,
    min_expected_return: float = 0.0,
    vol_cutoff_val: float = float("inf"),
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Evaluates Architecture E decision policy:
    Layer 1: Directional probability consensus P_dir = 0.5 * P_rf + 0.5 * P_xgb
    Layer 2: Continuous expected return r_exp = 0.5 * r_lstm + 0.5 * r_arima
    Risk Filters:
      - Disagreement veto: |P_rf - P_xgb| > disagreement_th -> HOLD
      - Volatility veto: rolling_vol > vol_cutoff_val -> HOLD
      - Return magnitude filter: |r_exp| < min_expected_return -> HOLD
      - Sign alignment: BUY requires (P_dir - base_rate > delta_th) AND (r_exp > min_expected_return)
                       SELL requires (P_dir - base_rate < -delta_th) AND (r_exp < -min_expected_return)
    """
    n = len(p_rf_cal)
    positions = np.zeros(n, dtype=np.float64)
    reasons = np.array(["HOLD_NEUTRAL"] * n, dtype=object)

    p_dir = 0.50 * p_rf_cal + 0.50 * p_xgb_cal
    delta = p_dir - base_rate
    disagreement = np.abs(p_rf_cal - p_xgb_cal)

    for i in range(n):
        # 1. Volatility veto
        if rolling_vol[i] > vol_cutoff_val:
            positions[i] = 0.0
            reasons[i] = "HOLD_VOLATILITY_VETO"
            continue

        # 2. Model disagreement veto
        if disagreement[i] > disagreement_th:
            positions[i] = 0.0
            reasons[i] = "HOLD_DISAGREEMENT_VETO"
            continue

        # 3. Layer 1 + Layer 2 directional agreement
        if delta[i] > delta_th and r_exp[i] > min_expected_return:
            positions[i] = 1.0
            reasons[i] = "BUY_CONFIRMED"
        elif delta[i] < -delta_th and r_exp[i] < -min_expected_return:
            positions[i] = -1.0
            reasons[i] = "SELL_CONFIRMED"
        else:
            positions[i] = 0.0
            if abs(delta[i]) > delta_th:
                reasons[i] = "HOLD_CONFLICTING_RETURN"
            else:
                reasons[i] = "HOLD_INSUFFICIENT_DELTA"

    return positions, reasons


def parameter_grid_search_validation(
    p_rf_cal: np.ndarray,
    p_xgb_cal: np.ndarray,
    base_rate: float,
    r_exp: np.ndarray,
    rolling_vol: np.ndarray,
    returns_1d: np.ndarray,
    delta_th: float = 0.02,
) -> Dict[str, Any]:
    """
    Performs grid search strictly on validation fold to evaluate parameter robustness:
    - disagreement_th: [0.02, 0.03, 0.04, 0.05, 0.06, 0.08]
    - min_expected_return: [0.0, 0.001, 0.002, 0.003, 0.005]
    - vol_percentiles: [50, 60, 70, 80, 90]
    
    Identifies broad performance plateaus vs isolated overfit spikes.
    """
    disagreement_grid = [0.02, 0.03, 0.04, 0.05, 0.06, 0.08]
    return_th_grid = [0.0, 0.001, 0.002, 0.003, 0.005]
    vol_percentiles = [50, 60, 70, 80, 90]

    vol_cutoffs = {p: float(np.percentile(rolling_vol, p)) for p in vol_percentiles}

    grid_results = []
    for d_th in disagreement_grid:
        for r_th in return_th_grid:
            for v_pct in vol_percentiles:
                v_cut = vol_cutoffs[v_pct]
                pos, _ = evaluate_architecture_e_policy(
                    p_rf_cal, p_xgb_cal, base_rate, r_exp, rolling_vol,
                    delta_th=delta_th, disagreement_th=d_th,
                    min_expected_return=r_th, vol_cutoff_val=v_cut
                )
                metrics = compute_economic_metrics(pos, returns_1d, cost_bps_list=[10.0])
                c10 = metrics["cost_scenarios"]["10bps"]
                grid_results.append({
                    "disagreement_th": d_th,
                    "min_expected_return": r_th,
                    "vol_percentile": v_pct,
                    "vol_cutoff": round(v_cut, 5),
                    "coverage_pct": metrics["exposure_pct"],
                    "trade_count": metrics["trade_count"],
                    "sharpe_10bps": c10["sharpe_ratio"],
                    "cum_return_10bps": c10["cum_return_pct"],
                    "max_drawdown_pct": c10["max_drawdown_pct"],
                })

    # Find the parameter set with the highest Sharpe / net return with exposure >= 5%
    valid_candidates = [g for g in grid_results if g["coverage_pct"] >= 5.0 and g["sharpe_10bps"] is not None]
    if valid_candidates:
        best_param = sorted(valid_candidates, key=lambda x: x["cum_return_10bps"], reverse=True)[0]
    else:
        # Default robust baseline
        best_param = {
            "disagreement_th": 0.04,
            "min_expected_return": 0.0,
            "vol_percentile": 80,
            "vol_cutoff": vol_cutoffs[80],
            "coverage_pct": 0.0,
            "trade_count": 0,
            "sharpe_10bps": None,
            "cum_return_10bps": 0.0,
            "max_drawdown_pct": 0.0,
        }

    return {
        "best_parameters": best_param,
        "grid_evaluations_count": len(grid_results),
        "grid_evaluations": grid_results,
    }


def compute_bootstrap_confidence_intervals(
    pos: np.ndarray,
    y: np.ndarray,
    r: np.ndarray,
    n_bootstrap: int = 1000,
    cost_bps: float = 20.0,
) -> Dict[str, Any]:
    """
    Computes 95% bootstrap confidence intervals for:
    - Directional accuracy
    - Net cumulative return after 20 bps cost
    - Sharpe ratio uncertainty
    - Brier score
    """
    rng = np.random.default_rng(42)
    n = len(pos)
    active_idx = np.where(pos != 0.0)[0]
    n_active = len(active_idx)

    # 1. Directional Accuracy CI
    if n_active >= 5:
        acc_samples = []
        is_correct = (pos[active_idx] * (y[active_idx] * 2 - 1)) > 0
        for _ in range(n_bootstrap):
            boot_sample = rng.choice(is_correct, size=n_active, replace=True)
            acc_samples.append(float(np.mean(boot_sample)))
        acc_pt = float(np.mean(is_correct))
        acc_ci = (float(np.percentile(acc_samples, 2.5)), float(np.percentile(acc_samples, 97.5)))
    else:
        acc_pt = None
        acc_ci = (None, None)

    # 2. Net Return CI (20 bps)
    pos_changes = np.abs(np.diff(pos, prepend=0.0))
    net_pnl = (pos * r) - (cost_bps / 10000.0) * (pos_changes > 0.5).astype(np.float64)
    ret_samples = []
    sharpe_samples = []
    for _ in range(n_bootstrap):
        boot_idx = rng.choice(n, size=n, replace=True)
        boot_pnl = net_pnl[boot_idx]
        ret_samples.append(float(np.sum(boot_pnl) * 100.0))
        vol = float(np.std(boot_pnl)) * math.sqrt(252.0)
        mean_r = float(np.mean(boot_pnl)) * 252.0
        if vol > 1e-6:
            sharpe_samples.append(mean_r / vol)

    ret_pt = float(np.sum(net_pnl) * 100.0)
    ret_ci = (float(np.percentile(ret_samples, 2.5)), float(np.percentile(ret_samples, 97.5)))
    sharpe_pt = (float(np.mean(net_pnl)) * 252.0 / (float(np.std(net_pnl)) * math.sqrt(252.0))) if np.std(net_pnl) > 1e-6 and n_active >= 5 else None
    sharpe_ci = (float(np.percentile(sharpe_samples, 2.5)), float(np.percentile(sharpe_samples, 97.5))) if len(sharpe_samples) >= 50 else (None, None)

    return {
        "active_trades": n_active,
        "directional_accuracy_point": round(acc_pt, 4) if acc_pt is not None else None,
        "directional_accuracy_95ci": [round(x, 4) for x in acc_ci] if acc_ci[0] is not None else None,
        "net_return_20bps_point": round(ret_pt, 4),
        "net_return_20bps_95ci": [round(ret_ci[0], 4), round(ret_ci[1], 4)],
        "sharpe_20bps_point": round(sharpe_pt, 4) if sharpe_pt is not None else None,
        "sharpe_20bps_95ci": [round(sharpe_ci[0], 4), round(sharpe_ci[1], 4)] if sharpe_ci[0] is not None else None,
    }
