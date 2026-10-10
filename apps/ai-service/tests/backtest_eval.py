"""
INVEST IQ - Walk-Forward Comparison:
OLD Price-Level LSTM vs NEW Return-Based LSTM vs Naive Baseline vs ARIMA vs Prophet

Walk-forward rolling-origin evaluation on real historical RELIANCE.NS data.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.infrastructure.ml.models.lstm_model import LstmModel
from src.infrastructure.ml.models.arima_model import ArimaModel
from src.infrastructure.ml.models.prophet_model import ProphetModel


def compute_metrics(actual: np.ndarray, predicted: np.ndarray, prev_actual: np.ndarray) -> dict[str, Any]:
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

    pct_above_5 = float(np.mean(pred_returns > 0.05) * 100.0)
    pct_above_10 = float(np.mean(pred_returns > 0.10) * 100.0)
    pct_below_5 = float(np.mean(pred_returns < -0.05) * 100.0)
    pct_below_10 = float(np.mean(pred_returns < -0.10) * 100.0)

    return {
        "mae": mae,
        "rmse": rmse,
        "mape": mape,
        "directional_accuracy_pct": directional_accuracy,
        "mean_predicted_return_pct": float(np.mean(pred_returns) * 100.0),
        "median_predicted_return_pct": float(np.median(pred_returns) * 100.0),
        "std_predicted_return_pct": float(np.std(pred_returns) * 100.0),
        "mean_actual_return_pct": float(np.mean(actual_returns) * 100.0),
        "median_actual_return_pct": float(np.median(actual_returns) * 100.0),
        "std_actual_return_pct": float(np.std(actual_returns) * 100.0),
        "pct_pred_above_5pct": pct_above_5,
        "pct_pred_above_10pct": pct_above_10,
        "pct_pred_below_neg5pct": pct_below_5,
        "pct_pred_below_neg10pct": pct_below_10,
        "pos_predictions_count": int(np.sum(pred_returns > 0)),
        "neg_predictions_count": int(np.sum(pred_returns < 0)),
        "total_predictions": len(pred_returns),
    }


def main():
    csv_path = Path("/app/data/reliance_bars.csv")
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing {csv_path}")

    # Load previously recorded baseline runs to retain exact apples-to-apples steps
    prev_results_path = Path("/app/data/backtest_results.json")
    old_records = []
    if prev_results_path.exists():
        with open(prev_results_path) as f:
            old_data = json.load(f)
            old_records = old_data.get("step_details", [])

    df = pd.read_csv(csv_path, header=None, names=["bar_time", "close"]).dropna()
    df["bar_time"] = pd.to_datetime(df["bar_time"])
    df = df.sort_values("bar_time").reset_index(drop=True)

    prices = df["close"].to_numpy(dtype=np.float64)
    dates = df["bar_time"].to_numpy()
    total_bars = len(prices)

    N_EVAL = 60
    start_eval_idx = total_bars - N_EVAL
    print(f"Running walk-forward evaluation of NEW RETURN-BASED LSTM across {N_EVAL} trading days")
    print(f"Date range: {dates[start_eval_idx]} -> {dates[-1]}")

    records: list[dict[str, Any]] = []
    t_start = time.time()

    for step, i in enumerate(range(start_eval_idx, total_bars)):
        test_date = str(dates[i])
        actual_price = float(prices[i])
        prev_price = float(prices[i - 1])
        actual_return = (actual_price - prev_price) / prev_price

        # Historical data strictly before index i
        train_start = max(0, i - 300)
        hist_prices = prices[train_start:i]

        # 1. NEW Return-based LSTM
        new_lstm = LstmModel()
        train_res = new_lstm.train(hist_prices)
        new_lstm_preds = new_lstm.predict_next(hist_prices[-60:], steps_ahead=1)
        new_lstm_pred = float(new_lstm_preds[0])
        new_lstm_return = (new_lstm_pred - prev_price) / prev_price

        # Retrieve old LSTM, Naive, ARIMA, Prophet from previous backtest step if matching
        old_rec = old_records[step] if step < len(old_records) else {}
        old_lstm_pred = old_rec.get("lstm_pred")
        old_lstm_return = ((old_lstm_pred - prev_price) / prev_price * 100.0) if old_lstm_pred else None
        naive_pred = prev_price
        arima_pred = old_rec.get("arima_pred")
        prophet_pred = old_rec.get("prophet_pred")

        rec = {
            "step": step + 1,
            "date": test_date,
            "prev_close": prev_price,
            "actual_close": actual_price,
            "actual_return_pct": actual_return * 100.0,
            "new_lstm_pred": new_lstm_pred,
            "new_lstm_return_pct": new_lstm_return * 100.0,
            "new_lstm_return_mean": train_res.return_mean,
            "new_lstm_return_std": train_res.return_std,
            "new_lstm_epochs": train_res.epochs_completed,
            "old_lstm_pred": old_lstm_pred,
            "old_lstm_return_pct": old_lstm_return,
            "naive_pred": naive_pred,
            "arima_pred": arima_pred,
            "prophet_pred": prophet_pred,
        }
        records.append(rec)

        if (step + 1) % 10 == 0 or (step + 1) == N_EVAL:
            elapsed = time.time() - t_start
            old_str = f"{old_lstm_pred:.2f} ({old_lstm_return:+.2f}%)" if old_lstm_pred else "N/A"
            print(
                f"[{step+1:2d}/{N_EVAL}] Date: {test_date[:10]} | "
                f"Actual: {actual_price:.2f} ({actual_return*100:+.2f}%) | "
                f"New LSTM: {new_lstm_pred:.2f} ({new_lstm_return*100:+.2f}%) | "
                f"Old LSTM: {old_str} | Elapsed: {elapsed:.1f}s"
            )

    actual_arr = np.array([r["actual_close"] for r in records])
    prev_arr = np.array([r["prev_close"] for r in records])
    new_lstm_arr = np.array([r["new_lstm_pred"] for r in records])
    naive_arr = np.array([r["naive_pred"] for r in records])

    new_lstm_metrics = compute_metrics(actual_arr, new_lstm_arr, prev_arr)
    naive_metrics = compute_metrics(actual_arr, naive_arr, prev_arr)

    # Old LSTM metrics
    old_valid = [r for r in records if r["old_lstm_pred"] is not None]
    if old_valid:
        old_act = np.array([r["actual_close"] for r in old_valid])
        old_prev = np.array([r["prev_close"] for r in old_valid])
        old_pred = np.array([r["old_lstm_pred"] for r in old_valid])
        old_lstm_metrics = compute_metrics(old_act, old_pred, old_prev)
    else:
        old_lstm_metrics = {}

    # ARIMA metrics
    arima_valid = [r for r in records if r["arima_pred"] is not None]
    if arima_valid:
        ar_act = np.array([r["actual_close"] for r in arima_valid])
        ar_prev = np.array([r["prev_close"] for r in arima_valid])
        ar_pred = np.array([r["arima_pred"] for r in arima_valid])
        arima_metrics = compute_metrics(ar_act, ar_pred, ar_prev)
    else:
        arima_metrics = {}

    # Prophet metrics
    prophet_valid = [r for r in records if r["prophet_pred"] is not None]
    if prophet_valid:
        pr_act = np.array([r["actual_close"] for r in prophet_valid])
        pr_prev = np.array([r["prev_close"] for r in prophet_valid])
        pr_pred = np.array([r["prophet_pred"] for r in prophet_valid])
        prophet_metrics = compute_metrics(pr_act, pr_pred, pr_prev)
    else:
        prophet_metrics = {}

    final_comparison = {
        "summary": {
            "symbol": "RELIANCE.NS",
            "eval_steps": N_EVAL,
            "start_date": str(dates[start_eval_idx]),
            "end_date": str(dates[-1]),
            "elapsed_seconds": time.time() - t_start,
        },
        "old_lstm_metrics": old_lstm_metrics,
        "new_lstm_metrics": new_lstm_metrics,
        "naive_metrics": naive_metrics,
        "arima_metrics": arima_metrics,
        "prophet_metrics": prophet_metrics,
        "step_details": records,
    }

    out_file = Path("/app/data/backtest_comparison.json")
    with open(out_file, "w") as f:
        json.dump(final_comparison, f, indent=2)

    print("\n" + "=" * 90)
    print("WALK-FORWARD MODEL COMPARISON (60 OUT-OF-SAMPLE STEPS)")
    print("=" * 90)
    headers = ["Metric", "OLD LSTM", "NEW LSTM", "NAIVE", "ARIMA", "Prophet"]
    print(f"{headers[0]:<28} | {headers[1]:<12} | {headers[2]:<12} | {headers[3]:<12} | {headers[4]:<12} | {headers[5]:<12}")
    print("-" * 90)

    rows = [
        ("MAE (₹)", old_lstm_metrics.get("mae", 0), new_lstm_metrics["mae"], naive_metrics["mae"], arima_metrics.get("mae", 0), prophet_metrics.get("mae", 0)),
        ("RMSE (₹)", old_lstm_metrics.get("rmse", 0), new_lstm_metrics["rmse"], naive_metrics["rmse"], arima_metrics.get("rmse", 0), prophet_metrics.get("rmse", 0)),
        ("MAPE (%)", f"{old_lstm_metrics.get('mape', 0):.2f}%", f"{new_lstm_metrics['mape']:.2f}%", f"{naive_metrics['mape']:.2f}%", f"{arima_metrics.get('mape', 0):.2f}%", f"{prophet_metrics.get('mape', 0):.2f}%"),
        ("Directional Acc (%)", f"{old_lstm_metrics.get('directional_accuracy_pct', 0):.1f}%", f"{new_lstm_metrics['directional_accuracy_pct']:.1f}%", "N/A", f"{arima_metrics.get('directional_accuracy_pct', 0):.1f}%", f"{prophet_metrics.get('directional_accuracy_pct', 0):.1f}%"),
        ("Mean Pred Return (%)", f"{old_lstm_metrics.get('mean_predicted_return_pct', 0):+.2f}%", f"{new_lstm_metrics['mean_predicted_return_pct']:+.2f}%", "0.00%", f"{arima_metrics.get('mean_predicted_return_pct', 0):+.2f}%", f"{prophet_metrics.get('mean_predicted_return_pct', 0):+.2f}%"),
        ("Median Pred Return (%)", f"{old_lstm_metrics.get('median_predicted_return_pct', 0):+.2f}%", f"{new_lstm_metrics['median_predicted_return_pct']:+.2f}%", "0.00%", f"{arima_metrics.get('median_predicted_return_pct', 0):+.2f}%", f"{prophet_metrics.get('median_predicted_return_pct', 0):+.2f}%"),
        ("Std Pred Return (%)", f"{old_lstm_metrics.get('std_predicted_return_pct', 0):.2f}%", f"{new_lstm_metrics['std_predicted_return_pct']:.2f}%", "0.00%", f"{arima_metrics.get('std_predicted_return_pct', 0):.2f}%", f"{prophet_metrics.get('std_predicted_return_pct', 0):.2f}%"),
        ("Preds > +5%", f"{old_lstm_metrics.get('pct_pred_above_5pct', 0):.1f}%", f"{new_lstm_metrics['pct_pred_above_5pct']:.1f}%", "0.0%", f"{arima_metrics.get('pct_pred_above_5pct', 0):.1f}%", f"{prophet_metrics.get('pct_pred_above_5pct', 0):.1f}%"),
        ("Preds > +10%", f"{old_lstm_metrics.get('pct_pred_above_10pct', 0):.1f}%", f"{new_lstm_metrics['pct_pred_above_10pct']:.1f}%", "0.0%", f"{arima_metrics.get('pct_pred_above_10pct', 0):.1f}%", f"{prophet_metrics.get('pct_pred_above_10pct', 0):.1f}%"),
        ("Preds < -5%", f"{old_lstm_metrics.get('pct_pred_below_neg5pct', 0):.1f}%", f"{new_lstm_metrics['pct_pred_below_neg5pct']:.1f}%", "0.0%", f"{arima_metrics.get('pct_pred_below_neg5pct', 0):.1f}%", f"{prophet_metrics.get('pct_pred_below_neg5pct', 0):.1f}%"),
        ("Preds < -10%", f"{old_lstm_metrics.get('pct_pred_below_neg10pct', 0):.1f}%", f"{new_lstm_metrics['pct_pred_below_neg10pct']:.1f}%", "0.0%", f"{arima_metrics.get('pct_pred_below_neg10pct', 0):.1f}%", f"{prophet_metrics.get('pct_pred_below_neg10pct', 0):.1f}%"),
        ("Positive Preds Ratio", f"{old_lstm_metrics.get('pos_predictions_count', 0)}/{old_lstm_metrics.get('total_predictions', 60)}", f"{new_lstm_metrics['pos_predictions_count']}/{new_lstm_metrics['total_predictions']}", "0/60", f"{arima_metrics.get('pos_predictions_count', 0)}/{arima_metrics.get('total_predictions', 60)}", f"{prophet_metrics.get('pos_predictions_count', 0)}/{prophet_metrics.get('total_predictions', 60)}"),
    ]

    for label, old_v, new_v, naive_v, arima_v, prophet_v in rows:
        old_s = f"{old_v:.2f}" if isinstance(old_v, (int, float)) else str(old_v)
        new_s = f"{new_v:.2f}" if isinstance(new_v, (int, float)) else str(new_v)
        naive_s = f"{naive_v:.2f}" if isinstance(naive_v, (int, float)) else str(naive_v)
        arima_s = f"{arima_v:.2f}" if isinstance(arima_v, (int, float)) else str(arima_v)
        prophet_s = f"{prophet_v:.2f}" if isinstance(prophet_v, (int, float)) else str(prophet_v)
        print(f"{label:<28} | {old_s:<12} | {new_s:<12} | {naive_s:<12} | {arima_s:<12} | {prophet_s:<12}")

    print("=" * 90)


if __name__ == "__main__":
    main()
