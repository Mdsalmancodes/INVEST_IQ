"""
Multi-Asset MPT Live Verification Script.

Tests the complete live stack:
- 1 asset: honest fallback (Optimization is None, rebalancing is empty)
- 2 assets: 2-asset MPT optimization, efficient frontier, suggested rebalancing
- 3+ assets: 3-asset MPT optimization, 25 frontier points, covariance matrix, max Sharpe portfolio, rebalancing recommendations
- Benchmark integration: Beta, Alpha, Treynor Ratio using real NIFTY 50 (^NSEI) historical data
"""

import sys
import httpx
import json
import subprocess
from datetime import datetime, timezone

CORE_API_URL = "http://localhost:8000"
USER_EMAIL = "test_user_a@investiq.test"
USER_PASSWORD = "Password123!"

def sql_exec(cmd):
    p = subprocess.run(
        ["docker", "exec", "investiq-postgres", "psql", "-U", "postgres", "-d", "investiq", "-t", "-A", "-c", cmd],
        capture_output=True, text=True
    )
    return p.stdout.strip()

def run():
    client = httpx.Client(base_url=CORE_API_URL, timeout=45.0)

    # 1. Login
    print("1. Authenticating test user...")
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": USER_EMAIL, "password": USER_PASSWORD}
    )
    if login_resp.status_code != 200:
        print(f"Login failed: {login_resp.status_code} - {login_resp.text}")
        sys.exit(1)
    
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("   Authenticated successfully.")

    # 2. Create Portfolio
    print("\n2. Creating Multi-Asset MPT Test Portfolio...")
    create_resp = client.post(
        "/api/v1/portfolios",
        json={
            "name": "Live Multi-Asset MPT Portfolio",
            "base_currency": "INR",
            "is_paper": True,
        },
        headers=headers,
    )
    if create_resp.status_code != 201:
        print(f"Portfolio creation failed: {create_resp.status_code} - {create_resp.text}")
        sys.exit(1)
    
    portfolio = create_resp.json()
    portfolio_id = portfolio["id"]
    print(f"   Created portfolio {portfolio_id}: {portfolio['name']}")

    # 3. Deposit Cash
    print("\n3. Depositing INR 500,000 cash...")
    dep_resp = client.post(
        f"/api/v1/portfolios/{portfolio_id}/transactions",
        json={
            "type": "deposit",
            "cash_amount": "500000.00",
            "executed_at": datetime.now(timezone.utc).isoformat(),
        },
        headers=headers,
    )
    assert dep_resp.status_code == 201, f"Deposit failed: {dep_resp.text}"
    print("   Deposit confirmed.")

    # 4. Fetch Real Instruments & Prices for TCS.NS, INFY.NS, RELIANCE.NS
    print("\n4. Fetching real instrument records and prices from database...")
    symbols = ["TCS.NS", "INFY.NS", "RELIANCE.NS"]
    instruments = {}
    for sym in symbols:
        inst_row = sql_exec(f"SELECT id, symbol, sector FROM instruments WHERE symbol = '{sym}';")
        assert inst_row, f"Instrument {sym} not found in DB"
        parts = inst_row.split("|")
        inst_id = parts[0]
        # Get real latest close price from ohlcv_bars
        latest_price_str = sql_exec(f"SELECT close FROM ohlcv_bars WHERE instrument_id = '{inst_id}' ORDER BY bar_time DESC LIMIT 1;")
        assert latest_price_str, f"No bar data for {sym}"
        price = float(latest_price_str)
        instruments[sym] = {
            "id": inst_id,
            "symbol": sym,
            "sector": parts[2] if len(parts) > 2 else "Unknown",
            "price": price
        }
        print(f"   {sym} (id={inst_id}): Real Market Price = INR {price:.2f}")

    # =========================================================================
    # STAGE 1: 1 ASSET (TCS.NS)
    # =========================================================================
    print("\n=======================================================")
    print("STAGE 1: 1 ASSET LIVE VERIFICATION (TCS.NS)")
    print("=======================================================")
    tcs = instruments["TCS.NS"]
    tcs_qty = 20.0
    buy1_resp = client.post(
        f"/api/v1/portfolios/{portfolio_id}/transactions",
        json={
            "type": "buy",
            "instrument_id": tcs["id"],
            "quantity": str(tcs_qty),
            "price": f"{tcs['price']:.2f}",
            "fees": "0.00",
            "executed_at": datetime.now(timezone.utc).isoformat(),
        },
        headers=headers,
    )
    assert buy1_resp.status_code == 201, f"Buy TCS failed: {buy1_resp.text}"
    print(f"   Bought {tcs_qty} TCS.NS @ INR {tcs['price']:.2f}")

    # Query Analytics & Recommendations
    ana1_resp = client.get(f"/api/v1/portfolios/{portfolio_id}/analytics", headers=headers)
    assert ana1_resp.status_code == 200, f"Analytics failed: {ana1_resp.text}"
    ana1 = ana1_resp.json()

    rec1_resp = client.get(f"/api/v1/portfolios/{portfolio_id}/recommendations", headers=headers)
    assert rec1_resp.status_code == 200, f"Recommendations failed: {rec1_resp.text}"
    rec1 = rec1_resp.json()

    rm1 = ana1.get("risk_metrics", {})
    print(f"   Analytics 1-Asset:")
    print(f"     Beta (vs ^NSEI):    {rm1.get('beta')}")
    print(f"     Alpha (vs ^NSEI):   {rm1.get('alpha_pct')}%")
    print(f"     Treynor Ratio:      {rm1.get('treynor_ratio')}")
    print(f"     Sharpe Ratio:       {rm1.get('sharpe_ratio')}")
    print(f"     Optimization:       {rec1.get('optimization')}")
    print(f"     Rebalancing count:  {len(rec1.get('suggested_rebalancing', []))}")

    # Honest behavior assertions for 1 asset
    assert rec1.get("optimization") is None, "Optimization must be None for 1 asset"
    assert len(rec1.get("suggested_rebalancing", [])) == 0, "No rebalancing suggestions for 1 asset"
    assert rm1.get("beta") is not None, "Beta must be computed for 1 asset against ^NSEI"
    assert rm1.get("alpha_pct") is not None, "Alpha must be computed for 1 asset against ^NSEI"
    assert rm1.get("treynor_ratio") is not None, "Treynor must be computed for 1 asset against ^NSEI"
    print("   >>> PASS: 1-Asset behavior is completely honest (optimization gracefully degraded, benchmark computed).")

    # =========================================================================
    # STAGE 2: 2 ASSETS (TCS.NS + INFY.NS)
    # =========================================================================
    print("\n=======================================================")
    print("STAGE 2: 2 ASSETS LIVE VERIFICATION (TCS.NS + INFY.NS)")
    print("=======================================================")
    infy = instruments["INFY.NS"]
    infy_qty = 40.0
    buy2_resp = client.post(
        f"/api/v1/portfolios/{portfolio_id}/transactions",
        json={
            "type": "buy",
            "instrument_id": infy["id"],
            "quantity": str(infy_qty),
            "price": f"{infy['price']:.2f}",
            "fees": "0.00",
            "executed_at": datetime.now(timezone.utc).isoformat(),
        },
        headers=headers,
    )
    assert buy2_resp.status_code == 201, f"Buy INFY failed: {buy2_resp.text}"
    print(f"   Bought {infy_qty} INFY.NS @ INR {infy['price']:.2f}")

    ana2_resp = client.get(f"/api/v1/portfolios/{portfolio_id}/analytics", headers=headers)
    assert ana2_resp.status_code == 200, f"Analytics failed: {ana2_resp.text}"
    ana2 = ana2_resp.json()

    rec2_resp = client.get(f"/api/v1/portfolios/{portfolio_id}/recommendations", headers=headers)
    assert rec2_resp.status_code == 200, f"Recommendations failed: {rec2_resp.text}"
    rec2 = rec2_resp.json()

    # Query full MPT optimization from AI service
    ai2_resp = httpx.post(
        "http://localhost:8001/api/v1/portfolio-intelligence/analyze",
        json={
            "holdings": [
                {"symbol": "TCS.NS", "quantity": 20.0, "market_value": 20.0 * tcs['price'], "sector": tcs['sector']},
                {"symbol": "INFY.NS", "quantity": 40.0, "market_value": 40.0 * infy['price'], "sector": infy['sector']},
            ],
            "benchmark_symbol": "^NSEI",
            "lookback_days": 400,
        },
        timeout=30.0
    )
    assert ai2_resp.status_code == 200, f"AI analyze failed: {ai2_resp.text}"
    ai2_data = ai2_resp.json()
    opt2 = ai2_data.get("optimization")

    rm2 = ana2.get("risk_metrics", {})
    assert opt2 is not None, "Optimization must succeed for 2 assets"
    print(f"   Analytics 2-Asset:")
    print(f"     Beta (vs ^NSEI):    {rm2.get('beta')}")
    print(f"     Alpha (vs ^NSEI):   {rm2.get('alpha_pct')}%")
    print(f"     Treynor Ratio:      {rm2.get('treynor_ratio')}")
    print(f"     Optimization Symbols: {opt2.get('symbols')}")
    print(f"     Frontier points:    {len(opt2.get('efficient_frontier', []))}")
    print(f"     Max Sharpe Weights: {opt2.get('max_sharpe_portfolio', {}).get('weights')}")
    print(f"     Rebalancing count:  {len(rec2.get('suggested_rebalancing', []))}")

    assert len(opt2.get("efficient_frontier", [])) >= 20, "Frontier must have >= 20 points"
    assert len(opt2.get("symbols", [])) == 2, "Symbols count must be 2"
    assert len(rec2.get("suggested_rebalancing", [])) == 2, "Rebalancing suggestions must exist for both assets"
    print("   >>> PASS: 2-Asset MPT flow verified successfully.")

    # =========================================================================
    # STAGE 3: 3+ ASSETS (TCS.NS + INFY.NS + RELIANCE.NS)
    # =========================================================================
    print("\n=======================================================")
    print("STAGE 3: 3+ ASSETS LIVE VERIFICATION (TCS.NS + INFY.NS + RELIANCE.NS)")
    print("=======================================================")
    rel = instruments["RELIANCE.NS"]
    rel_qty = 30.0
    buy3_resp = client.post(
        f"/api/v1/portfolios/{portfolio_id}/transactions",
        json={
            "type": "buy",
            "instrument_id": rel["id"],
            "quantity": str(rel_qty),
            "price": f"{rel['price']:.2f}",
            "fees": "0.00",
            "executed_at": datetime.now(timezone.utc).isoformat(),
        },
        headers=headers,
    )
    assert buy3_resp.status_code == 201, f"Buy RELIANCE failed: {buy3_resp.text}"
    print(f"   Bought {rel_qty} RELIANCE.NS @ INR {rel['price']:.2f}")

    ana3_resp = client.get(f"/api/v1/portfolios/{portfolio_id}/analytics", headers=headers)
    assert ana3_resp.status_code == 200, f"Analytics failed: {ana3_resp.text}"
    ana3 = ana3_resp.json()

    rec3_resp = client.get(f"/api/v1/portfolios/{portfolio_id}/recommendations", headers=headers)
    assert rec3_resp.status_code == 200, f"Recommendations failed: {rec3_resp.text}"
    rec3 = rec3_resp.json()

    # Query full MPT optimization from AI service
    ai3_resp = httpx.post(
        "http://localhost:8001/api/v1/portfolio-intelligence/analyze",
        json={
            "holdings": [
                {"symbol": "TCS.NS", "quantity": 20.0, "market_value": 20.0 * tcs['price'], "sector": tcs['sector']},
                {"symbol": "INFY.NS", "quantity": 40.0, "market_value": 40.0 * infy['price'], "sector": infy['sector']},
                {"symbol": "RELIANCE.NS", "quantity": 30.0, "market_value": 30.0 * rel['price'], "sector": rel['sector']},
            ],
            "benchmark_symbol": "^NSEI",
            "lookback_days": 400,
        },
        timeout=30.0
    )
    assert ai3_resp.status_code == 200, f"AI analyze failed: {ai3_resp.text}"
    ai3_data = ai3_resp.json()
    opt3 = ai3_data.get("optimization")

    rm3 = ana3["risk_metrics"]
    rebal3 = rec3.get("suggested_rebalancing", [])

    print(f"\n   === 3-ASSET ANALYTICS HUD ===")
    print(f"     Beta (vs ^NSEI):    {rm3.get('beta')}")
    print(f"     Alpha (vs ^NSEI):   {rm3.get('alpha_pct')}%")
    print(f"     Treynor Ratio:      {rm3.get('treynor_ratio')}")
    print(f"     Sharpe Ratio:       {rm3.get('sharpe_ratio')}")
    print(f"     Sortino Ratio:      {rm3.get('sortino_ratio')}")
    print(f"     Annual Volatility:  {rm3.get('volatility_pct')}%")
    print(f"     Max Drawdown:       {rm3.get('max_drawdown_pct')}%")
    print(f"     VaR (95%):          {rm3.get('var_95_pct')}%")
    print(f"     CVaR (95%):         {rm3.get('cvar_95_pct')}%")

    print(f"\n   === 3-ASSET MPT OPTIMIZATION ===")
    print(f"     Symbols: {opt3.get('symbols')}")
    print(f"     Covariance Matrix rows: {len(opt3.get('covariance_matrix', []))}")
    print(f"     Expected Returns: {opt3.get('expected_returns')}")
    print(f"     Efficient Frontier points: {len(opt3.get('efficient_frontier', []))}")
    print(f"     Max Sharpe Portfolio: {opt3.get('max_sharpe_portfolio')}")
    print(f"     Min Volatility Portfolio: {opt3.get('min_volatility_portfolio')}")

    print(f"\n   === SUGGESTED REBALANCING (FRONTEND READY) ===")
    for reb in rebal3:
        print(f"     {reb['symbol']}: current={reb['current_weight_pct']:.1f}%, target={reb['suggested_weight_pct']:.1f}%, delta={reb['weight_delta_pct']:.1f}%")

    # Assertions
    assert rm3.get("beta") is not None, "Beta must be calculated with real ^NSEI"
    assert rm3.get("alpha_pct") is not None, "Alpha must be calculated with real ^NSEI"
    assert rm3.get("treynor_ratio") is not None, "Treynor must be calculated with real ^NSEI"
    assert opt3 is not None, "Optimization must succeed for 3 assets"
    assert len(opt3.get("symbols", [])) == 3, "3 symbols expected in optimization"
    assert len(opt3.get("efficient_frontier", [])) == 25, "25 risk/return frontier points expected"
    assert len(rebal3) == 3, "Rebalancing recommendations for all 3 assets expected"

    print("\n   >>> PASS: 3-Asset live verification completely successful!")
    print(f"\nPORTFOLIO ID FOR BROWSER VERIFICATION: {portfolio_id}")

if __name__ == "__main__":
    run()
