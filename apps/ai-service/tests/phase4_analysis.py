"""
Phase 4 Analysis: Tabulate all metrics for Phase 4A, 4B, and 4C
"""

import json
import numpy as np
import pandas as pd

with open('/app/data/phase4_evaluation_results.json') as f:
    records = json.load(f)

df = pd.DataFrame(records)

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
        'n': n,
        'mae': mae,
        'rmse': rmse,
        'mape': mape,
        'dir_acc': dir_acc,
        'mean_ret': mean_ret,
        'med_ret': med_ret,
        'std_ret': std_ret,
        'max_pos': max_pos,
        'max_neg': max_neg,
        'above_5': above_5,
        'below_neg5': below_neg5,
    }

print("=" * 115)
print("PHASE 4A & 4B: 1-DAY HORIZON EVALUATION (N=60)")
print("=" * 115)

models_1d = {
    'A. Naive': (df['actual_1d'], df['naive_1d'], df['prev_close']),
    'B. ARIMA': (df['actual_1d'], df['arima_1d'], df['prev_close']),
    'C. Return-LSTM': (df['actual_1d'], df['lstm_1d'], df['prev_close']),
    'D. Current Prophet': (df['actual_1d'], df['prophet_raw_1d'], df['prev_close']),
    'Phase 4B. Anchored Prophet': (df['actual_1d'], df['prophet_anch_1d'], df['prev_close']),
    'E. Ens (ARIMA+LSTM Equal)': (df['actual_1d'], df['ens_equal_1d'], df['prev_close']),
    'F. Ens (ARIMA+LSTM Renorm)': (df['actual_1d'], df['ens_renorm_1d'], df['prev_close']),
}

header = f"{'Model / Architecture':<28} | {'MAE':<7} | {'RMSE':<7} | {'MAPE':<6} | {'DirAcc':<6} | {'MeanRet':<7} | {'MedRet':<7} | {'StdRet':<6} | {'Max+':<6} | {'Max-':<6} | {'>+5%':<4} | {'<-5%':<4}"
print(header)
print("-" * 115)

for name, (act, pr, pv) in models_1d.items():
    s = calc_stats(act.to_numpy(), pr.to_numpy(), pv.to_numpy())
    row = (
        f"{name:<28} | Rs{s['mae']:5.2f} | Rs{s['rmse']:5.2f} | {s['mape']:5.2f}% | "
        f"{s['dir_acc']:5.1f}% | {s['mean_ret']:+6.2f}% | {s['med_ret']:+6.2f}% | "
        f"{s['std_ret']:5.2f}% | {s['max_pos']:+5.2f}% | {s['max_neg']:+5.2f}% | "
        f"{s['above_5']:4d} | {s['below_neg5']:4d}"
    )
    print(row)

print("=" * 115)

print("\n" + "=" * 90)
print("PHASE 4C: MULTI-HORIZON EVALUATION (1-Day, 7-Day, 30-Day)")
print("=" * 90)

horizons = [
    (1, 'actual_1d', 'prev_close', 60),
    (7, 'actual_7d', 'prev_close', 54),
    (30, 'actual_30d', 'prev_close', 31),
]

for h, col_act, col_prev, n_valid in horizons:
    print(f"\n--- HORIZON: {h}-DAY (Sample Size: {n_valid} steps) ---")
    h_header = f"{'Model / Architecture':<28} | {'MAE':<8} | {'RMSE':<8} | {'MAPE':<7} | {'DirAcc':<7} | {'MeanRet':<8} | {'StdRet':<7}"
    print(h_header)
    print("-" * 90)
    
    h_models = {
        'Naive Baseline': f'naive_{h}d',
        'ARIMA': f'arima_{h}d',
        'Return-based LSTM': f'lstm_{h}d',
        'Ensemble (Equal 50/50)': f'ens_equal_{h}d',
        'Ensemble (Renorm Prod)': f'ens_renorm_{h}d',
        'Raw Prophet': f'prophet_raw_{h}d',
        'Anchored Prophet': f'prophet_anch_{h}d',
    }
    
    for mname, col_m in h_models.items():
        s = calc_stats(df[col_act].to_numpy(), df[col_m].to_numpy(), df[col_prev].to_numpy())
        h_row = (
            f"{mname:<28} | Rs{s['mae']:6.2f} | Rs{s['rmse']:6.2f} | {s['mape']:5.2f}% | "
            f"{s['dir_acc']:5.1f}% | {s['mean_ret']:+6.2f}% | {s['std_ret']:5.2f}%"
        )
        print(h_row)

print("=" * 90)
