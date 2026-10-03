import json
import urllib.request
import urllib.error
import subprocess
import time
from decimal import Decimal

BASE_URL = "http://localhost:8000"
AI_URL = "http://localhost:8001"

results = []

def record(name, status, details):
    results.append({"name": name, "status": status, "details": details})
    symbol = "[OK]" if status == "PASS" else "[FAIL]" if status == "FAIL" else "[WARN]"
    print(f"\n{symbol} [{status}] {name}")
    for k, v in details.items():
        print(f"   {k}: {v}")

def api_call(endpoint, method="GET", body=None, token=None):
    url = f"{BASE_URL}{endpoint}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            content = resp.read().decode("utf-8")
            return resp.status, json.loads(content) if content else None
    except urllib.error.HTTPError as e:
        content = e.read().decode("utf-8")
        try:
            parsed = json.loads(content)
        except:
            parsed = content
        return e.code, parsed

def sql_exec(cmd):
    p = subprocess.run(
        ["docker", "exec", "investiq-postgres", "psql", "-U", "postgres", "-d", "investiq", "-t", "-A", "-c", cmd],
        capture_output=True, text=True
    )
    return p.stdout.strip()

print("==================================================")
print("INVEST IQ LIVE PORTFOLIO END-TO-END VERIFICATION")
print("==================================================")

# 1. Setup Test Users
user_a_email = "test_user_a@investiq.test"
user_b_email = "test_user_b@investiq.test"
password = "Password123!"

for u_email in [user_a_email, user_b_email]:
    status, resp = api_call("/api/v1/auth/register", method="POST", body={
        "email": u_email,
        "password": password,
        "full_name": "Test User"
    })
    # Verify email directly in DB
    sql_exec(f"UPDATE users SET email_verified_at = now() WHERE email = '{u_email}';")

# 2. Login User A
s_a, r_a = api_call("/api/v1/auth/login", method="POST", body={"email": user_a_email, "password": password})
token_a = r_a.get("access_token")
record("User A Authentication", "PASS" if s_a == 200 and token_a else "FAIL", {"status_code": s_a, "email": user_a_email})

# Login User B
s_b, r_b = api_call("/api/v1/auth/login", method="POST", body={"email": user_b_email, "password": password})
token_b = r_b.get("access_token")
record("User B Authentication", "PASS" if s_b == 200 and token_b else "FAIL", {"status_code": s_b, "email": user_b_email})

# 3. Create Portfolio
s_p, r_p = api_call("/api/v1/portfolios", method="POST", body={
    "name": "INVEST IQ Test Portfolio",
    "base_currency": "USD",
    "is_paper": True
}, token=token_a)

portfolio_id = r_p.get("id") if s_p == 201 else None
record("Create Portfolio", "PASS" if s_p == 201 and portfolio_id else "FAIL", {
    "status_code": s_p,
    "portfolio_id": portfolio_id,
    "name": r_p.get("name") if r_p else None
})

# 4. Search Real Instrument
s_s, r_s = api_call("/api/v1/instruments/search?q=AAPL", method="GET")
aapl_inst = next((item for item in r_s.get("items", []) if item.get("symbol") == "AAPL"), None) if r_s else None
record("Search Real Instrument (AAPL)", "PASS" if aapl_inst else "FAIL", {
    "symbol": aapl_inst.get("symbol") if aapl_inst else None,
    "instrument_id": aapl_inst.get("id") if aapl_inst else None,
    "exchange": aapl_inst.get("exchange") if aapl_inst else None
})
inst_id = aapl_inst.get("id")

# 5. Deposit Cash ($10,000.00)
s_dep, r_dep = api_call(f"/api/v1/portfolios/{portfolio_id}/transactions", method="POST", body={
    "type": "deposit",
    "cash_amount": "10000.00",
    "executed_at": "2026-09-26T06:00:00Z"
}, token=token_a)
record("Initial Cash Deposit ($10,000)", "PASS" if s_dep == 201 else "FAIL", {"status_code": s_dep, "transaction_id": r_dep.get("id") if r_dep else None})

# 6. First BUY: 10 shares @ $150.00, fee $5.00
s_b1, r_b1 = api_call(f"/api/v1/portfolios/{portfolio_id}/transactions", method="POST", body={
    "type": "buy",
    "instrument_id": inst_id,
    "quantity": "10",
    "price": "150.00",
    "fees": "5.00",
    "executed_at": "2026-09-26T06:10:00Z"
}, token=token_a)
tx1_id = r_b1.get("id") if s_b1 == 201 else None

# Verify persistence in Postgres
db_tx1 = sql_exec(f"SELECT type, quantity, price, fees FROM transactions WHERE id = '{tx1_id}';")
record("First BUY (10 shares @ $150.00)", "PASS" if s_b1 == 201 and db_tx1 else "FAIL", {
    "status_code": s_b1,
    "tx_id": tx1_id,
    "postgres_row": db_tx1
})

# 7. Verify Holding & Real Market Valuation
s_h1, r_h1 = api_call(f"/api/v1/portfolios/{portfolio_id}/holdings", method="GET", token=token_a)
s_sum1, r_sum1 = api_call(f"/api/v1/portfolios/{portfolio_id}/summary", method="GET", token=token_a)

h1 = r_h1.get("items", [])[0] if r_h1 and r_h1.get("items") else {}
summary_h1 = r_sum1.get("holdings", [])[0] if r_sum1 and r_sum1.get("holdings") else {}

# Verify real market price source from quote endpoint
s_q, r_q = api_call(f"/api/v1/instruments/AAPL/quote", method="GET")
live_market_price = r_q.get("price")
price_source = r_q.get("source")

record("Holdings & Real Market Price Trace", "PASS" if summary_h1.get("current_price") else "FAIL", {
    "quantity": summary_h1.get("quantity"),
    "average_buy_price": summary_h1.get("average_buy_price"),
    "current_market_price": summary_h1.get("current_price"),
    "market_value": summary_h1.get("market_value"),
    "unrealized_gain": summary_h1.get("unrealized_gain"),
    "price_feed_source": price_source,
    "live_quote_match": summary_h1.get("current_price") == live_market_price,
    "cash_balance": r_sum1.get("cash_balance")
})

# 8. Second BUY: 10 shares @ $200.00, fee $5.00
# Mathematical cost basis calculation:
# Buy 1: (10 * 150) + 5 = 1505
# Buy 2: (10 * 200) + 5 = 2005
# Total Invested: 3510 for 20 shares => Weighted Average Cost = 3510 / 20 = 175.50
s_b2, r_b2 = api_call(f"/api/v1/portfolios/{portfolio_id}/transactions", method="POST", body={
    "type": "buy",
    "instrument_id": inst_id,
    "quantity": "10",
    "price": "200.00",
    "fees": "5.00",
    "executed_at": "2026-09-26T06:20:00Z"
}, token=token_a)

s_sum2, r_sum2 = api_call(f"/api/v1/portfolios/{portfolio_id}/summary", method="GET", token=token_a)
summary_h2 = r_sum2.get("holdings", [])[0] if r_sum2 and r_sum2.get("holdings") else {}

expected_avg_cost = "175.50000000"
actual_avg_cost = summary_h2.get("average_buy_price")
record("Second BUY & Weighted Avg Cost (10@150 + 10@200 = 20@175.50)", "PASS" if actual_avg_cost == expected_avg_cost else "FAIL", {
    "shares_total": summary_h2.get("quantity"),
    "expected_avg_cost": expected_avg_cost,
    "actual_avg_cost": actual_avg_cost,
    "invested_amount": r_sum2.get("total_investment"),
    "cash_balance": r_sum2.get("cash_balance")
})

# 9. Partial SELL: 5 shares @ $250.00, fee $5.00
# Mathematical Realized Gain calculation:
# Cost of 5 shares = 5 * 175.50 = 877.50
# Net proceeds = (5 * 250) - 5 fee = 1245.00
# Realized Gain = 1245.00 - 877.50 = 367.50
# Remaining shares = 15
# Remaining cost basis = 15 * 175.50 = 2632.50
s_sell, r_sell = api_call(f"/api/v1/portfolios/{portfolio_id}/transactions", method="POST", body={
    "type": "sell",
    "instrument_id": inst_id,
    "quantity": "5",
    "price": "250.00",
    "fees": "5.00",
    "executed_at": "2026-09-26T06:30:00Z"
}, token=token_a)

s_sum3, r_sum3 = api_call(f"/api/v1/portfolios/{portfolio_id}/summary", method="GET", token=token_a)
summary_h3 = r_sum3.get("holdings", [])[0] if r_sum3 and r_sum3.get("holdings") else {}

expected_realized = "367.50000000"
actual_realized = r_sum3.get("realized_gain")
remaining_qty = summary_h3.get("quantity")
record("Partial SELL (Sell 5 shares @ $250.00)", "PASS" if actual_realized == expected_realized and remaining_qty == "15.00000000" else "FAIL", {
    "remaining_quantity": remaining_qty,
    "expected_realized_pnl": expected_realized,
    "actual_realized_pnl": actual_realized,
    "remaining_avg_cost": summary_h3.get("average_buy_price"),
    "cash_balance": r_sum3.get("cash_balance")
})

# 10. DEPOSIT and WITHDRAWAL testing
s_dep2, _ = api_call(f"/api/v1/portfolios/{portfolio_id}/transactions", method="POST", body={
    "type": "deposit",
    "cash_amount": "5000.00",
    "executed_at": "2026-09-26T06:40:00Z"
}, token=token_a)
s_wth, _ = api_call(f"/api/v1/portfolios/{portfolio_id}/transactions", method="POST", body={
    "type": "withdrawal",
    "cash_amount": "2000.00",
    "executed_at": "2026-09-26T06:45:00Z"
}, token=token_a)

s_sum4, r_sum4 = api_call(f"/api/v1/portfolios/{portfolio_id}/summary", method="GET", token=token_a)
# Cash after partial sell was 7730.00 + 5000 - 2000 = 10730.00
record("Deposit ($5,000) & Withdrawal ($2,000)", "PASS" if s_dep2 == 201 and s_wth == 201 else "FAIL", {
    "cash_balance": r_sum4.get("cash_balance"),
    "total_portfolio_value": r_sum4.get("total_portfolio_value")
})

# 11. Allocation & Concentration
s_alloc, r_alloc = api_call(f"/api/v1/portfolios/{portfolio_id}/allocation", method="GET", token=token_a)
record("Portfolio Allocation & Concentration", "PASS" if s_alloc == 200 and r_alloc.get("holdings") else "FAIL", {
    "status_code": s_alloc,
    "total_value": r_alloc.get("total_value") if r_alloc else None,
    "cash_allocation_pct": r_alloc.get("cash_allocation_pct") if r_alloc else None,
    "sectors_count": r_alloc.get("number_of_sectors") if r_alloc else None,
    "top_holdings_concentration_pct": r_alloc.get("top_holdings_concentration_pct") if r_alloc else None
})

# 12. Quantitative Risk Analytics
s_an, r_an = api_call(f"/api/v1/portfolios/{portfolio_id}/analytics", method="GET", token=token_a)
record("Quantitative Risk Analytics HUD", "PASS" if s_an == 200 else "FAIL", {
    "status_code": s_an,
    "analytics_status": r_an.get("status") if r_an else None,
    "risk_profile": r_an.get("risk_profile") if r_an else None,
    "risk_metrics": r_an.get("risk_metrics") if r_an else None,
    "message": r_an.get("message") if r_an else None
})

# 13. AI Recommendations Flow
s_rec, r_rec = api_call(f"/api/v1/portfolios/{portfolio_id}/recommendations", method="GET", token=token_a)
record("AI Decision Engine Recommendations", "PASS" if s_rec == 200 else "FAIL", {
    "status_code": s_rec,
    "recommendation_status": r_rec.get("status") if r_rec else None,
    "overall_verdict": r_rec.get("overall_verdict") if r_rec else None,
    "recommendations_count": len(r_rec.get("recommendations", [])) if r_rec else 0,
    "suggested_rebalancing": r_rec.get("suggested_rebalancing") if r_rec else [],
    "message": r_rec.get("message") if r_rec else None
})

# 14. Authorization Verification (User B attempts to access User A's portfolio)
s_unauth_get, r_unauth_get = api_call(f"/api/v1/portfolios/{portfolio_id}", method="GET", token=token_b)
s_unauth_tx, r_unauth_tx = api_call(f"/api/v1/portfolios/{portfolio_id}/transactions", method="POST", body={
    "type": "deposit",
    "cash_amount": "100.00",
    "executed_at": "2026-09-26T06:50:00Z"
}, token=token_b)
s_unauth_summary, _ = api_call(f"/api/v1/portfolios/{portfolio_id}/summary", method="GET", token=token_b)

auth_pass = (s_unauth_get in [403, 404]) and (s_unauth_tx in [403, 404]) and (s_unauth_summary in [403, 404])
record("Authorization Isolation (User B cross-tenant check)", "PASS" if auth_pass else "FAIL", {
    "get_portfolio_status": s_unauth_get,
    "add_transaction_status": s_unauth_tx,
    "get_summary_status": s_unauth_summary,
    "detail_response": r_unauth_get
})

# 15. Failure Testing
# A. Invalid Portfolio ID
s_inv_p, r_inv_p = api_call("/api/v1/portfolios/00000000-0000-0000-0000-000000000000", method="GET", token=token_a)
# B. Invalid Instrument ID
s_inv_inst, r_inv_inst = api_call(f"/api/v1/portfolios/{portfolio_id}/transactions", method="POST", body={
    "type": "buy",
    "instrument_id": "00000000-0000-0000-0000-000000000000",
    "quantity": "5",
    "price": "100.00",
    "executed_at": "2026-09-26T06:55:00Z"
}, token=token_a)
# C. Selling more shares than owned (owning 15, selling 500)
s_oversell, r_oversell = api_call(f"/api/v1/portfolios/{portfolio_id}/transactions", method="POST", body={
    "type": "sell",
    "instrument_id": inst_id,
    "quantity": "500",
    "price": "100.00",
    "executed_at": "2026-09-26T06:56:00Z"
}, token=token_a)

fail_tests_pass = (s_inv_p == 404) and (s_oversell in [400, 422])
record("Failure / Edge Case Handling", "PASS" if fail_tests_pass else "FAIL", {
    "nonexistent_portfolio_status": s_inv_p,
    "invalid_instrument_status": s_inv_inst,
    "overselling_shares_status": s_oversell,
    "oversell_error_message": r_oversell.get("detail") if isinstance(r_oversell, dict) else r_oversell
})

print("\n==================================================")
print("VERIFICATION COMPLETED")
print("==================================================")
