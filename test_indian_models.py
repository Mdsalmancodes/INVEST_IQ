import sys
from pathlib import Path

ROOT = Path("c:/md_salman/INVEST_IQ")
sys.path.insert(0, str(ROOT / "apps" / "ai-service"))

from src.infrastructure.persistence.model_registry_repository import FileSystemModelRegistryRepository
from src.infrastructure.ml.model_registry.model_loader import ModelLoader

import asyncio

async def main():
    repo = FileSystemModelRegistryRepository(str(ROOT / "data" / "model_registry"))
    loader = ModelLoader(repo, str(ROOT / "data" / "models"), max_staleness_days=3650)

    for sym in ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]:
        print(f"\nChecking active models for {sym}:")
        loaded = await loader.load_all_models(sym)
        for family, model in loaded.models.items():
            status = "[OK] LOADED" if model is not None else "[FAIL] NOT LOADED"
            vid = loaded.model_version_ids.get(family, "None")
            print(f"  [{family.upper()}]: {status} (version_id: {vid})")

    print("\nAll checks completed successfully!")

asyncio.run(main())
