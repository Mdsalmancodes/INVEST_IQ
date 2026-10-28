"""
INVEST IQ — Next-Open Execution Sensitivity Experiment
Compares original Market-On-Close (MOC) execution against Next-Open execution.

Execution Models:
1. MOC (Original): Signal at C_t, execute at C_t, hold to C_{t+1}. Return = (C_{t+1} - C_t) / C_t.
2. Next-Open Open-to-Open (OTO): Signal at C_t, execute at O_{t+1}, hold to O_{t+2}. Return = (O_{t+2} - O_{t+1}) / O_{t+1}.
3. Next-Open Entry with Close Exit: Signal at C_t, execute at O_{t+1}, hold to C_{t+1}. Return = (C_{t+1} - O_{t+1}) / O_{t+1}.

Preserves all existing artifacts; writes standalone sensitivity results to data/research/phase18/next_open_sensitivity.json.
"""

import json
import math
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier

from src.infrastructure.ml.features.engineer import FeatureEngineer
from src.application.ml.phase18_architecture import (
    compute_economic_metrics,
    evaluate_architecture_e_policy,
    parameter_grid_search_validation,
)

BASE_DIR = Path(r"c:\md_salman\INVEST_IQ")
DATA_DIR = BASE_DIR / "data" / "research" / "phase18" / "data"
OUTPUT_DIR = BASE_DIR / "data" / "research" / "phase18"

SYMBOLS = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]


def fit_non_negative_platt(p_raw: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    p_clipped = np.clip(p_raw, 1e-6, 1.0 - 1e-6)
    logits = np.log(p_clipped / (1.0 - p_clipped))
    
    best_loss = float("inf")
    best_w, best_b = 1.0, 0.0
    
    for w in np.linspace(0.0, 3.0, 61):
        for b in np.linspace(-2.0, 2.0, 81):
            p_cal = 1.0 / (1.0 + np.exp(-(w * logits + b)))
            p_cal = np.clip(p_cal, 1e-6, 1.0 - 1e-6)
            loss = -float(np.mean(y * np.log(p_cal) + (1.0 - y) * np.log(1.0 - p_cal)))
            if loss < best_loss:
                best_loss = loss
                best_w, best_b = float(w), float(b)
                
    return best_w, best_b


def run_next_open_sensitivity():
    print("=" * 80)
    print("INVEST IQ — NEXT-OPEN EXECUTION SENSITIVITY EXPERIMENT")
    print("=" * 80)

    comparison_results = {}

    for sym in SYMBOLS:
        print(f"\nAnalyzing Asset: {sym}")
        csv_path = DATA_DIR / f"{sym.lower()}_1240_bars.csv"
        df = pd.read_csv(csv_path)
        df["bar_time"] = pd.to_datetime(df["bar_time"])
        df = df.set_index("bar_time").sort_index()

        eng = FeatureEngineer()
        feat = eng.build(df).raw
        X, y = FeatureEngineer.to_classification_dataset(feat, df["close"], horizon_days=1)
        N = len(X)

        # Series extraction
        close_series = df["close"].iloc[:N].to_numpy(dtype=np.float64)
        next_close_series = df["close"].iloc[1 : N + 1].to_numpy(dtype=np.float64)
        open_series = df["open"].iloc[:N].to_numpy(dtype=np.float64)
        next_open_series = df["open"].iloc[1 : N + 1].to_numpy(dtype=np.float64)
        
        # Second next open for Open-to-Open return
        next2_open_series = df["open"].iloc[2 : N + 2].to_numpy(dtype=np.float64) if len(df) >= N + 2 else np.copy(next_open_series)

        # 1. Close-to-Close returns (Original MOC)
        returns_moc = (next_close_series - close_series) / close_series

        # 2. Next-Open to Next2-Open returns (Open-to-Open)
        returns_oto = np.zeros(N, dtype=np.float64)
        for i in range(N - 1):
            returns_oto[i] = (next2_open_series[i] - next_open_series[i]) / next_open_series[i]
        returns_oto[N - 1] = 0.0

        # 3. Next-Open to Next-Close returns (Intraday execution)
        returns_otc = (next_close_series - next_open_series) / next_open_series

        # Causal rolling volatility (using true backward-looking returns up to day t)
        # Note: Corrected to avoid the +1 lookahead slice
        rolling_vol = np.zeros(N, dtype=np.float64)
        for i in range(N):
            st = max(0, i - 20)
            rolling_vol[i] = float(np.std(returns_moc[st : i])) if i > st else 0.015

        # 3 Expanding Walk-Forward Windows (same as Phase 18)
        windows_spec = [
            {"window_id": 1, "train": (0, N - 600), "cal": (N - 600, N - 450), "val": (N - 450, N - 300), "test": (N - 300, N - 200)},
            {"window_id": 2, "train": (0, N - 500), "cal": (N - 500, N - 350), "val": (N - 350, N - 200), "test": (N - 200, N - 100)},
            {"window_id": 3, "train": (0, N - 400), "cal": (N - 400, N - 250), "val": (N - 250, N - 100), "test": (N - 100, N)},
        ]

        oos_pos_e = []
        oos_r_moc = []
        oos_r_oto = []
        oos_r_otc = []
        oos_bh_moc = []
        oos_bh_oto = []

        for win in windows_spec:
            tr_s, tr_e = win["train"]
            cal_s, cal_e = win["cal"]
            val_s, val_e = win["val"]
            tst_s, tst_e = win["test"]
            n_tst = tst_e - tst_s

            X_tr, y_tr = X.iloc[tr_s:tr_e], y.iloc[tr_s:tr_e].to_numpy(dtype=int)
            X_cal, y_cal = X.iloc[cal_s:cal_e], y.iloc[cal_s:cal_e].to_numpy(dtype=int)
            X_val, y_val = X.iloc[val_s:val_e], y.iloc[val_s:val_e].to_numpy(dtype=int)
            X_tst, y_tst = X.iloc[tst_s:tst_e], y.iloc[tst_s:tst_e].to_numpy(dtype=int)

            r_val = returns_moc[val_s:val_e]
            r_tst_moc = returns_moc[tst_s:tst_e]
            r_tst_oto = returns_oto[tst_s:tst_e]
            r_tst_otc = returns_otc[tst_s:tst_e]
            vol_val = rolling_vol[val_s:val_e]
            vol_tst = rolling_vol[tst_s:tst_e]

            base_rate_tr = float(np.mean(y_tr))

            # Fit Base Models
            rf = RandomForestClassifier(n_estimators=300, max_depth=8, min_samples_leaf=2, random_state=42, n_jobs=-1, class_weight="balanced_subsample")
            rf.fit(X_tr, y_tr)

            xgb = XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, eval_metric="logloss", random_state=42, n_jobs=-1)
            xgb.fit(X_tr, y_tr)

            # Platt Calibration
            p_rf_raw_cal = rf.predict_proba(X_cal)[:, 1]
            p_xgb_raw_cal = xgb.predict_proba(X_cal)[:, 1]
            w_rf_nn, b_rf_nn = fit_non_negative_platt(p_rf_raw_cal, y_cal)
            w_xgb_nn, b_xgb_nn = fit_non_negative_platt(p_xgb_raw_cal, y_cal)

            p_rf_cal_val = 1.0 / (1.0 + np.exp(-(w_rf_nn * rf.predict_proba(X_val)[:, 1] + b_rf_nn)))
            p_xgb_cal_val = 1.0 / (1.0 + np.exp(-(w_xgb_nn * xgb.predict_proba(X_val)[:, 1] + b_xgb_nn)))

            p_rf_cal_tst = 1.0 / (1.0 + np.exp(-(w_rf_nn * rf.predict_proba(X_tst)[:, 1] + b_rf_nn)))
            p_xgb_cal_tst = 1.0 / (1.0 + np.exp(-(w_xgb_nn * xgb.predict_proba(X_tst)[:, 1] + b_xgb_nn)))

            # Layer 2 proxy
            r_exp_val = np.array([float(np.mean(returns_moc[max(0, val_s + i - 5) : val_s + i])) if (val_s + i) > 0 else 0.0 for i in range(len(r_val))])
            r_exp_tst = np.array([float(np.mean(returns_moc[max(0, tst_s + i - 5) : tst_s + i])) if (tst_s + i) > 0 else 0.0 for i in range(len(r_tst_moc))])

            grid_search_res = parameter_grid_search_validation(
                p_rf_cal_val, p_xgb_cal_val, base_rate_tr, r_exp_val, vol_val, r_val, delta_th=0.02
            )
            best_params = grid_search_res["best_parameters"]

            vol_cutoff_val = float(np.percentile(vol_val, best_params["vol_percentile"]))
            pos_e, _ = evaluate_architecture_e_policy(
                p_rf_cal_tst, p_xgb_cal_tst, base_rate_tr, r_exp_tst, vol_tst,
                delta_th=0.02,
                disagreement_th=best_params["disagreement_th"],
                min_expected_return=best_params["min_expected_return"],
                vol_cutoff_val=vol_cutoff_val,
            )

            oos_pos_e.extend(pos_e)
            oos_r_moc.extend(r_tst_moc)
            oos_r_oto.extend(r_tst_oto)
            oos_r_otc.extend(r_tst_otc)
            oos_bh_moc.extend(r_tst_moc)
            oos_bh_oto.extend(r_tst_oto)

        pos_e_arr = np.array(oos_pos_e, dtype=np.float64)
        r_moc_arr = np.array(oos_r_moc, dtype=np.float64)
        r_oto_arr = np.array(oos_r_oto, dtype=np.float64)
        r_otc_arr = np.array(oos_r_otc, dtype=np.float64)
        bh_pos = np.ones(len(pos_e_arr), dtype=np.float64)

        # Economic evaluations
        eval_moc_10 = compute_economic_metrics(pos_e_arr, r_moc_arr, [10.0])["cost_scenarios"]["10bps"]
        eval_oto_10 = compute_economic_metrics(pos_e_arr, r_oto_arr, [10.0])["cost_scenarios"]["10bps"]
        eval_otc_10 = compute_economic_metrics(pos_e_arr, r_otc_arr, [10.0])["cost_scenarios"]["10bps"]

        eval_bh_moc = compute_economic_metrics(bh_pos, r_moc_arr, [10.0])["cost_scenarios"]["10bps"]
        eval_bh_oto = compute_economic_metrics(bh_pos, r_oto_arr, [10.0])["cost_scenarios"]["10bps"]

        comparison_results[sym] = {
            "symbol": sym,
            "exposure_pct": float(np.mean(pos_e_arr != 0.0) * 100.0),
            "trade_count": int(np.sum(np.abs(np.diff(pos_e_arr, prepend=0.0)) > 0.5)),
            "MOC_execution": {
                "strategy_net_return_10bps": eval_moc_10["cum_return_pct"],
                "strategy_sharpe": eval_moc_10["sharpe_ratio"],
                "strategy_max_dd": eval_moc_10["max_drawdown_pct"],
                "benchmark_return": eval_bh_moc["cum_return_pct"],
                "benchmark_max_dd": eval_bh_moc["max_drawdown_pct"],
            },
            "Next_Open_Open_to_Open": {
                "strategy_net_return_10bps": eval_oto_10["cum_return_pct"],
                "strategy_sharpe": eval_oto_10["sharpe_ratio"],
                "strategy_max_dd": eval_oto_10["max_drawdown_pct"],
                "benchmark_return": eval_bh_oto["cum_return_pct"],
                "benchmark_max_dd": eval_bh_oto["max_drawdown_pct"],
            },
            "Next_Open_Open_to_Close": {
                "strategy_net_return_10bps": eval_otc_10["cum_return_pct"],
                "strategy_sharpe": eval_otc_10["sharpe_ratio"],
                "strategy_max_dd": eval_otc_10["max_drawdown_pct"],
            },
        }

    output_path = OUTPUT_DIR / "next_open_sensitivity_results.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(comparison_results, f, indent=2)
    print(f"\n[Sensitivity Results Persisted] {output_path}")

    return comparison_results


if __name__ == "__main__":
    run_next_open_sensitivity()
