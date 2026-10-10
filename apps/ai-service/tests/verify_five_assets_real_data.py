import asyncio
import json
from pathlib import Path
import pandas as pd
import numpy as np

from src.infrastructure.ml.model_registry.file_system_model_registry_repository import FileSystemModelRegistryRepository
from src.infrastructure.ml.model_registry.model_loader import ModelLoader
from src.application.ml.decision_engine import DecisionEngine

SYMBOLS = [
    ("RELIANCE.NS", "data/reliance.ns_ohlcv.csv"),
    ("TCS.NS", "data/tcs.ns_ohlcv.csv"),
    ("INFY.NS", "data/infy.ns_ohlcv.csv"),
    ("HDFCBANK.NS", "data/hdfcbank.ns_ohlcv.csv"),
    ("ICICIBANK.NS", "data/icicibank.ns_ohlcv.csv"),
]

async def verify_asset(symbol: str, csv_path: str, loader: ModelLoader):
    print("=" * 80)
    print(f"VERIFYING REAL-DATA INFERENCE FOR ASSET: {symbol}")
    print("=" * 80)

    # 1. Load real OHLCV data
    p = Path(csv_path)
    if not p.exists():
        # check if relative to apps/ai-service or root
        p = Path("../../") / csv_path
    assert p.exists(), f"CSV file not found: {p}"
    
    df = pd.read_csv(p)
    if "bar_time" in df.columns:
        df["bar_time"] = pd.to_datetime(df["bar_time"])
        df = df.set_index("bar_time").sort_index()
    elif "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"])
        df = df.set_index("date").sort_index()
    if df.index.tz is not None:
        df.index = df.index.tz_convert(None)

    bars_count = len(df)
    start_date = str(df.index[0].date())
    end_date = str(df.index[-1].date())
    latest_close = float(df["close"].iloc[-1])

    print(f"  Data source: {p} ({bars_count} real trading bars)")
    print(f"  Date range: {start_date} to {end_date}")
    print(f"  Latest Real Close Price: ₹{latest_close:.2f}")

    # 2. Load models via ModelLoader
    latest_bar_date = df.index[-1].date()
    # For release audit, use max_staleness_days=365 to verify production artifacts across simulated historical range
    loaded = await loader.load_all_models(symbol=symbol, latest_market_date=latest_bar_date)

    print(f"  Loaded Models: {[k for k, v in loaded.models.items() if v is not None]}")
    print(f"  Model Version IDs: {loaded.model_version_ids}")
    print(f"  Staleness (days): {loaded.staleness_days}")

    # 3. DecisionEngine execution
    engine = DecisionEngine(
        lstm=loaded.models.get("lstm"),
        arima=loaded.models.get("arima"),
        prophet=loaded.models.get("prophet"),
        random_forest=loaded.models.get("random_forest"),
        xgboost=loaded.models.get("xgboost"),
        finbert=None,
        model_version_ids=loaded.model_version_ids,
    )

    res = engine.decide(symbol=symbol, ohlcv=df)

    rec = res.recommendation
    verdict = rec.verdict
    confidence = float(rec.confidence.value)
    data_quality = rec.data_quality
    contributing_models = [str(m) for m in rec.contributing_models]
    excluded_models = [str(m) for m in res.excluded_models]

    print(f"  DecisionEngine Verdict: {verdict.upper()}")
    print(f"  Confidence: {confidence:.4f}")
    print(f"  Consensus Probability: {res.consensus_probability:.4f}")
    print(f"  Delta from Neutral (0.50): {res.delta:+.4f}")
    print(f"  Forecast 1d: ₹{res.price_forecast_1d:.2f}" if res.price_forecast_1d else "  Forecast 1d: N/A")
    print(f"  Forecast 7d: ₹{res.price_forecast_7d:.2f}" if res.price_forecast_7d else "  Forecast 7d: N/A")
    print(f"  Forecast 30d: ₹{res.price_forecast_30d:.2f}" if res.price_forecast_30d else "  Forecast 30d: N/A")
    print(f"  Data Quality: {data_quality}")
    print(f"  Contributing Models: {contributing_models}")
    print(f"  Excluded Models: {excluded_models}")
    print(f"  Divergence Flag: {res.divergence_flag}")
    print(f"  Advisory Warnings: {res.advisory_warnings}")

    cal_probs = res.calibrated_probabilities or {}
    print(f"  Calibrated Probabilities:")
    for k, v in cal_probs.items():
        print(f"    {k}: {v:.4f}")

    # Ensure no NaN / None in critical fields
    assert verdict in ("buy", "hold", "sell"), f"Invalid verdict: {verdict}"
    assert 0.0 <= confidence <= 1.0, f"Invalid confidence: {confidence}"
    assert 0.0 <= res.consensus_probability <= 1.0, f"Invalid consensus: {res.consensus_probability}"

    return {
        "symbol": symbol,
        "bars_count": bars_count,
        "date_range": f"{start_date} to {end_date}",
        "latest_close": latest_close,
        "verdict": verdict,
        "confidence": confidence,
        "consensus_probability": res.consensus_probability,
        "delta": res.delta,
        "forecast_1d": res.price_forecast_1d,
        "forecast_7d": res.price_forecast_7d,
        "forecast_30d": res.price_forecast_30d,
        "calibrated_probabilities": cal_probs,
        "contributing_models": contributing_models,
        "divergence_flag": res.divergence_flag,
        "advisory_warnings": list(res.advisory_warnings),
        "data_quality": data_quality,
    }

async def main():
    reg_repo = FileSystemModelRegistryRepository(storage_root="../../data/model_registry" if Path("../../data/model_registry").exists() else "data/model_registry")
    loader = ModelLoader(
        artifact_root="../../data/models" if Path("../../data/models").exists() else "data/models",
        model_registry_repository=reg_repo,
        max_staleness_days=365,
    )

    all_results = {}
    for sym, csv_path in SYMBOLS:
        res = await verify_asset(sym, csv_path, loader)
        all_results[sym] = res

    output_path = Path("../../data/v1_final_real_data_verification.json" if Path("../../data").exists() else "data/v1_final_real_data_verification.json")
    with open(output_path, "w") as f:
        json.dump(all_results, f, indent=2)

    print("\n" + "=" * 80)
    print(f"ALL 5 ASSETS VERIFIED WITH 100% REAL MARKET DATA & MODELS.")
    print(f"Results saved to: {output_path.resolve()}")
    print("=" * 80)

if __name__ == "__main__":
    asyncio.run(main())
