"""
Phase 4 Controlled Evaluation:
Short-Term Forecasting Architecture & Prophet Anchoring Experiment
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


def compute_metrics(
    actual: np.ndarray,
    predicted: np.ndarray,
    prev_actual: np.ndarray,
) -> dict[str, Any]:
    errors = predicted - actual
    abs_errors = np.abs(errors)
    sq_errors = errors ** 2
    pct_errors = np.abs(errors / actual) * 100.0

    mae = float(np.mean(abs_errors))
    rmse = float(np.sqrt(np.mean(sq_errors)))
    mape = float(np.mean(pct_errors))

    pred_returns = (predicted - prev_actual) / prev_actual
    actual_returns = (actual - prev_actual) / prev_actual

    pred_dir = np.sign(pred_returns)
    actual_dir = np.sign(actual_returns)
    directional_accuracy = float(np.mean(pred_dir == actual_dir) * 100.0)

    max_pos_return = float(np.max(pred_returns) * 100.0)
    max_neg_return = float(np.min(pred_returns) * 100.0)

    count_above_5 = int(np.sum(pred_returns > 0.05))
    count_below_neg5 = int(np.sum(pred_returns < -0.05))

    return {
        "mae": mae,
        "rmse": rmse,
        "mape": mape,
        "directional_accuracy_pct": directional_accuracy,
        "mean_predicted_return_pct": float(np.mean(pred_returns) * 100.0),
        "median_predicted_return_pct": float(np.median(pred_returns) * 100.0),
        "std_predicted_return_pct": float(np.std(pred_returns) * 100.0),
        "max_positive_predicted_return_pct": max_pos_return,
        "max_negative_predicted_return_pct": max_neg_return,
        "count_pred_above_5pct": count_above_5,
        "count_pred_below_neg5pct": count_below_neg5,
        "total_evaluations": len(actual),
    }


def main():
    print("=" * 80)
    print("PHASE 4: CONTROLLED EVALUATION OF SHORT-TERM FORECASTING ARCHITECTURE")
    print("=" * 80)

    # 1. Load historical bars
    csv_path = Path("/app/data/reliance_bars.csv")
    df = pd.read_csv(csv_path, header=None, names=["bar_time", "close"]).dropna()
    df["bar_time"] = pd.to_datetime(df["bar_time"])
    df = df.sort_values("bar_time").reset_index(drop=True)

    prices = df["close"].to_numpy(dtype=np.float64)
    dates = df["bar_time"].to_numpy()
    total_bars = len(prices)

    # Load 1-day step details from previous walk-forward
    with open("/app/data/backtest_comparison.json") as f:
        comp_data = json.load(f)
    step_details = comp_data["step_details"]

    N_EVAL = 60
    start_eval_idx = total_bars - N_EVAL
    print(f"Dataset total bars: {total_bars}")
    print(f"Evaluation window : {N_EVAL} trading days ({dates[start_eval_idx]} -> {dates[-1]})")

    # Arrays for 1-day comparison
    actual_1d = np.array([s["actual_close"] for s in step_details])
    prev_1d = np.array([s["prev_close"] for s in step_details])
    naive_1d = np.array([s["naive_pred"] for s in step_details])
    arima_1d = np.array([s["arima_pred"] for s in step_details])
    lstm_1d = np.array([s["new_lstm_pred"] for s in step_details])
    prophet_raw_1d = np.array([s["prophet_pred"] for s in step_details])

    # Ensembles for Phase 4A
    # E. Equal-weight ensemble
    ens_equal_1d = 0.50 * arima_1d + 0.50 * lstm_1d

    # F. Renormalized production weights (ARIMA=0.14, LSTM=0.20 -> 0.14/0.34 and 0.20/0.34)
    w_arima_renorm = 0.14 / (0.14 + 0.20)
    w_lstm_renorm = 0.20 / (0.14 + 0.20)
    ens_renorm_1d = w_arima_renorm * arima_1d + w_lstm_renorm * lstm_1d

    # Confidence-adjusted weights (ARIMA conf=0.65, LSTM conf=0.70)
    w_arima_conf = (0.14 * 0.65) / (0.14 * 0.65 + 0.20 * 0.70)
    w_lstm_conf = (0.20 * 0.70) / (0.14 * 0.65 + 0.20 * 0.70)
    ens_conf_1d = w_arima_conf * arima_1d + w_lstm_conf * lstm_1d

    # =========================================================================
    # PHASE 4B & 4C: Multi-horizon walk-forward and Prophet Anchoring
    # =========================================================================
    print("\nRunning multi-horizon (1d, 7d, 30d) and Anchored Prophet evaluation...")
    t0 = time.time()

    records_horizon = []

    for step, i in enumerate(range(start_eval_idx, total_bars)):
        test_date = str(dates[i])
        prev_p = float(prices[i - 1])
        train_start = max(0, i - 300)
        h_dates = dates[train_start:i]
        h_prices = prices[train_start:i]

        # 1. Fit ARIMA
        arima = ArimaModel()
        arima.train(h_prices)
        arima_multi = arima.predict_next(steps_ahead=30)

        # 2. Fit Return-based LSTM
        lstm = LstmModel()
        lstm.train(h_prices)
        lstm_multi = lstm.predict_next(h_prices[-60:], steps_ahead=30)

        # 3. Fit Prophet
        prophet = ProphetModel()
        prophet.train(h_dates, h_prices)

        # Evaluate Prophet future curve
        # Fitted model make_future_dataframe include_history=True
        future = prophet._fitted_model.make_future_dataframe(periods=30, freq="D", include_history=True)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fc = prophet._fitted_model.predict(future)

        # Last historical row
        yhat_last_history = float(fc.iloc[-31]["yhat"])
        prophet_raw_1 = float(fc.iloc[-30]["yhat"])
        prophet_raw_7 = float(fc.iloc[-24]["yhat"])
        prophet_raw_30 = float(fc.iloc[-1]["yhat"])

        # Anchored Prophet: P_anchored(t+k) = P_prev + (yhat(t+k) - yhat_last_history)
        prophet_anch_1 = prev_p + (prophet_raw_1 - yhat_last_history)
        prophet_anch_7 = prev_p + (prophet_raw_7 - yhat_last_history)
        prophet_anch_30 = prev_p + (prophet_raw_30 - yhat_last_history)

        # Actual future prices if within range
        act_1d = float(prices[i]) if i < total_bars else None
        act_7d = float(prices[i + 6]) if (i + 6) < total_bars else None
        act_30d = float(prices[i + 29]) if (i + 29) < total_bars else None

        records_horizon.append({
            "step": step + 1,
            "date": test_date,
            "prev_close": prev_p,
            "actual_1d": act_1d,
            "actual_7d": act_7d,
            "actual_30d": act_30d,
            "naive_1d": prev_p,
            "naive_7d": prev_p,
            "naive_30d": prev_p,
            "arima_1d": float(arima_multi[0]),
            "arima_7d": float(arima_multi[6]),
            "arima_30d": float(arima_multi[29]),
            "lstm_1d": float(lstm_multi[0]),
            "lstm_7d": float(lstm_multi[6]),
            "lstm_30d": float(lstm_multi[29]),
            "ens_equal_1d": 0.5 * float(arima_multi[0]) + 0.5 * float(lstm_multi[0]),
            "ens_equal_7d": 0.5 * float(arima_multi[6]) + 0.5 * float(lstm_multi[6]),
            "ens_equal_30d": 0.5 * float(arima_multi[29]) + 0.5 * float(lstm_multi[29]),
            "ens_renorm_1d": w_arima_renorm * float(arima_multi[0]) + w_lstm_renorm * float(lstm_multi[0]),
            "ens_renorm_7d": w_arima_renorm * float(arima_multi[6]) + w_lstm_renorm * float(lstm_multi[6]),
            "ens_renorm_30d": w_arima_renorm * float(arima_multi[29]) + w_lstm_renorm * float(lstm_multi[29]),
            "prophet_raw_1d": prophet_raw_1,
            "prophet_raw_7d": prophet_raw_7,
            "prophet_raw_30d": prophet_raw_30,
            "prophet_anch_1d": prophet_anch_1,
            "prophet_anch_7d": prophet_anch_7,
            "prophet_anch_30d": prophet_anch_30,
        })

        if (step + 1) % 15 == 0 or (step + 1) == N_EVAL:
            print(f"Completed [{step+1:2d}/{N_EVAL}] steps ({time.time() - t0:.1f}s)")

    out_json = Path("/app/data/phase4_evaluation_results.json")
    with open(out_json, "w") as f:
        json.dump(records_horizon, f, indent=2)
    print(f"Saved step records to {out_json}")


if __name__ == "__main__":
    main()
