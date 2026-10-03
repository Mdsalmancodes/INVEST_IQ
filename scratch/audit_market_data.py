import json
import urllib.request
import urllib.error
from datetime import datetime, timezone

def test_quote(symbol):
    url = f"http://localhost:8000/api/v1/instruments/{symbol}/quote"
    print(f"\n>>> GET {url}")
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
            print(f"Status: {resp.status}")
            print(json.dumps(data, indent=2))
            return data
    except urllib.error.HTTPError as e:
        print(f"HTTPError {e.code}: {e.read().decode()}")
    except Exception as e:
        print(f"Error: {e}")

def test_bars(symbol, start=None, end=None):
    params = []
    if start:
        params.append(f"start={start}")
    if end:
        params.append(f"end={end}")
    query_str = ("?" + "&".join(params)) if params else ""
    url = f"http://localhost:8000/api/v1/instruments/{symbol}/bars{query_str}"
    print(f"\n>>> GET {url}")
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
            print(f"Status: {resp.status}")
            bars = data.get("bars", [])
            print(f"Symbol: {data.get('symbol')}, Total bars: {len(bars)}, Data Completeness: {data.get('data_completeness')}")
            if bars:
                print(f"First bar: {bars[0]['bar_time']} Close: {bars[0]['close']}")
                print(f"Last bar:  {bars[-1]['bar_time']} Close: {bars[-1]['close']}")
            return data
    except urllib.error.HTTPError as e:
        print(f"HTTPError {e.code}: {e.read().decode()}")
    except Exception as e:
        print(f"Error: {e}")

def test_status():
    url = "http://localhost:8000/api/v1/market/status"
    print(f"\n>>> GET {url}")
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            print(f"Status: {resp.status}")
            print(json.dumps(data, indent=2))
            return data
    except Exception as e:
        print(f"Error: {e}")

def test_search(q):
    url = f"http://localhost:8000/api/v1/instruments/search?q={q}"
    print(f"\n>>> GET {url}")
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            print(f"Status: {resp.status}")
            print(f"Results for '{q}': {len(data.get('items', []))} items found")
            for item in data.get('items', []):
                print(f"  {item['symbol']} | {item['name']} | {item['exchange']} | {item['currency']}")
            return data
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    print(f"Audit Market Data at {datetime.now(timezone.utc).isoformat()}")
    test_status()
    print("\n--- QUOTES ---")
    test_quote("RELIANCE.NS")
    test_quote("TCS.NS")
    test_quote("AAPL")
    test_quote("INVALID_XYZ")
    
    print("\n--- BARS ---")
    test_bars("RELIANCE.NS", start="2025-01-01", end="2026-09-26")
    test_bars("TCS.NS", start="2025-01-01", end="2026-09-26")
    test_bars("AAPL", start="2025-01-01", end="2026-09-26")
    
    print("\n--- SEARCH ---")
    test_search("RELIANCE")
    test_search("TCS")
    test_search("INFY")
    test_search("HDFC")
