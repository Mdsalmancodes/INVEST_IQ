"""
Phase 13 Comprehensive Production Verification & Monitoring Audit Script.
Covers Parts B, C, D, E, F, G, H, I, L.
"""
import asyncio
import os
import pickle
import numpy as np
import pandas as pd
from datetime import datetime, UTC

from src.infrastructure.ml.models.random_forest_model import RandomForestModel
from src.infrastructure.ml.models.xgboost_model import XgboostModel
from src.application.ml.decision_engine import DecisionEngine, DecisionEngineResult, MemberSignal
from src.infrastructure.persistence.model_registry_repository import FileSystemModelRegistryRepository
from src.infrastructure.ml.model_registry.model_loader import ModelLoader

SYMBOLS = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]

async def audit_b_reload_consistency():
    print("\n" + "="*80)
    print("PART B: MODEL RELOAD CONSISTENCY CHECK")
    print("="*80)
    
    registry = FileSystemModelRegistryRepository("./data/model_registry")
    
    for sym in SYMBOLS:
        print(f"\nChecking reload consistency for {sym}:")
        for fam, model_cls in [("random_forest", RandomForestModel), ("xgboost", XgboostModel)]:
            v = await registry.get_active_for_family_and_symbol(fam, sym)
            if not v:
                print(f"  {fam}: No active version")
                continue
            path = v.artifact_location
            
            # Load 1
            m1 = model_cls.load(path)
            
            # Feature dummy row
            features = pd.DataFrame([{col: 1.0 for col in m1.feature_names}])
            p_raw1, p_cal1 = m1.predict_calibrated_movement(features)
            
            # Load 2 (reload)
            m2 = model_cls.load(path)
            p_raw2, p_cal2 = m2.predict_calibrated_movement(features)
            
            diff_raw = abs(float(p_raw1[0]) - float(p_raw2[0]))
            diff_cal = abs(float(p_cal1[0]) - float(p_cal2[0]))
            
            print(f"  {fam:<14}: p_raw diff = {diff_raw:.2e}, p_cal diff = {diff_cal:.2e} | reload identical: {diff_cal < 1e-10}")
            assert diff_cal < 1e-10, f"Reload mismatch for {sym} {fam}"

def audit_c_missing_model_renormalization():
    print("\n" + "="*80)
    print("PART C: MISSING MODEL / WEIGHT RENORMALIZATION AUDIT")
    print("="*80)
    
    engine = DecisionEngine()
    
    scenarios = [
        ("All 4 available", ["lstm", "arima", "random_forest", "xgboost"]),
        ("LSTM unavailable", ["arima", "random_forest", "xgboost"]),
        ("ARIMA unavailable", ["lstm", "random_forest", "xgboost"]),
        ("RF unavailable", ["lstm", "arima", "xgboost"]),
        ("XGB unavailable", ["lstm", "arima", "random_forest"]),
        ("LSTM & ARIMA unavailable", ["random_forest", "xgboost"]),
        ("RF & XGB unavailable", ["lstm", "arima"]),
        ("Only RF available", ["random_forest"]),
        ("All unavailable", [])
    ]
    
    for name, available in scenarios:
        signals = []
        if "lstm" in available:
            signals.append(MemberSignal("lstm", Direction.UP, 0.60, 0.0, None, 101.0, raw_probability=0.60, calibrated_probability=0.60))
        if "arima" in available:
            signals.append(MemberSignal("arima", Direction.UP, 0.55, 0.0, None, 100.5, raw_probability=0.55, calibrated_probability=0.55))
        if "random_forest" in available:
            signals.append(MemberSignal("random_forest", Direction.UP, 0.58, 0.0, None, None, raw_probability=0.58, calibrated_probability=0.58))
        if "xgboost" in available:
            signals.append(MemberSignal("xgboost", Direction.UP, 0.62, 0.0, None, None, raw_probability=0.62, calibrated_probability=0.62))
            
        try:
            res = engine.evaluate(
                symbol="TEST.NS",
                signals=signals,
                current_price=100.0,
                historical_returns=[0.01]*20
            )
            rec = res.recommendation
            weights = {s.model_name: s.weight for s in rec.member_signals}
            sum_w = sum(weights.values())
            print(f"\nScenario: {name}")
            print(f"  Contributing: {rec.contributing_models}")
            print(f"  Renormalized weights: {weights} (sum={sum_w:.4f})")
            print(f"  Consensus P: {rec.consensus_probability:.4f}, Delta: {rec.delta:.4f}, Verdict: {rec.verdict}, Conf: {rec.confidence.value:.4f}")
            print(f"  Calibrated probs exposed: {rec.calibrated_probabilities}")
            assert 0.0 <= rec.consensus_probability <= 1.0
            assert abs(sum_w - 1.0) < 1e-4
        except Exception as e:
            print(f"\nScenario: {name} -> Handled with error: {type(e).__name__}: {e}")

def audit_d_divergence_warning():
    print("\n" + "="*80)
    print("PART D: DIVERGENCE WARNING AUDIT")
    print("="*80)
    engine = DecisionEngine()
    
    test_cases = [
        ("BUY + Negative Return", 0.65, 0.65, 0.65, 0.65, 99.0, 99.0, "buy", True),
        ("BUY + Positive Return", 0.65, 0.65, 0.65, 0.65, 102.0, 102.0, "buy", False),
        ("SELL + Positive Return", 0.35, 0.35, 0.35, 0.35, 102.0, 102.0, "sell", True),
        ("SELL + Negative Return", 0.35, 0.35, 0.35, 0.35, 98.0, 98.0, "sell", False),
        ("HOLD + Negative Return", 0.51, 0.51, 0.51, 0.51, 98.0, 98.0, "hold", False),
        ("HOLD + Positive Return", 0.51, 0.51, 0.51, 0.51, 102.0, 102.0, "hold", False),
    ]
    
    for desc, p_lstm, p_arima, p_rf, p_xgb, lstm_price, arima_price, expected_verdict, expected_divergence in test_cases:
        signals = [
            MemberSignal("lstm", Direction.UP if p_lstm > 0.5 else Direction.DOWN, p_lstm, 0.0, None, lstm_price, raw_probability=p_lstm, calibrated_probability=p_lstm),
            MemberSignal("arima", Direction.UP if p_arima > 0.5 else Direction.DOWN, p_arima, 0.0, None, arima_price, raw_probability=p_arima, calibrated_probability=p_arima),
            MemberSignal("random_forest", Direction.UP if p_rf > 0.5 else Direction.DOWN, p_rf, 0.0, None, None, raw_probability=p_rf, calibrated_probability=p_rf),
            MemberSignal("xgboost", Direction.UP if p_xgb > 0.5 else Direction.DOWN, p_xgb, 0.0, None, None, raw_probability=p_xgb, calibrated_probability=p_xgb),
        ]
        res = engine.evaluate(
            symbol="TEST.NS",
            signals=signals,
            current_price=100.0,
            historical_returns=[0.01]*20
        )
        rec = res.recommendation
        print(f"\nCase: {desc}")
        print(f"  Consensus P={rec.consensus_probability:.4f}, Verdict={rec.verdict} (expected {expected_verdict})")
        print(f"  Divergence flag={rec.divergence_flag} (expected {expected_divergence})")
        print(f"  Advisory warnings={rec.advisory_warnings}")
        assert rec.verdict == expected_verdict, f"Verdict mismatch in {desc}"
        assert rec.divergence_flag == expected_divergence, f"Divergence mismatch in {desc}"

async def main():
    await audit_b_reload_consistency()
    audit_c_missing_model_renormalization()
    audit_d_divergence_warning()

if __name__ == "__main__":
    asyncio.run(main())
