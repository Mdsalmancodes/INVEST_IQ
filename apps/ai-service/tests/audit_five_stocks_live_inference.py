"""
Phase 13 Part E: Five-Stock Live Production Inference Audit.
Runs POST /api/v1/ml/predict for RELIANCE.NS, TCS.NS, INFY.NS, HDFCBANK.NS, ICICIBANK.NS
using real market data and real model artifacts.
"""
import json
import math
from starlette.testclient import TestClient
from src.main import create_app
from src.config import get_settings

SYMBOLS = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]

def run_audit():
    print("=" * 80)
    print("PHASE 13: PART E — FIVE-STOCK LIVE PRODUCTION INFERENCE AUDIT")
    print("=" * 80)

    settings = get_settings()
    headers = {"x-internal-service-token": settings.internal_service_token}

    app = create_app()
    with TestClient(app) as client:
        # Fetch model status for freshness
        status_res = client.get("/api/v1/ml/models/status", headers=headers)
        model_statuses = status_res.json() if status_res.status_code == 200 else []

        results = {}

        for sym in SYMBOLS:
            print(f"\n" + "-" * 60)
            print(f"Executing POST /api/v1/ml/predict for {sym}...")
            print("-" * 60)

            payload = {"symbol": sym, "lookback_days": 400}
            resp = client.post("/api/v1/ml/predict", json=payload, headers=headers)

            if resp.status_code != 200:
                print(f"FAILED for {sym}: status={resp.status_code}, error={resp.text}")
                continue

            data = resp.json()
            rec = data
            signals = rec.get("member_signals", [])

            # Fetch forecasts
            fc_res = client.get(f"/api/v1/ml/forecast/{sym}", headers=headers)
            forecasts = fc_res.json().get("member_forecasts", []) if fc_res.status_code == 200 else []

            # 1d Price forecasts
            lstm_1d = None
            arima_1d = None
            for f in forecasts:
                pts = {p["horizon_days"]: p["predicted_price"] for p in f.get("points", [])}
                if f.get("model_family") == "lstm":
                    lstm_1d = pts.get(1)
                elif f.get("model_family") == "arima":
                    arima_1d = pts.get(1)

            # Probabilities
            calibrated_probs = rec.get("calibrated_probabilities", {})
            raw_probs = {s.get("model_family"): s.get("raw_probability") for s in signals}

            p_lstm = calibrated_probs.get("lstm")
            p_arima = calibrated_probs.get("arima")
            p_rf_raw = raw_probs.get("random_forest")
            p_rf_cal = calibrated_probs.get("random_forest")
            p_xgb_raw = raw_probs.get("xgboost")
            p_xgb_cal = calibrated_probs.get("xgboost")

            consensus_p = rec.get("consensus_probability")
            delta = rec.get("delta")
            verdict = rec.get("verdict")
            confidence = rec.get("confidence")
            divergence_flag = rec.get("divergence_flag")
            advisory_warnings = rec.get("advisory_warnings", [])
            data_quality = rec.get("data_quality")
            contributing = rec.get("contributing_models", [])

            # Current price
            exp = rec.get("explainability", {})
            current_price = exp.get("base_value")
            headline_fc = rec.get("price_forecast")

            # Independent mathematical recomputation
            # Base weights: 0.20 LSTM, 0.15 ARIMA, 0.30 RF, 0.35 XGB
            recomp_consensus = None
            recomp_delta = None
            recomp_verdict = None
            recomp_confidence = None
            match_consensus = False
            match_delta = False
            match_verdict = False

            if all(v is not None for v in [p_lstm, p_arima, p_rf_cal, p_xgb_cal]):
                recomp_consensus = 0.20 * p_lstm + 0.15 * p_arima + 0.30 * p_rf_cal + 0.35 * p_xgb_cal
                recomp_delta = recomp_consensus - 0.50
                if recomp_delta > 0.10:
                    recomp_verdict = "buy"
                elif recomp_delta < -0.10:
                    recomp_verdict = "sell"
                else:
                    recomp_verdict = "hold"

                # Weighted standard deviation for confidence
                w_vec = [0.20, 0.15, 0.30, 0.35]
                p_vec = [p_lstm, p_arima, p_rf_cal, p_xgb_cal]
                var_w = sum(w * (p - recomp_consensus)**2 for w, p in zip(w_vec, p_vec))
                std_w = math.sqrt(var_w)
                recomp_confidence = 2.0 * abs(recomp_delta) * (1.0 - std_w)
                recomp_confidence = max(0.0, min(1.0, recomp_confidence))

                match_consensus = abs(recomp_consensus - consensus_p) < 1e-4
                match_delta = abs(recomp_delta - delta) < 1e-4
                match_verdict = (recomp_verdict == verdict)

            # 2-model ensemble check
            expected_ensemble = None
            match_ensemble = False
            if lstm_1d is not None and arima_1d is not None:
                expected_ensemble = (0.20 * lstm_1d + 0.15 * arima_1d) / 0.35
                if headline_fc is not None:
                    match_ensemble = abs(expected_ensemble - headline_fc) < 0.05

            results[sym] = {
                "current_price": current_price,
                "lstm_1d": lstm_1d,
                "arima_1d": arima_1d,
                "ensemble_1d": headline_fc,
                "expected_ensemble_1d": expected_ensemble,
                "match_ensemble": match_ensemble,
                "p_lstm": p_lstm,
                "p_arima": p_arima,
                "p_rf_raw": p_rf_raw,
                "p_rf_cal": p_rf_cal,
                "p_xgb_raw": p_xgb_raw,
                "p_xgb_cal": p_xgb_cal,
                "consensus_probability": consensus_p,
                "recomputed_consensus": recomp_consensus,
                "match_consensus": match_consensus,
                "delta": delta,
                "recomputed_delta": recomp_delta,
                "match_delta": match_delta,
                "verdict": verdict,
                "recomputed_verdict": recomp_verdict,
                "match_verdict": match_verdict,
                "confidence": confidence,
                "recomputed_confidence": recomp_confidence,
                "divergence_flag": divergence_flag,
                "advisory_warnings": advisory_warnings,
                "contributing_models": contributing,
                "data_quality": data_quality,
            }

            print(f"Results for {sym}:")
            print(f"  Current Price: ₹{current_price:.2f}" if current_price else "  Price: N/A")
            print(f"  LSTM 1d: ₹{lstm_1d:.2f}" if lstm_1d else "  LSTM 1d: N/A")
            print(f"  ARIMA 1d: ₹{arima_1d:.2f}" if arima_1d else "  ARIMA 1d: N/A")
            print(f"  Ensemble 1d: ₹{headline_fc:.2f}" if headline_fc else "  Ensemble 1d: N/A")
            print(f"  P_LSTM: {p_lstm:.4f}, P_ARIMA: {p_arima:.4f}")
            print(f"  P_RF raw: {p_rf_raw:.4f}, P_RF cal: {p_rf_cal:.4f}")
            print(f"  P_XGB raw: {p_xgb_raw:.4f}, P_XGB cal: {p_xgb_cal:.4f}")
            print(f"  Consensus P: {consensus_p:.4f} (Recomputed: {recomp_consensus:.4f}, Match: {match_consensus})")
            print(f"  Delta: {delta:+.4f} (Recomputed: {recomp_delta:+.4f}, Match: {match_delta})")
            print(f"  Verdict: {verdict} (Recomputed: {recomp_verdict}, Match: {match_verdict})")
            print(f"  Confidence: {confidence:.4f} (Recomputed: {recomp_confidence:.4f})")
            print(f"  Divergence: {divergence_flag}, Warnings: {advisory_warnings}")
            print(f"  Contributing: {contributing}")
            print(f"  Data Quality: {data_quality}")

        with open("data/live_audit_results.json", "w") as fp:
            json.dump(results, fp, indent=2)
        print("\nSaved detailed results to data/live_audit_results.json")

if __name__ == "__main__":
    run_audit()
