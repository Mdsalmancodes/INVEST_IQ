import asyncio
import json
import pandas as pd
from pathlib import Path

from src.infrastructure.ml.model_registry.file_system_model_registry_repository import FileSystemModelRegistryRepository
from src.infrastructure.ml.model_registry.model_loader import ModelLoader
from src.application.ml.decision_engine import DecisionEngine

async def run():
    df = pd.read_csv("data/reliance.ns_ohlcv.csv")
    df["bar_time"] = pd.to_datetime(df["bar_time"])
    df = df.set_index("bar_time").sort_index()
    if df.index.tz is not None:
        df.index = df.index.tz_convert(None)

    reg_repo = FileSystemModelRegistryRepository(storage_root="data/model_registry")
    loader = ModelLoader(artifact_root="data/models", model_registry_repository=reg_repo)
    loaded = await loader.load_all_models(symbol="RELIANCE.NS")

    engine = DecisionEngine(
        lstm=loaded.models.get("lstm"),
        arima=loaded.models.get("arima"),
        prophet=loaded.models.get("prophet"),
        random_forest=loaded.models.get("random_forest"),
        xgboost=loaded.models.get("xgboost"),
        finbert=None,
        model_version_ids=loaded.model_version_ids,
    )

    res = engine.decide(symbol="RELIANCE.NS", ohlcv=df)
    print("=" * 80)
    print("CURRENT PRODUCTION INFERENCE ON RELIANCE.NS:")
    print("=" * 80)
    print(f"Latest real close: {df['close'].iloc[-1]:.2f}")
    print(f"Verdict: {res.verdict}")
    print(f"Confidence: {res.confidence:.4f}")
    print(f"Price forecast 1d: {res.price_forecast_1d:.2f}")
    print(f"Price forecast 7d: {res.price_forecast_7d:.2f}")
    print(f"Price forecast 30d: {res.price_forecast_30d:.2f}")
    print("Member signals:")
    for s in res.signals:
        print(f"  {s.model_family:<15}: signal={s.signal:+.4f}, conf={s.confidence:.4f}, weight={s.weight:.4f}")
    print(f"Data quality: {res.data_quality}")
    print(f"Contributing models: {res.contributing_models}")
    print(f"Excluded: {res.excluded_models}")

if __name__ == "__main__":
    asyncio.run(run())
