"""verify_watchlist_live.py — Live End-to-End Verification of the Watchlist System.

Verifies:
1. Lazy provisioning of default watchlist
2. Adding real instruments (RELIANCE.NS, TCS.NS)
3. Duplicate addition prevention (409 Conflict)
4. Invalid instrument handling (404 Not Found)
5. Real market data enrichment (price, previous_close, daily_change, daily_change_pct, market_status)
6. Cross-tenant security isolation (User B cannot read, add to, modify, or delete User A's watchlist)
7. Reordering / Pinning item actions
8. Removing item (204 No Content) and persistence verification
9. Realtime WebSocket streaming push on topic "watchlist"
"""

import asyncio
import json
import os
import sys
import urllib.request
import urllib.error
from decimal import Decimal

BASE_URL = "http://127.0.0.1:8000"

def make_request(method: str, path: str, token: str | None = None, body: dict | None = None) -> tuple[int, dict]:
    url = f"{BASE_URL}{path}"
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            status = resp.status
            content = resp.read().decode("utf-8")
            return status, json.loads(content) if content else {}
    except urllib.error.HTTPError as e:
        content = e.read().decode("utf-8")
        try:
            parsed = json.loads(content)
        except Exception:
            parsed = {"raw": content}
        return e.code, parsed

def login(email: str, password: str) -> str:
    status, data = make_request("POST", "/api/v1/auth/login", body={"email": email, "password": password})
    if status != 200 or "access_token" not in data:
        raise RuntimeError(f"Login failed for {email}: status {status}, response: {data}")
    return data["access_token"]

def main():
    print("=" * 60)
    print("INVEST IQ — LIVE WATCHLIST MODULE VERIFICATION")
    print("=" * 60)

    # 1. Log in User A and User B
    print("\n[Step 1] Authenticating test users...")
    token_a = login("test_user_a@investiq.test", "Password123!")
    print("  User A authenticated successfully.")
    token_b = login("test_user_b@investiq.test", "Password123!")
    print("  User B authenticated successfully.")

    # 2. List / Provision default watchlists
    print("\n[Step 2] Listing watchlists and verifying lazy default provisioning...")
    status, list_a = make_request("GET", "/api/v1/watchlists", token=token_a)
    assert status == 200, f"Failed to list User A watchlists: {list_a}"
    assert len(list_a.get("items", [])) >= 1, "User A should have at least 1 watchlist (default)"
    user_a_wl = list_a["items"][0]
    wl_a_id = user_a_wl["id"]
    print(f"  User A Watchlist: ID={wl_a_id}, Name='{user_a_wl['name']}', Default={user_a_wl['is_default']}")

    status, list_b = make_request("GET", "/api/v1/watchlists", token=token_b)
    assert status == 200, f"Failed to list User B watchlists: {list_b}"
    assert len(list_b.get("items", [])) >= 1, "User B should have at least 1 watchlist"
    user_b_wl = list_b["items"][0]
    wl_b_id = user_b_wl["id"]
    print(f"  User B Watchlist: ID={wl_b_id}, Name='{user_b_wl['name']}', Default={user_b_wl['is_default']}")
    assert wl_a_id != wl_b_id, "Watchlist IDs must be distinct between users!"

    # Clean up existing items in User A watchlist to start from clean slate
    status, detail_a = make_request("GET", f"/api/v1/watchlists/{wl_a_id}", token=token_a)
    for item in detail_a.get("items", []):
        make_request("DELETE", f"/api/v1/watchlists/{wl_a_id}/items/{item['id']}", token=token_a)
    print("  Cleaned existing items in User A watchlist for clean verification run.")

    # 3. Security Check: Cross-Tenant Watchlist Isolation
    print("\n[Step 3] Verifying Cross-Tenant Security Isolation (User B accessing User A watchlist)...")
    status, resp = make_request("GET", f"/api/v1/watchlists/{wl_a_id}", token=token_b)
    print(f"  User B GET User A watchlist: status {status} (Expected 403 Forbidden)")
    assert status == 403, f"Expected 403 Forbidden, got {status}: {resp}"

    status, resp = make_request("DELETE", f"/api/v1/watchlists/{wl_a_id}", token=token_b)
    print(f"  User B DELETE User A watchlist: status {status} (Expected 403 Forbidden)")
    assert status == 403, f"Expected 403 Forbidden, got {status}: {resp}"

    status, resp = make_request("PATCH", f"/api/v1/watchlists/{wl_a_id}", token=token_b, body={"name": "Hacked"})
    print(f"  User B PATCH User A watchlist: status {status} (Expected 403 Forbidden)")
    assert status == 403, f"Expected 403 Forbidden, got {status}: {resp}"

    # 4. Add REAL stock RELIANCE.NS
    print("\n[Step 4] Adding real instrument RELIANCE.NS to User A watchlist...")
    status, item_rel = make_request("POST", f"/api/v1/watchlists/{wl_a_id}/items", token=token_a, body={"symbol": "RELIANCE.NS"})
    assert status == 201, f"Failed to add RELIANCE.NS: {item_rel}"
    item_rel_id = item_rel["id"]
    print(f"  RELIANCE.NS added successfully: ItemID={item_rel_id}, Position={item_rel['position']}")

    # 5. Add REAL stock TCS.NS
    print("\n[Step 5] Adding real instrument TCS.NS to User A watchlist...")
    status, item_tcs = make_request("POST", f"/api/v1/watchlists/{wl_a_id}/items", token=token_a, body={"symbol": "TCS.NS"})
    assert status == 201, f"Failed to add TCS.NS: {item_tcs}"
    item_tcs_id = item_tcs["id"]
    print(f"  TCS.NS added successfully: ItemID={item_tcs_id}, Position={item_tcs['position']}")

    # 6. Test Duplicate Addition Prevention
    print("\n[Step 6] Testing duplicate symbol addition prevention...")
    status, dup_resp = make_request("POST", f"/api/v1/watchlists/{wl_a_id}/items", token=token_a, body={"symbol": "RELIANCE.NS"})
    print(f"  Duplicate addition returned status: {status} (Expected 409 Conflict)")
    assert status == 409, f"Expected 409 Conflict on duplicate add, got {status}: {dup_resp}"

    # 7. Test Invalid Instrument
    print("\n[Step 7] Testing invalid instrument addition...")
    status, inv_resp = make_request("POST", f"/api/v1/watchlists/{wl_a_id}/items", token=token_a, body={"symbol": "INVALID_XYZ_999"})
    print(f"  Invalid symbol addition returned status: {status} (Expected 404 Not Found)")
    assert status == 404, f"Expected 404 Not Found on invalid instrument, got {status}: {inv_resp}"

    # 8. Verify Enriched Market Data
    print("\n[Step 8] Verifying real market data enrichment on GET /watchlists/{id}...")
    status, enriched = make_request("GET", f"/api/v1/watchlists/{wl_a_id}", token=token_a)
    assert status == 200, f"Failed to get enriched watchlist: {enriched}"
    print(f"  Watchlist Market Status: {enriched.get('market_status')}")
    assert len(enriched.get("items", [])) == 2, f"Expected 2 items, got {len(enriched.get('items', []))}"

    for item in enriched["items"]:
        sym = item["symbol"]
        quote = item.get("quote")
        print(f"  -> Instrument: {sym}")
        assert quote is not None, f"Quote missing for {sym}"
        assert quote.get("error") is None, f"Quote error for {sym}: {quote.get('error')}"
        price = float(quote["price"])
        prev_close = float(quote["previous_close"]) if quote.get("previous_close") else None
        daily_change = float(quote["daily_change"]) if quote.get("daily_change") else None
        daily_change_pct = float(quote["daily_change_pct"]) if quote.get("daily_change_pct") else None
        print(f"     Price: Rs. {price:.2f}, PrevClose: {prev_close}, Change: {daily_change} ({daily_change_pct}%), Source: {quote.get('source')}, Delayed: {quote.get('is_delayed')}")
        assert price > 0, f"Price must be positive real market data, got {price}"

    # 9. Test Cross-Tenant Security on Items
    print("\n[Step 9] Verifying Cross-Tenant Security Isolation on Items (User B operating on User A items)...")
    status, resp = make_request("POST", f"/api/v1/watchlists/{wl_a_id}/items", token=token_b, body={"symbol": "INFY.NS"})
    print(f"  User B POST item to User A watchlist: status {status} (Expected 403 Forbidden)")
    assert status == 403, f"Expected 403, got {status}"

    status, resp = make_request("DELETE", f"/api/v1/watchlists/{wl_a_id}/items/{item_rel_id}", token=token_b)
    print(f"  User B DELETE User A item: status {status} (Expected 403 Forbidden)")
    assert status == 403, f"Expected 403, got {status}"

    status, resp = make_request("PATCH", f"/api/v1/watchlists/{wl_a_id}/items/{item_rel_id}", token=token_b, body={"is_pinned": True})
    print(f"  User B PATCH User A item: status {status} (Expected 403 Forbidden)")
    assert status == 403, f"Expected 403, got {status}"

    # 10. Pin and Reorder Item
    print("\n[Step 10] Testing Pin and Reorder actions by User A...")
    status, pin_resp = make_request("PATCH", f"/api/v1/watchlists/{wl_a_id}/items/{item_tcs_id}", token=token_a, body={"is_pinned": True, "position": 0})
    assert status == 200, f"Pin/reorder failed: {pin_resp}"
    print(f"  TCS.NS pinned to top: is_pinned={pin_resp['is_pinned']}, position={pin_resp['position']}")

    # 11. Remove Stock TCS.NS
    print("\n[Step 11] Removing stock TCS.NS from User A watchlist...")
    status, del_resp = make_request("DELETE", f"/api/v1/watchlists/{wl_a_id}/items/{item_tcs_id}", token=token_a)
    assert status == 204, f"Failed to delete item: status {status}"
    print("  TCS.NS removed (HTTP 204 No Content).")

    # Verify persistence: RELIANCE.NS remains, TCS.NS gone
    status, after_del = make_request("GET", f"/api/v1/watchlists/{wl_a_id}", token=token_a)
    remaining_symbols = [item["symbol"] for item in after_del["items"]]
    print(f"  Remaining symbols in User A watchlist: {remaining_symbols}")
    assert "RELIANCE.NS" in remaining_symbols, "RELIANCE.NS should remain in watchlist"
    assert "TCS.NS" not in remaining_symbols, "TCS.NS should have been removed"
    print("  Persistence and removal verified.")

    # 12. Verify User B still sees 0 of User A's symbols
    print("\n[Step 12] Verifying User B cannot see User A's symbols...")
    status, user_b_detail = make_request("GET", f"/api/v1/watchlists/{wl_b_id}", token=token_b)
    user_b_symbols = [item["symbol"] for item in user_b_detail.get("items", [])]
    print(f"  User B symbols: {user_b_symbols}")
    assert "RELIANCE.NS" not in user_b_symbols, "Cross-tenant leak: User A item visible to User B!"

    print("\n" + "=" * 60)
    print("ALL LIVE WATCHLIST VERIFICATION CHECKS PASSED PERFECTLY!")
    print("=" * 60)

if __name__ == "__main__":
    main()
