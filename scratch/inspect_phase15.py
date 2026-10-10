import json
import os

with open("data/phase15_monitoring_results.json", encoding="utf-8") as f:
    d = json.load(f)

print("SYMBOLS IN PHASE 15 RESULTS:", list(d.keys()))
for sym, r in d.items():
    print(f"\n==================== {sym} ====================")
    print(f"Health: {r.get('overall_health')}, P_consensus: {r.get('current_consensus_probability')}, Verdict: {r.get('current_verdict')}")
    print("Probability distributions:")
    for pd in r.get("probability_distributions", []):
        print(f"  {pd.get('model_family'):14s}: mean={pd.get('mean'):.4f}, median={pd.get('median'):.4f}, std={pd.get('std'):.4f}, min={pd.get('min'):.4f}, max={pd.get('max'):.4f}, n={pd.get('sample_count')}, status={pd.get('status')}")
    print("Drift metrics:")
    for dd in r.get("distribution_drift", []):
        print(f"  {dd.get('model_family'):14s}: metric={dd.get('metric_type'):4s}, stat={dd.get('statistic')}, pval={dd.get('p_value')}, thresh={dd.get('threshold')}, status={dd.get('status')}, ref={dd.get('reference_window_desc')}")

print("\n\nPHASE 14 REFERENCE DATA IN phase14_remediation_summary.json:")
with open("data/phase14_remediation_summary.json", encoding="utf-8") as f:
    p14 = json.load(f)
for sym, r in p14.items():
    print(f"=== {sym} ===")
    rf_raw = r.get("holdout_rf_raw", {})
    rf_cal = r.get("holdout_rf_cal", {})
    xgb_raw = r.get("holdout_xgb_raw", {})
    xgb_cal = r.get("holdout_xgb_cal", {})
    print(f"  Holdout RF  Raw: mean={rf_raw.get('mean_p'):.4f}, std={rf_raw.get('std_p'):.4f}, acc={rf_raw.get('acc'):.4f}, brier={rf_raw.get('brier'):.4f}, ece={rf_raw.get('ece'):.4f}")
    print(f"  Holdout RF  Cal: mean={rf_cal.get('mean_p'):.4f}, std={rf_cal.get('std_p'):.4f}, acc={rf_cal.get('acc'):.4f}, brier={rf_cal.get('brier'):.4f}, ece={rf_cal.get('ece'):.4f}")
    print(f"  Holdout XGB Raw: mean={xgb_raw.get('mean_p'):.4f}, std={xgb_raw.get('std_p'):.4f}, acc={xgb_raw.get('acc'):.4f}, brier={xgb_raw.get('brier'):.4f}, ece={xgb_raw.get('ece'):.4f}")
    print(f"  Holdout XGB Cal: mean={xgb_cal.get('mean_p'):.4f}, std={xgb_cal.get('std_p'):.4f}, acc={xgb_cal.get('acc'):.4f}, brier={xgb_cal.get('brier'):.4f}, ece={xgb_cal.get('ece'):.4f}")
    print(f"  RF Calibrator:  w={r.get('rf_calibrator', {}).get('w')}, b={r.get('rf_calibrator', {}).get('b')}")
    print(f"  XGB Calibrator: w={r.get('xgb_calibrator', {}).get('w')}, b={r.get('xgb_calibrator', {}).get('b')}")
