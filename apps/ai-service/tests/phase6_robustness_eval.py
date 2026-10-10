"""
Phase 6 Robustness Validation:
Multi-Window Walk-Forward Evaluation across 3 Historical Regimes
"""

from __future__ import annotations

import json
import time
import warnings
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.infrastructure.ml.models.arima_model import ArimaModel
from src.infrastructure.ml.models.lstm_model import LstmModel
from src.infrastructure.ml.models.prophet_model import ProphetModel


def calc_metrics(actual: np.ndarray, pred: np.ndarray, prev: np.ndarray) -> dict[str, Any]:
    mask = ~np.isnan(actual) & ~np.isnan(pred) & ~np.isnan(prev)
    act = actual[mask]
    pr = pred[mask]
    pv = prev[mask]
    n = len(act)
    if n == 0:
        return {}

    err = pr - act
    abs_err = np.abs(err)
    sq_err = err ** 2
    pct_err = np.abs(err / act) * 100.0

    mae = float(np.mean(abs_err))
    rmse = float(np.sqrt(np.mean(sq_err)))
    mape = float(np.mean(pct_err))

    pred_ret = (pr - pv) / pv * 100.0
    act_ret = (act - pv) / pv * 100.0

    dir_acc = float(np.mean(np.sign(pred_ret) == np.sign(act_ret)) * 100.0)
    mean_ret = float(np.mean(pred_ret))
    med_ret = float(np.median(pred_ret))
    std_ret = float(np.std(pred_ret))
    max_pos = float(np.max(pred_ret))
    max_neg = float(np.min(pred_ret))
    above_5 = int(np.sum(pred_ret > 5.0))
    below_neg5 = int(np.sum(pred_ret < -5.0))

    return {
        "n": n,
        "mae": mae,
        "rmse": rmse,
        "mape": mape,
        "dir_acc": dir_acc,
        "mean_ret": mean_ret,
        "med_ret": med_ret,
        "std_ret": std_ret,
        "max_pos": max_pos,
        "max_neg": max_neg,
        "above_5": above_5,
        "below_neg5": below_neg5,
    }


def run_window(start_idx: int, end_idx: int, dates: np.ndarray, prices: np.ndarray, window_name: str) -> list[dict[str, Any]]:
    print(f"\n--- Running Walk-Forward: {window_name} (Indices {start_idx}..{end_idx}) ---")
    print(f"Date range: {dates[start_idx]} -> {dates[end_idx]}")
    print(f"Start price: {prices[start_idx]:.2f}, End price: {prices[end_idx]:.2f}")

    w_records = []
    t_start = time.time()
    n_steps = end_idx - start_idx + 1

    w_arima_renorm = 0.14 / (0.14 + 0.20)
    w_lstm_renorm = 0.20 / (0.14 + 0.20)

    w_de_arima = 0.14 / 0.48
    w_de_lstm = 0.20 / 0.48
    w_de_pr = 0.14 / 0.48

    for step_num, i in enumerate(range(start_idx, end_idx + 1)):
        test_date = str(dates[i])
        prev_p = float(prices[i - 1])
        act_1d = float(prices[i])
        train_start = max(0, i - 300)
        h_dates = dates[train_start:i]
        h_prices = prices[train_start:i]

        # 1. ARIMA
        arima = ArimaModel()
        arima.train(h_prices)
        arima_preds = arima.predict_next(steps_ahead=1)
        arima_1d = float(arima_preds[0])

        # 2. Return-based LSTM
        lstm = LstmModel()
        lstm.train(h_prices)
        lstm_preds = lstm.predict_next(h_prices[-60:], steps_ahead=1)
        lstm_1d = float(lstm_preds[0])

        # 3. Prophet
        prophet = ProphetModel()
        prophet.train(h_dates, h_prices)

        future = prophet._fitted_model.make_future_dataframe(periods=1, freq="D", include_history=True)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fc = prophet._fitted_model.predict(future)

        # In-sample value at t_prev (last row of history) and 1-step ahead
        yhat_last_history = float(fc.iloc[-2]["yhat"])
        prophet_raw_1d = float(fc.iloc[-1]["yhat"])
        prophet_anch_1d = prev_p + (prophet_raw_1d - yhat_last_history)

        # Ensembles
        ens2_renorm = w_arima_renorm * arima_1d + w_lstm_renorm * lstm_1d
        ens3_equal = (arima_1d + lstm_1d + prophet_anch_1d) / 3.0
        ens3_de = w_de_arima * arima_1d + w_de_lstm * lstm_1d + w_de_pr * prophet_anch_1d

        w_records.append({
            "step": step_num + 1,
            "date": test_date,
            "prev_close": prev_p,
            "actual_1d": act_1d,
            "naive_1d": prev_p,
            "arima_1d": arima_1d,
            "lstm_1d": lstm_1d,
            "prophet_raw_1d": prophet_raw_1d,
            "prophet_anch_1d": prophet_anch_1d,
            "ens2_renorm_1d": ens2_renorm,
            "ens3_equal_1d": ens3_equal,
            "ens3_de_1d": ens3_de,
        })

        if (step_num + 1) % 20 == 0 or (step_num + 1) == n_steps:
            elapsed = time.time() - t_start
            print(f"[{window_name}] Completed {step_num+1}/{n_steps} steps ({elapsed:.1f}s)")

    return w_records


def main():
    print("=" * 90)
    print("PHASE 6: MULTI-WINDOW ROBUSTNESS EVALUATION (3 HISTORICAL MARKET REGIMES)")
    print("=" * 90)

    csv_path = Path("/app/data/reliance_bars.csv")
    df = pd.read_csv(csv_path, header=None, names=["bar_time", "close"]).dropna()
    df["bar_time"] = pd.to_datetime(df["bar_time"])
    df = df.sort_values("bar_time").reset_index(drop=True)

    prices = df["close"].to_numpy(dtype=np.float64)
    dates = df["bar_time"].to_numpy()
    total_bars = len(prices)

    # Window definitions (each exactly 60 trading days)
    # Window 1: 379 to 438 (2026-07-09 to 2026-09-30) -> Sharp decline regime
    # Window 2: 319 to 378 (2026-04-13 to 2026-07-08) -> Consolidation / moderate trend
    # Window 3: 259 to 318 (2026-01-13 to 2026-04-12) -> Earlier regime
    w1_start, w1_end = total_bars - 60, total_bars - 1
    w2_start, w2_end = total_bars - 120, total_bars - 61
    w3_start, w3_end = total_bars - 180, total_bars - 121

    # Check if Window 1 already exists in phase4_evaluation_results.json
    w1_file = Path("/app/data/phase4_evaluation_results.json")
    if w1_file.exists():
        print("Loading Window 1 from cached Phase 4 results...")
        with open(w1_file) as f:
            w1_cached = json.load(f)
        w1_records = []
        w_arima_renorm = 0.14 / (0.14 + 0.20)
        w_lstm_renorm = 0.20 / (0.14 + 0.20)
        w_de_arima = 0.14 / 0.48
        w_de_lstm = 0.20 / 0.48
        w_de_pr = 0.14 / 0.48

        for r in w1_cached:
            ar = r["arima_1d"]
            ls = r["lstm_1d"]
            pr = r["prophet_anch_1d"]
            w1_records.append({
                "step": r["step"],
                "date": r["date"],
                "prev_close": r["prev_close"],
                "actual_1d": r["actual_1d"],
                "naive_1d": r["naive_1d"],
                "arima_1d": ar,
                "lstm_1d": ls,
                "prophet_raw_1d": r["prophet_raw_1d"],
                "prophet_anch_1d": pr,
                "ens2_renorm_1d": w_arima_renorm * ar + w_lstm_renorm * ls,
                "ens3_equal_1d": (ar + ls + pr) / 3.0,
                "ens3_de_1d": w_de_arima * ar + w_de_lstm * ls + w_de_pr * pr,
            })
    else:
        w1_records = run_window(w1_start, w1_end, dates, prices, "Window 1 (Jul-Sep 2026)")

    # Run Window 2
    w2_records = run_window(w2_start, w2_end, dates, prices, "Window 2 (Apr-Jul 2026)")

    # Run Window 3
    w3_records = run_window(w3_start, w3_end, dates, prices, "Window 3 (Jan-Apr 2026)")

    all_windows = {
        "Window 1: Jul-Sep 2026 (Bearish/Decline)": w1_records,
        "Window 2: Apr-Jul 2026 (Consolidation/Recovery)": w2_records,
        "Window 3: Jan-Apr 2026 (Early Regime)": w3_records,
    }

    out_all_path = Path("/app/data/phase6_multi_window_results.json")
    with open(out_all_path, "w") as f:
        json.dump(all_windows, f, indent=2)

    print(f"\nAll 3 windows complete! Saved to {out_all_path}")


if __name__ == "__main__":
    main()
