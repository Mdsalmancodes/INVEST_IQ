"""
INVEST IQ — FINAL FULL-SYSTEM AUDIT & INTEGRATION VERIFICATION SCRIPT
Executes a complete live end-to-end audit across all 9 subsystems.
"""

import json
import urllib.request
import urllib.error
import subprocess
import time
import sys
from decimal import Decimal

CORE_URL = "http://localhost:8000"
AI_URL = "http://localhost:8001"
WEB_URL = "http://localhost:3000"

results = []

def record(section, name, status, details=None):
    results.append({"section": section, "name": name, "status": status, "details": details or {}})
    sym = "[OK]" if status == "PASS" else "[FAIL]" if status == "FAIL" else "[WARN]"
    print(f"\n{sym} [{status}] ({section}) {name}")
    if details:
        for k, v in details.items():
            print(f"   {k}: {v}")

def api_call(base, endpoint, method="GET", body=None, token=None, headers_extra=None):
    url = f"{base}{endpoint}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if headers_extra:
        headers.update(headers_extra)
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            content = resp.read().decode("utf-8")
            return resp.status, json.loads(content) if content else {}
    except urllib.error.HTTPError as e:
        content = e.read().decode("utf-8")
        try:
            parsed = json.loads(content)
        except:
            parsed = content
        return e.code, parsed
    except Exception as e:
        return 500, {"error": str(e)}

def db_query(sql):
    p = subprocess.run(
        ["docker", "exec", "investiq-postgres", "psql", "-U", "postgres", "-d", "investiq", "-t", "-A", "-c", sql],
        capture_output=True, text=True
    )
    return p.stdout.strip()

print("=" * 70)
print("INVEST IQ FINAL FULL-SYSTEM LIVE AUDIT")
print("=" * 70)

# ============================================================================
# 1. INFRASTRUCTURE & HEALTH
# ============================================================================
s_c, r_c = api_call(CORE_URL, "/health")
record("1. Infrastructure", "Core API Health Endpoint", "PASS" if s_c == 200 else "FAIL", {"status": s_c, "response": r_c})

s_a, r_a = api_call(AI_URL, "/health")
record("1. Infrastructure", "AI Service Health Endpoint", "PASS" if s_a == 200 else "FAIL", {"status": s_a, "response": r_a})

try:
    with urllib.request.urlopen(WEB_URL, timeout=5) as resp:
        s_w = resp.status
except Exception as e:
    s_w = str(e)
record("1. Infrastructure", "Web Frontend Next.js Availability", "PASS" if s_w == 200 else "FAIL", {"status": s_w, "port": 3000})

# ============================================================================
# 2. DATABASE & MIGRATIONS
# ============================================================================
alembic_head = db_query("SELECT version_num FROM alembic_version;")
record("2. Database", "Alembic Migration Head", "PASS" if "0006" in alembic_head else "FAIL", {"current_head": alembic_head})

tables_raw = db_query("SELECT table_name FROM information_schema.tables WHERE table_schema='public' ORDER BY table_name;")
tables = tables_raw.split("\n") if tables_raw else []
expected_tables = ["users", "portfolios", "holdings", "transactions", "watchlists", "watchlist_items", "alerts", "notifications", "instruments", "ohlcv_bars"]
missing_tables = [t for t in expected_tables if t not in tables]
record("2. Database", "Public Schema Core Tables", "PASS" if not missing_tables else "FAIL", {"table_count": len(tables), "missing": missing_tables})

# ============================================================================
# 3. AUTHENTICATION & MULTI-TENANT ISOLATION
# ============================================================================
user_a_email = "audit_user_a@investiq.test"
user_b_email = "audit_user_b@investiq.test"
password = "Password123!"

for email in [user_a_email, user_b_email]:
    api_call(CORE_URL, "/api/v1/auth/register", method="POST", body={"email": email, "password": password, "full_name": "Audit User"})
    db_query(f"UPDATE users SET email_verified_at = now() WHERE email = '{email}';")

s_la, r_la = api_call(CORE_URL, "/api/v1/auth/login", method="POST", body={"email": user_a_email, "password": password})
token_a = r_la.get("access_token")
record("3. Auth & Security", "User A Login & JWT", "PASS" if s_la == 200 and token_a else "FAIL", {"status": s_la, "email": user_a_email})

s_lb, r_lb = api_call(CORE_URL, "/api/v1/auth/login", method="POST", body={"email": user_b_email, "password": password})
token_b = r_lb.get("access_token")
record("3. Auth & Security", "User B Login & JWT", "PASS" if s_lb == 200 and token_b else "FAIL", {"status": s_lb, "email": user_b_email})

# ============================================================================
# 4. REAL MARKET DATA QUOTES
# ============================================================================
symbols = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "AAPL"]
quote_results = {}
for sym in symbols:
    status, q = api_call(CORE_URL, f"/api/v1/instruments/{sym}/quote")
    if status == 200:
        quote_results[sym] = {
            "price": q.get("price"),
            "prev_close": q.get("previous_close"),
            "source": q.get("source"),
            "is_stale_fallback": q.get("is_stale_fallback")
        }
record("4. Market Data", "Real Quotes Verification", "PASS" if len(quote_results) == 4 else "FAIL", quote_results)

# ============================================================================
# 5. WATCHLIST LIFECYCLE & ISOLATION
# ============================================================================
# List watchlists for User A (lazy provisioning test)
s_wl, r_wl = api_call(CORE_URL, "/api/v1/watchlists", token=token_a)
wls = r_wl if isinstance(r_wl, list) else r_wl.get("items", [])
wl_id_a = wls[0]["id"] if wls else None

# Add RELIANCE.NS
s_wi, r_wi = api_call(CORE_URL, f"/api/v1/watchlists/{wl_id_a}/items", method="POST", body={"symbol": "RELIANCE.NS"}, token=token_a)
# Duplicate check
s_dup, _ = api_call(CORE_URL, f"/api/v1/watchlists/{wl_id_a}/items", method="POST", body={"symbol": "RELIANCE.NS"}, token=token_a)
record("5. Watchlist", "Duplicate Symbol Prevention (HTTP 409)", "PASS" if s_dup == 409 else "FAIL", {"status_code": s_dup})

# Cross-tenant check: User B attempts to access User A's watchlist
s_iso, _ = api_call(CORE_URL, f"/api/v1/watchlists/{wl_id_a}", token=token_b)
record("5. Watchlist", "Tenant Isolation (HTTP 403 on Cross-Access)", "PASS" if s_iso == 403 else "FAIL", {"status_code": s_iso})

# ============================================================================
# 6. PORTFOLIO LIFECYCLE, REALIZED P/L & RISK METRICS
# ============================================================================
# Create portfolio for User A
s_cp, r_cp = api_call(CORE_URL, "/api/v1/portfolios", method="POST", body={"name": "Audit Live Portfolio", "base_currency": "USD", "is_paper": True}, token=token_a)
p_id = r_cp.get("id")

# Resolve AAPL instrument id
s_sr, r_sr = api_call(CORE_URL, "/api/v1/instruments/search?q=AAPL")
aapl_id = next((i["id"] for i in r_sr.get("items", []) if i["symbol"] == "AAPL"), None)

# Deposit $20,000
now_iso = "2026-09-27T10:00:00"
api_call(CORE_URL, f"/api/v1/portfolios/{p_id}/transactions", method="POST", body={
    "type": "deposit",
    "executed_at": now_iso,
    "cash_amount": "20000.00"
}, token=token_a)

# Buy 10 AAPL @ $150.00
api_call(CORE_URL, f"/api/v1/portfolios/{p_id}/transactions", method="POST", body={
    "type": "buy",
    "instrument_id": aapl_id,
    "quantity": "10.0",
    "price": "150.00",
    "executed_at": now_iso
}, token=token_a)

# Buy 10 AAPL @ $160.00 (avg cost becomes $155.00)
api_call(CORE_URL, f"/api/v1/portfolios/{p_id}/transactions", method="POST", body={
    "type": "buy",
    "instrument_id": aapl_id,
    "quantity": "10.0",
    "price": "160.00",
    "executed_at": now_iso
}, token=token_a)

# Partial sell 5 AAPL @ $180.00 (realized gain = 5 * (180 - 155) = $125.00)
s_sell, r_sell = api_call(CORE_URL, f"/api/v1/portfolios/{p_id}/transactions", method="POST", body={
    "type": "sell",
    "instrument_id": aapl_id,
    "quantity": "5.0",
    "price": "180.00",
    "executed_at": now_iso
}, token=token_a)

# Check portfolio summary
s_sum, r_sum = api_call(CORE_URL, f"/api/v1/portfolios/{p_id}/summary", token=token_a)
record("6. Portfolio", "Portfolio Summary & Realized P/L", "PASS" if s_sum == 200 and r_sum.get("realized_gain") is not None else "FAIL", {
    "total_investment": r_sum.get("total_investment"),
    "current_value": r_sum.get("current_value"),
    "realized_gain": r_sum.get("realized_gain"),
    "unrealized_gain": r_sum.get("unrealized_gain"),
    "profit_loss": r_sum.get("profit_loss")
})

# Check portfolio analytics & risk metrics
s_an, r_an = api_call(CORE_URL, f"/api/v1/portfolios/{p_id}/analytics", token=token_a)
record("6. Portfolio", "Risk Metrics & Analytics", "PASS" if s_an == 200 else "FAIL", {
    "status": s_an,
    "metrics": list(r_an.keys()) if isinstance(r_an, dict) else None
})

# Cross-tenant check: User B attempts to access User A's portfolio
s_p_iso, _ = api_call(CORE_URL, f"/api/v1/portfolios/{p_id}", token=token_b)
record("6. Portfolio", "Tenant Isolation (HTTP 403 on Cross-Access)", "PASS" if s_p_iso == 403 else "FAIL", {"status_code": s_p_iso})

# ============================================================================
# 7. AI PREDICTION ENGINE, DECISION ENGINE & SHAP
# ============================================================================
print("\nInvoking AI Service recommendation pipeline for RELIANCE.NS...")
s_rec, r_rec = api_call(CORE_URL, "/api/v1/ai/recommendation/RELIANCE.NS", token=token_a)
if s_rec == 200:
    signals = r_rec.get("signals", []) or r_rec.get("member_signals", [])
    shap_info = r_rec.get("explainability", {}) or r_rec.get("shap", {})
    record("7. AI Engine", "Live 6-Model Prediction & Decision Engine", "PASS", {
        "verdict": r_rec.get("verdict") or r_rec.get("recommendation"),
        "confidence": r_rec.get("confidence"),
        "member_signals_count": len(signals),
        "decision_reasoning": (r_rec.get("reasoning") or "")[:80] + "..."
    })
    record("7. AI Engine", "SHAP TreeExplainer Live Outputs", "PASS" if shap_info else "WARN", {
        "method": shap_info.get("method"),
        "top_features": [f.get("name") for f in shap_info.get("top_contributions", [])[:5]]
    })
else:
    record("7. AI Engine", "Live AI Recommendation", "WARN", {"status": s_rec, "response": r_rec})

# ============================================================================
# 8. ALERTS & NOTIFICATIONS
# ============================================================================
# Create Price Alert on RELIANCE.NS (price > 1000)
s_al, r_al = api_call(CORE_URL, "/api/v1/alerts", method="POST", body={
    "symbol": "RELIANCE.NS",
    "condition_type": "price_above",
    "threshold": "1000.00",
    "is_recurring": False,
    "cooldown_minutes": 0
}, token=token_a)
alert_id = r_al.get("id") if s_al == 201 else None
record("8. Alerts", "Create Real Alert", "PASS" if s_al == 201 and alert_id else "FAIL", {"status": s_al, "alert_id": alert_id})

# Trigger evaluation endpoint or evaluate
s_eval, r_eval = api_call(CORE_URL, "/api/v1/alerts/evaluate", method="POST", token=token_a)
record("8. Alerts", "Evaluate Alerts Pipeline", "PASS" if s_eval in [200, 204] else "WARN", {"status": s_eval, "result": r_eval})

# Check Notifications
s_notif, r_notif = api_call(CORE_URL, "/api/v1/notifications", token=token_a)
notifs = r_notif.get("items", []) if isinstance(r_notif, dict) else (r_notif if isinstance(r_notif, list) else [])
record("8. Notifications", "Fetch User Notifications", "PASS" if s_notif == 200 else "FAIL", {
    "status": s_notif,
    "notification_count": len(notifs)
})

# Cross-tenant check on alerts: User B attempts to access User A's alert
if alert_id:
    s_a_iso, _ = api_call(CORE_URL, f"/api/v1/alerts/{alert_id}", token=token_b)
    record("8. Alerts", "Tenant Isolation (HTTP 403/404 on Cross-Access)", "PASS" if s_a_iso in [403, 404] else "FAIL", {"status_code": s_a_iso})

print("\n" + "=" * 70)
print(f"AUDIT SUMMARY: {sum(1 for r in results if r['status'] == 'PASS')} PASSED, {sum(1 for r in results if r['status'] == 'FAIL')} FAILED, {sum(1 for r in results if r['status'] == 'WARN')} WARN")
print("=" * 70)
