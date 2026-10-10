"""
Phase 6 Analysis: Compute and format all cross-window metrics
"""

import json
import numpy as np
import pandas as pd

with open('/app/data/phase6_multi_window_results.json') as f:
    all_data = json.load(f)

def calc_stats(actual, pred, prev):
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

models = [
    ("Naive Baseline", "naive_1d"),
    ("ARIMA Alone", "arima_1d"),
    ("Return-LSTM Alone", "lstm_1d"),
    ("Raw Prophet", "prophet_raw_1d"),
    ("Anchored Prophet", "prophet_anch_1d"),
    ("2-Model Ens (ARIMA+LSTM)", "ens2_renorm_1d"),
    ("3-Model Ens (Equal 33/33/33)", "ens3_equal_1d"),
    ("3-Model Ens (DecisionEngine Rel)", "ens3_de_1d"),
]

window_results = {}

for w_name, records in all_data.items():
    df = pd.DataFrame(records)
    print("\n" + "=" * 115)
    print(f"{w_name.upper()} (N={len(df)})")
    # Show market context
    p_start = df['prev_close'].iloc[0]
    p_end = df['actual_1d'].iloc[-1]
    mkt_ret = (p_end - p_start) / p_start * 100.0
    daily_act_ret = (df['actual_1d'] - df['prev_close']) / df['prev_close'] * 100.0
    print(f"Market Movement: Rs {p_start:.2f} -> Rs {p_end:.2f} ({mkt_ret:+.2f}%) | Daily Volatility (std): {daily_act_ret.std():.2f}%")
    print("=" * 115)

    header = f"{'Model / Architecture':<32} | {'MAE':<7} | {'RMSE':<7} | {'MAPE':<6} | {'DirAcc':<6} | {'MeanRet':<7} | {'StdRet':<6} | {'Max+':<6} | {'Max-':<6} | {'>+5%':<4} | {'<-5%':<4}"
    print(header)
    print("-" * 115)

    w_res = {}
    for label, col in models:
        s = calc_stats(df['actual_1d'].to_numpy(), df[col].to_numpy(), df['prev_close'].to_numpy())
        w_res[label] = s
        row = (
            f"{label:<32} | Rs{s['mae']:5.2f} | Rs{s['rmse']:5.2f} | {s['mape']:5.2f}% | "
            f"{s['dir_acc']:5.1f}% | {s['mean_ret']:+6.2f}% | {s['std_ret']:5.2f}% | "
            f"{s['max_pos']:+5.2f}% | {s['max_neg']:+5.2f}% | {s['above_5']:4d} | {s['below_neg5']:4d}"
        )
        print(row)
    window_results[w_name] = w_res

# =============================================================================
# CROSS-WINDOW AGGREGATION
# =============================================================================
print("\n" + "=" * 115)
print("CROSS-WINDOW SUMMARY ACROSS ALL 3 REGIMES (TOTAL N=180 TRADING DAYS)")
print("=" * 115)

agg_header = f"{'Model / Architecture':<32} | {'Avg MAE':<14} | {'Avg RMSE':<14} | {'Avg MAPE':<13} | {'Avg DirAcc':<15} | {'Avg StdRet':<12}"
print(agg_header)
print("-" * 115)

for label, col in models:
    maes = [window_results[w][label]["mae"] for w in all_data]
    rmses = [window_results[w][label]["rmse"] for w in all_data]
    mapes = [window_results[w][label]["mape"] for w in all_data]
    dir_accs = [window_results[w][label]["dir_acc"] for w in all_data]
    std_rets = [window_results[w][label]["std_ret"] for w in all_data]

    mae_str = f"Rs{np.mean(maes):5.2f} (+/-{np.std(maes):4.2f})"
    rmse_str = f"Rs{np.mean(rmses):5.2f} (+/-{np.std(rmses):4.2f})"
    mape_str = f"{np.mean(mapes):5.2f}% (+/-{np.std(mapes):4.2f})"
    dir_str = f"{np.mean(dir_accs):5.1f}% (+/-{np.std(dir_accs):4.1f})"
    std_str = f"{np.mean(std_rets):4.2f}%"

    print(f"{label:<32} | {mae_str:<14} | {rmse_str:<14} | {mape_str:<13} | {dir_str:<15} | {std_str:<12}")

print("=" * 115)
