import json
import urllib.request
import urllib.error

def login():
    url = "http://localhost:8000/api/v1/auth/login"
    payload = json.dumps({
        "email": "test_user_a@investiq.test",
        "password": "Password123!"
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())["access_token"]

def test_failure(token, name, url):
    print(f"\n--- Testing Failure Case: {name} ---")
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
            print(f"Status: {resp.status}")
            print("Response:", data)
    except urllib.error.HTTPError as e:
        print(f"Handled HTTPError: {e.code}")
        try:
            err_data = json.loads(e.read().decode())
            print("Error payload:", err_data)
        except Exception:
            print("Raw error:", e.read().decode()[:200])
    except Exception as e:
        print("Exception:", e)

if __name__ == "__main__":
    token = login()
    test_failure(token, "Invalid Symbol", "http://localhost:8000/api/v1/ai/recommendation/INVALID_XYZ_123")
    test_failure(token, "Untrained Stock Symbol (GOOGL)", "http://localhost:8000/api/v1/ai/recommendation/GOOGL")
