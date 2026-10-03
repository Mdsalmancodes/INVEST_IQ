import json
import urllib.request
import urllib.error
import time

def login():
    url = "http://localhost:8000/api/v1/auth/login"
    payload = json.dumps({
        "email": "test_user_a@investiq.test",
        "password": "Password123!"
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            return data["access_token"]
    except Exception as e:
        print("Login failed:", e)
        return None

def test_recommendation(token, symbol):
    print(f"\n--- Testing GET /api/v1/ai/recommendation/{symbol} ---")
    start = time.time()
    url = f"http://localhost:8000/api/v1/ai/recommendation/{symbol}"
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    })
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode())
            dur = time.time() - start
            print(f"Status: {resp.status} in {dur:.2f}s")
            print("Response summary:")
            print("  Symbol:", data.get("symbol"))
            print("  Verdict:", data.get("verdict"))
            print("  Confidence:", data.get("confidence"))
            print("  Price Forecast:", data.get("price_forecast"))
            print("  Price Forecast 7d:", data.get("price_forecast_7d"))
            print("  Price Forecast 30d:", data.get("price_forecast_30d"))
            print("  Sentiment Score:", data.get("sentiment_score"))
            print("  Data Quality:", data.get("data_quality"))
            print("  Contributing Models:", data.get("contributing_models"))
            print("  Excluded Models:", data.get("excluded_models"))
            print("  Member Signals:")
            for s in data.get("member_signals", []):
                print(f"    - {s['model_family']}: signal={s['signal']}, conf={s['confidence']}, wt={s['weight']}")
            print("  SHAP Explainability:")
            expl = data.get("explainability", {})
            print(f"    Method: {expl.get('method')}, Base Value: {expl.get('base_value')}")
            print(f"    Reasoning: {expl.get('reasoning')}")
            for c in expl.get("top_contributions", []):
                print(f"      * {c['name']}: {c['value']:.4f} ({c['direction']})")
            return data
    except urllib.error.HTTPError as e:
        print(f"HTTPError: {e.code} - {e.read().decode()}")
    except Exception as e:
        print(f"Exception: {e}")

def test_forecast(token, symbol):
    print(f"\n--- Testing GET /api/v1/ai/forecast/{symbol} ---")
    start = time.time()
    url = f"http://localhost:8000/api/v1/ai/forecast/{symbol}"
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    })
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode())
            dur = time.time() - start
            print(f"Status: {resp.status} in {dur:.2f}s")
            print("Response summary:")
            print("  Symbol:", data.get("symbol"))
            print("  Excluded Models:", data.get("excluded_models"))
            print("  Member Forecasts:")
            for mf in data.get("member_forecasts", []):
                pts = mf.get("points", [])
                print(f"    - {mf['model_family']} (conf={mf.get('confidence')}): {len(pts)} points")
                if pts:
                    print(f"      First point (d={pts[0]['horizon_days']}): pred={pts[0]['predicted_price']}, bounds=[{pts[0]['lower_bound']}, {pts[0]['upper_bound']}]")
                    print(f"      Last point (d={pts[-1]['horizon_days']}): pred={pts[-1]['predicted_price']}, bounds=[{pts[-1]['lower_bound']}, {pts[-1]['upper_bound']}]")
            return data
    except urllib.error.HTTPError as e:
        print(f"HTTPError: {e.code} - {e.read().decode()}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    token = login()
    if token:
        print("Logged in successfully. Token acquired.")
        test_recommendation(token, "RELIANCE.NS")
        test_forecast(token, "RELIANCE.NS")
        test_recommendation(token, "TCS.NS")
        test_forecast(token, "TCS.NS")
    else:
        print("Login failed, aborting.")
