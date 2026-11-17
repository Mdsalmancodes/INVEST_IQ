import sys
from pathlib import Path
print("--- 1. TEST SCRIPT STARTED ---", flush=True)

ROOT = Path("c:/md_salman/INVEST_IQ")
sys.path.insert(0, str(ROOT / "apps" / "ai-service"))

print("--- 2. Importing repositories and loader ---", flush=True)
from src.infrastructure.persistence.model_registry_repository import FileSystemModelRegistryRepository
from src.infrastructure.ml.model_registry.model_loader import ModelLoader

print("--- 3. Imports done ---", flush=True)
import asyncio
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

async def main():
    print("--- 4. Inside main() ---", flush=True)
    repo = FileSystemModelRegistryRepository(str(ROOT / "data" / "model_registry"))
    loader = ModelLoader(repo, str(ROOT / "data" / "models"), max_staleness_days=3650)

    for sym in ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]:
        print(f"\nChecking active models for {sym}:", flush=True)
        loaded = await loader.load_all_models(sym)
        for family, model in loaded.models.items():
            status = "[OK] LOADED" if model is not None else "[FAIL] NOT LOADED"
            vid = loaded.model_version_ids.get(family, "None")
            print(f"  [{family.upper()}]: {status} (version_id: {vid})", flush=True)

    print("\nAll checks completed successfully!", flush=True)

print("--- 5. Calling asyncio.run ---", flush=True)
asyncio.run(main())
