import httpx

BASE_URL = "http://localhost:8000"

def test():
    # 1. Register or login
    print("Testing core-api proxy to ai-service...")
    user_payload = {
        "email": "audit_user@example.com",
        "password": "Password123!",
        "full_name": "Audit User"
    }
    
    with httpx.Client(base_url=BASE_URL, timeout=60.0) as client:
        # Try login first
        login_res = client.post("/api/v1/auth/login", json={"email": user_payload["email"], "password": user_payload["password"]})
        if login_res.status_code != 200:
            reg_res = client.post("/api/v1/auth/register", json=user_payload)
            print("Register status:", reg_res.status_code, reg_res.text)
            login_res = client.post("/api/v1/auth/login", json={"email": user_payload["email"], "password": user_payload["password"]})
        
        print("Login status:", login_res.status_code)
        assert login_res.status_code == 200, f"Login failed: {login_res.text}"
        tokens = login_res.json()
        access_token = tokens["access_token"]
        headers = {"Authorization": f"Bearer {access_token}"}

        # 2. Test Recommendation
        print("\nCalling GET /api/v1/ai/recommendation/RELIANCE.NS ...")
        rec_res = client.get("/api/v1/ai/recommendation/RELIANCE.NS", headers=headers)
        print("Recommendation Status:", rec_res.status_code)
        print("Recommendation Body snippet:", rec_res.text[:300])

        # 3. Test Prediction History
        print("\nCalling GET /api/v1/ai/history/RELIANCE.NS ...")
        hist_res = client.get("/api/v1/ai/history/RELIANCE.NS", headers=headers)
        print("History Status:", hist_res.status_code)
        print("History Body snippet:", hist_res.text[:300])

        # 4. Test Sentiment Analysis
        print("\nCalling POST /api/v1/ai/sentiment ...")
        sent_res = client.post("/api/v1/ai/sentiment", json={"symbol": "RELIANCE.NS", "texts": ["Strong earnings growth announced."]}, headers=headers)
        print("Sentiment Status:", sent_res.status_code)
        print("Sentiment Body snippet:", sent_res.text[:300])

if __name__ == "__main__":
    test()
