"""
Phase 14 Comprehensive Production Verification Script.
Audits:
- Reload Determinism across all 10 RF & XGB artifacts (|P_before - P_after| < 1e-10)
- Probability Distribution Sanity (min, max, mean, median, std, p5, p95)
- End-to-End Live API Inference (POST /api/v1/ml/predict) for all 5 assets
"""

import os
import json
import pickle
import numpy as np
import pandas as pd
import requests

from src.infrastructure.ml.models.random_forest_model import RandomForestModel
from src.infrastructure.ml.models.xgboost_model import XgboostModel
from src.infrastructure.ml.features.engineer import FeatureEngineer

SYMBOLS = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]

def audit_phase14():
    with open("data/phase14_remediation_summary.json") as fp:
        summary = json.load(fp)

    print("================================================================================")
    print("PART P: RELOAD DETERMINISM AUDIT")
    print("================================================================================")
    
    max_diff_rf = 0.0
    max_diff_xgb = 0.0
    
    distribution_sanity = {}

    for sym in SYMBOLS:
        rf_path = summary[sym]["artifact_paths"]["rf"]
        xgb_path = summary[sym]["artifact_paths"]["xgb"]

        csv_path = f"data/{sym.lower()}_ohlcv.csv"
        df = pd.read_csv(csv_path)
        df["bar_time"] = pd.to_datetime(df["bar_time"])
        df = df.set_index("bar_time").sort_index()
        if df.index.tz is not None:
            df.index = df.index.tz_convert(None)

        eng = FeatureEngineer()
        feat = eng.build(df).raw
        X, y = FeatureEngineer.to_classification_dataset(feat, df["close"], horizon_days=1)
        latest_row = X.iloc[[-1]]

        # 1. RF Reload
        rf1 = RandomForestModel.load(rf_path)
        p_raw1, p_cal1 = rf1.predict_calibrated_movement(latest_row)
        del rf1
        rf2 = RandomForestModel.load(rf_path)
        p_raw2, p_cal2 = rf2.predict_calibrated_movement(latest_row)
        diff_rf = abs(float(p_cal1[0]) - float(p_cal2[0]))
        max_diff_rf = max(max_diff_rf, diff_rf)

        # 2. XGB Reload
        xgb1 = XgboostModel.load(xgb_path)
        p_raw_x1, p_cal_x1 = xgb1.predict_calibrated_movement(latest_row)
        del xgb1
        xgb2 = XgboostModel.load(xgb_path)
        p_raw_x2, p_cal_x2 = xgb2.predict_calibrated_movement(latest_row)
        diff_xgb = abs(float(p_cal_x1[0]) - float(p_cal_x2[0]))
        max_diff_xgb = max(max_diff_xgb, diff_xgb)

        print(f"{sym:15} | RF diff={diff_rf:.2e} (<1e-10: {diff_rf < 1e-10}) | XGB diff={diff_xgb:.2e} (<1e-10: {diff_xgb < 1e-10})")

        # Distribution Sanity across full historical supervised dataset
        rf_full = RandomForestModel.load(rf_path)
        xgb_full = XgboostModel.load(xgb_path)
        _, rf_cals = rf_full.predict_calibrated_movement(X)
        _, xgb_cals = xgb_full.predict_calibrated_movement(X)

        distribution_sanity[sym] = {
            "rf": {
                "min": float(np.min(rf_cals)),
                "max": float(np.max(rf_cals)),
                "mean": float(np.mean(rf_cals)),
                "median": float(np.median(rf_cals)),
                "std": float(np.std(rf_cals)),
                "p5": float(np.percentile(rf_cals, 5)),
                "p95": float(np.percentile(rf_cals, 95)),
            },
            "xgb": {
                "min": float(np.min(xgb_cals)),
                "max": float(np.max(xgb_cals)),
                "mean": float(np.mean(xgb_cals)),
                "median": float(np.median(xgb_cals)),
                "std": float(np.std(xgb_cals)),
                "p5": float(np.percentile(xgb_cals, 5)),
                "p95": float(np.percentile(xgb_cals, 95)),
            }
        }

    print(f"\nMAX RF RELOAD DIFF: {max_diff_rf:.2e}")
    print(f"MAX XGB RELOAD DIFF: {max_diff_xgb:.2e}")

    print("\n================================================================================")
    print("PART M: PROBABILITY DISTRIBUTION SANITY")
    print("================================================================================")
    for sym, dist in distribution_sanity.items():
        print(f"\n--- {sym} ---")
        rf_d = dist["rf"]
        xgb_d = dist["xgb"]
        print(f"  RF Calibrated : min={rf_d['min']:.4f} max={rf_d['max']:.4f} mean={rf_d['mean']:.4f} med={rf_d['median']:.4f} std={rf_d['std']:.4f} p5={rf_d['p5']:.4f} p95={rf_d['p95']:.4f}")
        print(f"  XGB Calibrated: min={xgb_d['min']:.4f} max={xgb_d['max']:.4f} mean={xgb_d['mean']:.4f} med={xgb_d['median']:.4f} std={xgb_d['std']:.4f} p5={xgb_d['p5']:.4f} p95={xgb_d['p95']:.4f}")

    print("\n================================================================================")
    print("PART O: LIVE API INFERENCE AUDIT (POST /api/v1/ml/predict)")
    print("================================================================================")
    
    from starlette.testclient import TestClient
    from src.main import create_app
    from src.config import get_settings

    settings = get_settings()
    headers = {"x-internal-service-token": settings.internal_service_token}
    app = create_app()

    live_results = {}
    with TestClient(app) as client:
        for sym in SYMBOLS:
            payload = {"symbol": sym, "lookback_days": 400}
            try:
                resp = client.post("/api/v1/ml/predict", json=payload, headers=headers)
                status_code = resp.status_code
                if status_code == 200:
                    data = resp.json()
                    live_results[sym] = {
                        "status_code": status_code,
                        "data": data,
                    }
                    print(f"\n✅ {sym:15} -> HTTP {status_code}")
                    print(f"   Recommendation     : {data.get('recommendation')}")
                    print(f"   Confidence         : {data.get('confidence'):.4f}")
                    print(f"   Consensus Prob     : {data.get('consensus_probability'):.4f}")
                    print(f"   Delta              : {data.get('delta'):+.4f}")
                    print(f"   Price Forecast 1d  : ₹{data.get('price_forecast'):.2f}")
                    print(f"   Calibrated Probs   : {data.get('calibrated_probabilities')}")
                    print(f"   Contributing Models: {data.get('contributing_models')}")
                    print(f"   Data Quality       : {data.get('data_quality')}")
                    print(f"   Divergence Flag    : {data.get('divergence_flag')}")
                    print(f"   Advisories         : {data.get('advisory_warnings')}")
                else:
                    print(f"\n❌ {sym:15} -> HTTP {status_code}: {resp.text}")
                    live_results[sym] = {"status_code": status_code, "error": resp.text}
            except Exception as e:
                print(f"\n❌ {sym:15} -> Exception: {e}")
                live_results[sym] = {"error": str(e)}

    # Save to JSON
    with open("data/phase14_live_verification_results.json", "w") as fp:
        json.dump({
            "max_diff_rf": max_diff_rf,
            "max_diff_xgb": max_diff_xgb,
            "distribution_sanity": distribution_sanity,
            "live_api_results": live_results
        }, fp, indent=2)

if __name__ == "__main__":
    audit_phase14()
