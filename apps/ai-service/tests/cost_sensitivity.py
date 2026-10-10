import json
from pathlib import Path
import numpy as np

p = Path("data/phase10_multi_asset_results.json")
data = json.loads(p.read_text())
symbols = ['RELIANCE.NS', 'TCS.NS', 'INFY.NS', 'HDFCBANK.NS', 'ICICIBANK.NS']

# Transaction cost sensitivity for Calibrated Consensus (+/-0.10) vs Production DecisionEngine
# Let's inspect trades count and impact of 10 bps (0.10%) and 20 bps (0.20%) slippage/commission per turn
costs = [0.0, 0.0005, 0.0010, 0.0020] # 0 bps, 5 bps, 10 bps, 20 bps

print("================================================================================")
print("TRANSACTION COST SENSITIVITY (Aggregate Cumulative Return across 5 stocks)")
print("================================================================================")

for cost in costs:
    # Production Engine
    prod_trades = data["aggregate"]["architectures"]["A. Current Production DecisionEngine"]["n_buy"] + data["aggregate"]["architectures"]["A. Current Production DecisionEngine"]["n_sell"]
    prod_gross_ret = data["aggregate"]["architectures"]["A. Current Production DecisionEngine"]["cum_strategy_return"]
    prod_net_ret = prod_gross_ret - (prod_trades * cost * 100.0 / 5.0) # per stock basis
    
    # Calibrated +/-0.10
    cal_cov = data["aggregate"]["threshold_sensitivity"]["Threshold +/-0.10"]["coverage"]
    cal_trades = int(round(900 * cal_cov / 100.0))
    cal_gross_ret = data["aggregate"]["threshold_sensitivity"]["Threshold +/-0.10"]["cum_return"]
    cal_net_ret = cal_gross_ret - (cal_trades * cost * 100.0 / 5.0)

    print(f"Cost: {cost*10000:>4.0f} bps | Prod Gross: {prod_gross_ret:>6.2f}% -> Net: {prod_net_ret:>6.2f}% (Trades: {prod_trades}) | Calib-0.10 Gross: {cal_gross_ret:>6.2f}% -> Net: {cal_net_ret:>6.2f}% (Trades: {cal_trades})")
