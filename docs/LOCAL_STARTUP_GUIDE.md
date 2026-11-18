# INVEST IQ — LOCAL STARTUP GUIDE

**Target Environment:** Local Machine Development & Testing  
**Platforms:** Windows, macOS, Linux  
**Repository Root:** `C:\md_salman\INVEST_IQ`  

---

## 1. Prerequisites

Before running the platform, ensure the following runtimes are installed:
- **Docker Desktop** (with Docker Compose v2 enabled)
- **Node.js** (v20 LTS or higher)
- **pnpm** (`npm install -g pnpm`)
- **Python** (v3.11 recommended)

---

## 2. Infrastructure Startup (Docker Compose)

The backend microservices and databases run inside optimized Docker containers connected via the bridge network `investiq-net`.

From the project root:
```powershell
docker compose up -d
```

Verify that all 4 containers are running and healthy:
```powershell
docker compose ps
```

| Container | Image | Ports | Purpose |
|---|---|---|---|
| `investiq-postgres` | `postgres:16-alpine` | `5432:5432` | Relational database (users, portfolios, transactions, instruments, bars) |
| `investiq-redis` | `redis:7-alpine` | `6379:6379` | In-memory cache & MLOps training job queue |
| `investiq-core-api` | `investiq-core-api` | `8000:8000` | FastAPI business gateway, auth, accounting, & proxy router |
| `investiq-ai-service` | `investiq-ai-service`| `8001:8001` | PyTorch, XGBoost, FinBERT ML service & background worker |

---

## 3. Web Frontend Startup

The Next.js 15 web application runs on port 3000.

1. **Install Dependencies:**
   ```powershell
   pnpm install
   ```

2. **Run in Production Mode (Pre-built):**
   ```powershell
   pnpm --filter @investiq/web run build
   pnpm --filter @investiq/web run start
   ```

3. **Or Run in Development Mode:**
   ```powershell
   pnpm --filter @investiq/web run dev
   ```

The application is now accessible at `http://localhost:3000`.

---

## 4. Verification Health Check Endpoints

Execute these quick commands to confirm all services are active:
- **Core API Health:**
  ```powershell
  curl http://localhost:8000/health
  # Expected: {"status":"healthy","database":"connected","redis":"connected"}
  ```
- **AI Service Health:**
  ```powershell
  curl http://localhost:8001/health
  # Expected: {"status":"healthy","worker":"online"}
  ```
- **Worker Heartbeat:**
  ```powershell
  curl http://localhost:8001/api/v1/ml/worker/status
  ```
- **Web Application:** Open `http://localhost:3000` in your web browser.

---

## 5. Verified Login Credentials

| Role | Email | Password |
|---|---|---|
| **Admin** | `mdsalman.codeson@gmail.com` | `Password123!` |
| **Test User** | `test@example.com` | `Password123!` |

