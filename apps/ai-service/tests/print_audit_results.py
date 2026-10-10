import json
from pathlib import Path
import numpy as np

p = Path("data/phase11_audit_results.json")
data = json.loads(p.read_text())
metrics = data["metrics"]
symbols = list(metrics.keys())

keys = list(metrics[symbols[0]].keys())

print("=" * 115)
print("PHASE 11 AUDIT: PLATT CALIBRATION & TIME-SERIES VOLATILITY COMPARISON (AGGREGATE ACROSS 5 STOCKS)")
print("=" * 115)

fmt = "{:<22} | {:<8} | {:<8} | {:<8} | {:<8} | {:<8}"
print(fmt.format("Model / Variant", "Brier", "LogLoss", "ECE%", "Mean P", "Std P"))
print("-" * 75)

for k in keys:
    briers = [metrics[s][k]["brier"] for s in symbols]
    lls = [metrics[s][k]["log_loss"] for s in symbols]
    eces = [metrics[s][k]["ece"] * 100 for s in symbols]
    mean_ps = [metrics[s][k]["mean_p"] for s in symbols]
    std_ps = [metrics[s][k]["std_p"] for s in symbols]
    
    print(fmt.format(
        k,
        f"{np.mean(briers):.4f}",
        f"{np.mean(lls):.4f}",
        f"{np.mean(eces):.2f}%",
        f"{np.mean(mean_ps):.4f}",
        f"{np.mean(std_ps):.4f}",
    ))

print("\n" + "=" * 115)
print("PER-STOCK BREAKDOWN")
print("=" * 115)
for s in symbols:
    print(f"\n--- {s} ---")
    for k in keys:
        m = metrics[s][k]
        print(f"  {k:<20} | Brier: {m['brier']:.4f} | LL: {m['log_loss']:.4f} | ECE: {m['ece']*100:.2f}% | Mean: {m['mean_p']:.4f} | Std: {m['std_p']:.4f}")
