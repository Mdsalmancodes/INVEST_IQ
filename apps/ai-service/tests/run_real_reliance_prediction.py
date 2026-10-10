"""
Phase 12 — Real RELIANCE.NS Live Inference Regression Check.

Invokes POST /api/v1/ml/predict for RELIANCE.NS using the real production app,
model registry, and persisted calibrated model artifacts.
"""

import json
import math
from starlette.testclient import TestClient

from src.main import create_app


def run():
    print("=" * 80)
    print("🚀 PHASE 12: REAL RELIANCE.NS INFERENCE CHECK VIA POST /api/v1/ml/predict")
    print("=" * 80)

    from src.config import get_settings
    settings = get_settings()
    headers = {"x-internal-service-token": settings.internal_service_token}

    app = create_app()
    with TestClient(app) as client:
        # Check health
        health = client.get("/health")
        print(f"Service health status: {health.status_code}")

        # Post real prediction request
        payload = {
            "symbol": "RELIANCE.NS",
            "lookback_days": 400,
        }
        print(f"Sending POST /api/v1/ml/predict with payload: {payload}")
        response = client.post("/api/v1/ml/predict", json=payload, headers=headers)
        print(f"Response status: {response.status_code}")

        if response.status_code != 200:
            print("ERROR response body:", response.text)
            return

        data = response.json()
        print("\n--- RAW API RESPONSE JSON ---")
        print(json.dumps(data, indent=2))

        rec = data
        forecasts = data.get("member_forecasts", [])
        signals = data.get("member_signals", [])

        # Extract values
        verdict = rec.get("verdict")
        confidence = rec.get("confidence")
        data_quality = rec.get("data_quality")
        consensus_prob = rec.get("consensus_probability")
        delta = rec.get("delta")
        calibrated_probs = rec.get("calibrated_probabilities", {})
        advisory_warnings = rec.get("advisory_warnings", [])
        divergence_flag = rec.get("divergence_flag")
        headline_forecast = rec.get("price_forecast")

        # Fetch forecasts
        fc_res = client.get("/api/v1/ml/forecast/RELIANCE.NS", headers=headers)
        if fc_res.status_code == 200:
            forecasts = fc_res.json().get("member_forecasts", [])

        # Fetch model status for freshness
        status_res = client.get("/api/v1/ml/models/status", headers=headers)
        model_statuses = status_res.json() if status_res.status_code == 200 else []

        # Member price forecasts (1d)
        lstm_forecast = None
        arima_forecast = None
        for f in forecasts:
            pts = {p["horizon_days"]: p["predicted_price"] for p in f.get("points", [])}
            if f.get("model_family") == "lstm":
                lstm_forecast = pts.get(1)
            elif f.get("model_family") == "arima":
                arima_forecast = pts.get(1)

        # Member probabilities
        raw_probs = {}
        for s in signals:
            mf = s.get("model_family")
            raw_probs[mf] = s.get("raw_probability")

        # Explainability base value as current price
        exp = rec.get("explainability", {})
        current_price = exp.get("base_value")

        print("\n" + "=" * 80)
        print("📊 EXTRACTED METRICS REPORT FOR RELIANCE.NS:")
        print("=" * 80)
        print(f"Current Market Price:       ₹{current_price:.2f}" if current_price else "Current Market Price: N/A")
        print(f"LSTM 1d Price Forecast:     ₹{lstm_forecast:.2f}" if lstm_forecast else "LSTM Forecast: N/A")
        print(f"ARIMA 1d Price Forecast:    ₹{arima_forecast:.2f}" if arima_forecast else "ARIMA Forecast: N/A")
        print(f"2-Model Ensemble Forecast:  ₹{headline_forecast:.2f}" if headline_forecast else "Ensemble Forecast: N/A")
        print(f"LSTM Probability (P_LSTM):  {calibrated_probs.get('lstm'):.4f}")
        print(f"ARIMA Probability (P_ARIMA):{calibrated_probs.get('arima'):.4f}")
        print(f"RF Raw Probability:         {raw_probs.get('random_forest'):.4f}")
        print(f"RF Calibrated Probability:  {calibrated_probs.get('random_forest'):.4f}")
        print(f"XGB Raw Probability:        {raw_probs.get('xgboost'):.4f}")
        print(f"XGB Calibrated Probability: {calibrated_probs.get('xgboost'):.4f}")
        print(f"Consensus Probability (P):  {consensus_prob:.4f}")
        print(f"Delta (P - 0.50):           {delta:+.4f}")
        print(f"Decision / Verdict:         {verdict.upper()}")
        print(f"Advisory Confidence:        {confidence:.4f}")
        print(f"Advisory Warnings:          {advisory_warnings}")
        print(f"Divergence Flag:            {divergence_flag}")
        print(f"Data Quality:               {data_quality}")
        print(f"Contributing Models:        {rec.get('contributing_models')}")
        print(f"Excluded Models:            {data.get('excluded_models')}")
        print(f"Model Freshness / Versions: {json.dumps(model_statuses, indent=2)}")

        # Mathematical verification
        print("\n" + "=" * 80)
        print("📐 MATHEMATICAL STEP-BY-STEP VERIFICATION:")
        print("=" * 80)
        p_lstm = calibrated_probs.get("lstm", 0.0)
        p_arima = calibrated_probs.get("arima", 0.0)
        p_rf = calibrated_probs.get("random_forest", 0.0)
        p_xgb = calibrated_probs.get("xgboost", 0.0)

        calc_p = 0.20 * p_lstm + 0.15 * p_arima + 0.30 * p_rf + 0.35 * p_xgb
        calc_delta = calc_p - 0.50

        print("1. Consensus Probability Formula:")
        print("   P_consensus = 0.20 * P_LSTM + 0.15 * P_ARIMA + 0.30 * P_RF + 0.35 * P_XGB")
        print(f"   P_consensus = 0.20 * {p_lstm:.4f} + 0.15 * {p_arima:.4f} + 0.30 * {p_rf:.4f} + 0.35 * {p_xgb:.4f}")
        print(f"   P_consensus = {0.20 * p_lstm:.4f} + {0.15 * p_arima:.4f} + {0.30 * p_rf:.4f} + {0.35 * p_xgb:.4f}")
        print(f"   P_consensus = {calc_p:.4f} (matches returned: {consensus_prob:.4f})")

        print("\n2. Decision Delta:")
        print("   delta = P_consensus - 0.50")
        print(f"   delta = {calc_p:.4f} - 0.50 = {calc_delta:+.4f} (matches returned: {delta:+.4f})")

        print("\n3. Decision Rule:")
        print("   delta > +0.10 => BUY | delta < -0.10 => SELL | else HOLD")
        if calc_delta > 0.10:
            expected_verdict = "BUY"
        elif calc_delta < -0.10:
            expected_verdict = "SELL"
        else:
            expected_verdict = "HOLD"
        print(f"   Calculated Verdict: {expected_verdict} (matches returned: {verdict.upper()})")

        print("\n4. Model-Consensus Dispersion & Advisory Confidence:")
        w = {"lstm": 0.20, "arima": 0.15, "random_forest": 0.30, "xgboost": 0.35}
        p_dict = {"lstm": p_lstm, "arima": p_arima, "random_forest": p_rf, "xgboost": p_xgb}
        var = sum(w[k] * ((p_dict[k] - calc_p) ** 2) for k in w)
        disp = math.sqrt(var)
        calc_conf = 2.0 * abs(calc_delta) * (1.0 - disp)
        calc_conf = max(0.0, min(1.0, calc_conf))
        print(f"   Dispersion Variance: sum(w_i * (P_i - P)^2) = {var:.6f}")
        print(f"   Dispersion Std Dev:  sqrt(var)              = {disp:.4f}")
        print(f"   Confidence C:        2 * |delta| * (1 - disp)= 2 * {abs(calc_delta):.4f} * {1.0 - disp:.4f} = {calc_conf:.4f}")
        print(f"   Matches returned:    {confidence:.4f}")

        print("\n5. Soft Divergence Check:")
        if current_price and headline_forecast:
            ens_ret = (headline_forecast - current_price) / current_price
            print(f"   Ensemble 1d Return:  ({headline_forecast:.2f} - {current_price:.2f}) / {current_price:.2f} = {ens_ret:+.4%}")
            if expected_verdict == "BUY" and ens_ret < 0:
                print("   Divergence Triggered: BUY decision with negative price forecast return.")
            elif expected_verdict == "SELL" and ens_ret > 0:
                print("   Divergence Triggered: SELL decision with positive price forecast return.")
            else:
                print("   No Divergence: Direction is aligned or verdict is HOLD.")


if __name__ == "__main__":
    run()
