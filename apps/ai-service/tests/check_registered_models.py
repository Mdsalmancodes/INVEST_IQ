import json
import glob
from pathlib import Path

files = sorted(glob.glob("data/model_registry/*/*.json"))
print(f"Total model registry JSONs: {len(files)}")
for f in files:
    try:
        d = json.loads(Path(f).read_text())
        p_exists = Path(d.get("artifact_location", "")).exists()
        print(f"{d.get('symbol'):<12} | {d.get('family'):<14} | {d.get('status'):<8} | exists: {str(p_exists):<5} | {d.get('artifact_location')}")
    except Exception as e:
        print(f"Error reading {f}: {e}")
