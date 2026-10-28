import os
import shutil
import json
from pathlib import Path

ROOT = Path("c:/md_salman/INVEST_IQ")
SOURCE_MODELS = ROOT / "data" / "models"
DEST_MODELS = ROOT / "apps" / "ai-service" / "data" / "models"

SOURCE_REGISTRY = ROOT / "data" / "model_registry"
DEST_REGISTRY = ROOT / "apps" / "ai-service" / "data" / "model_registry"

print("1. Syncing models from", SOURCE_MODELS, "to", DEST_MODELS)
for family_dir in SOURCE_MODELS.iterdir():
    if not family_dir.is_dir():
        continue
    family_name = family_dir.name
    dest_family_dir = DEST_MODELS / family_name
    dest_family_dir.mkdir(parents=True, exist_ok=True)
    
    for symbol_dir in family_dir.iterdir():
        if symbol_dir.is_dir():
            dest_symbol_dir = dest_family_dir / symbol_dir.name
            dest_symbol_dir.mkdir(parents=True, exist_ok=True)
            for item in symbol_dir.iterdir():
                if item.is_file():
                    dest_file = dest_symbol_dir / item.name
                    if not dest_file.exists() or dest_file.stat().st_size != item.stat().st_size:
                        shutil.copy2(item, dest_file)
                        print(f"Copied model artifact: {family_name}/{symbol_dir.name}/{item.name}")
        elif symbol_dir.is_file() and symbol_dir.name.endswith(".json"):
            # Some families had json in family dir
            dest_file = dest_family_dir / symbol_dir.name
            if not dest_file.exists():
                shutil.copy2(symbol_dir, dest_file)

print("\n2. Syncing model registry from", SOURCE_REGISTRY, "to", DEST_REGISTRY)
for family_dir in SOURCE_REGISTRY.iterdir():
    if not family_dir.is_dir():
        continue
    family_name = family_dir.name
    dest_family_dir = DEST_REGISTRY / family_name
    dest_family_dir.mkdir(parents=True, exist_ok=True)
    
    for json_file in family_dir.glob("*.json"):
        dest_file = dest_family_dir / json_file.name
        try:
            with open(json_file, "r") as f:
                data = json.load(f)
            # Make sure artifact_location points to a valid path or local path
            art_loc = data.get("artifact_location", "")
            # Ensure it can be resolved both locally in apps/ai-service and in root
            # Let's save clean json
            with open(dest_file, "w") as f:
                json.dump(data, f, indent=2)
            print(f"Synced registry entry: {family_name}/{json_file.name} for symbol {data.get('symbol')}")
        except Exception as e:
            print(f"Error copying {json_file.name}: {e}")

print("\nModel sync complete.")
