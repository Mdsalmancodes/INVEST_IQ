# INVEST IQ — Production Internet Deployment Guide

**Project Title**: INVEST IQ: An Intelligent Stock Market Prediction System Using Hybrid Machine Learning and Sentiment Analysis for Investment Decision Support  
**Target Environment**: Production Internet Deployment  
**Audience**: DevOps Engineers, System Administrators, Project Evaluators  
**Date**: 2026-11-16  

---

## 1. Architecture Blueprint & Single Public Origin Requirement

### 1.1 The Critical Single Public Origin Principle

In a distributed web application, client-side browser JavaScript running on an external visitor's machine cannot reach `http://localhost:8000`. If public client code makes direct `fetch("http://localhost:8000/...")` or `new WebSocket("ws://localhost:8000/...")` calls, the request will fail because the visitor's local machine is not running the backend.

Furthermore, mixing HTTPS pages with HTTP APIs triggers browser **Mixed Content Security Blocks**.

Therefore, production deployment **must enforce a Single Public Origin**:
- All browser HTTP traffic goes through `https://yourdomain.com` (or your assigned tunnel URL).
- Frontend routes (`/`, `/markets`, `/dashboard`, etc.) are served by Next.js on port 3000.
- API requests are routed through `/api/v1/*` to Core API on port 8000.
- WebSocket streaming is routed through `/ws/*` to Core API on port 8000.

```
[Public Internet User]
          │
          ▼ HTTPS / WSS (:443)
┌────────────────────────────────────────────────────────┐
│               Reverse Proxy (Caddy / Nginx)            │
│               - yourdomain.com/      -> Next.js (:3000)│
│               - yourdomain.com/api/  -> Core API (:8000)│
│               - yourdomain.com/ws/   -> Core API (:8000)│
└──────────────┬──────────────────────────┬──────────────┘
               │                          │
        (HTTP :3000)               (HTTP :8000)
               ▼                          ▼
    ┌────────────────────┐     ┌─────────────────────┐
    │    Web Frontend    │     │   Core API Gateway  │
    │   (Next.js 15)     │     │     (FastAPI)       │
    └────────────────────┘     └──────────┬──────────┘
                                          │
                 ┌────────────────────────┼────────────────────────┐
                 │                        │                        │
                 ▼                        ▼                        ▼
      ┌─────────────────────┐  ┌─────────────────────┐  ┌─────────────────────┐
      │    AI Microservice  │  │     PostgreSQL      │  │        Redis        │
      │   (FastAPI / ML)    │  │     (Database)      │  │   (Cache & PubSub)  │
      │    [Port 8001]      │  │     [Port 5432]     │  │     [Port 6379]     │
      │  *INTERNAL ONLY*    │  │   *INTERNAL ONLY*   │  │   *INTERNAL ONLY*   │
      └─────────────────────┘  └─────────────────────┘  └─────────────────────┘
```

> [!CAUTION]
> **Strict Port Security Rule**: Only port `80` (HTTP redirect) and port `443` (HTTPS) should be bound to public network interfaces (`0.0.0.0`). PostgreSQL (5432), Redis (6379), and AI Service (8001) must **never** be exposed directly to the public internet. They must bind strictly to the private Docker bridge network.

---

## 2. Deployment Paths

### Option A: Temporary Live Demonstration via Cloudflare Tunnel (Zero-Cost & Instant)

To demonstrate the application live during your university presentation without paying for cloud servers:

#### Step 1: Install Cloudflare Tunnel
```powershell
winget install Cloudflare.cloudflared
```

#### Step 2: Configure Ingress via `config.yml` (Single Origin Mapping)
To ensure both Next.js and FastAPI routes are served under the same public URL without CORS or localhost issues, create `tunnel-config.yml`:

```yaml
tunnel: investiq-presentation
credentials-file: C:\Users\<Username>\.cloudflared\<tunnel-id>.json

ingress:
  # Route API traffic to Core API
  - hostname: demo.yourdomain.com
    path: /api/*
    service: http://localhost:8000

  # Route WebSocket traffic to Core API
  - hostname: demo.yourdomain.com
    path: /ws/*
    service: http://localhost:8000

  # Route everything else to Next.js
  - hostname: demo.yourdomain.com
    service: http://localhost:3000

  - service: http_status:404
```

Alternatively, if using the quick ad-hoc tunnel:
```powershell
# In Terminal 1: Expose Frontend
cloudflared tunnel --url http://localhost:3000

# Set NEXT_PUBLIC_API_BASE_URL to the public Core API tunnel URL
```

---

### Option B: Permanent Cloud VPS Deployment (Hetzner / DigitalOcean $4–$6/mo)

This is the standard production path for permanent hosting on an Ubuntu 22.04 / 24.04 LTS VPS (4GB RAM recommended for PyTorch models).

#### Step 1: Server Setup
```bash
ssh user@your-server-ip
sudo apt update && sudo apt install -y docker.io docker-compose-v2 git
sudo systemctl enable --now docker
```

#### Step 2: Clone Code & Configure Environment
```bash
git clone https://github.com/<your-username>/INVEST_IQ.git /opt/investiq
cd /opt/investiq

cp apps/core-api/.env.example apps/core-api/.env
cp apps/ai-service/.env.example apps/ai-service/.env
cp apps/web/.env.example apps/web/.env
```

#### Step 3: Populate Secure Random Secrets
```bash
python3 -c "import secrets; print('JWT_SECRET=' + secrets.token_hex(32))"
python3 -c "import secrets; print('INTERNAL_SERVICE_TOKEN=' + secrets.token_hex(32))"
```
Populate these into `apps/core-api/.env` and `apps/ai-service/.env`.

#### Step 4: Production Docker Compose with Caddy (`docker-compose.prod.yml`)
```yaml
version: "3.9"

services:
  caddy:
    image: caddy:2-alpine
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile
      - caddy_data:/data
      - caddy_config:/config
    depends_on:
      - web
      - core-api

  web:
    build:
      context: .
      dockerfile: apps/web/Dockerfile
    restart: unless-stopped
    environment:
      - NODE_ENV=production
      - NEXT_PUBLIC_API_BASE_URL=/api
    expose:
      - "3000"

  core-api:
    build:
      context: .
      dockerfile: apps/core-api/Dockerfile
    restart: unless-stopped
    env_file: ./apps/core-api/.env
    expose:
      - "8000"
    depends_on:
      - postgres
      - redis
      - ai-service

  ai-service:
    build:
      context: .
      dockerfile: apps/ai-service/Dockerfile
    restart: unless-stopped
    env_file: ./apps/ai-service/.env
    expose:
      - "8001"
    volumes:
      - ./data:/app/data

  postgres:
    image: postgres:15-alpine
    restart: unless-stopped
    env_file: ./apps/core-api/.env
    volumes:
      - pgdata:/var/lib/postgresql/data
    expose:
      - "5432"

  redis:
    image: redis:7-alpine
    restart: unless-stopped
    command: redis-server --appendonly yes --requirepass your_strong_redis_password
    volumes:
      - redisdata:/data
    expose:
      - "6379"

volumes:
  caddy_data:
  caddy_config:
  pgdata:
  redisdata:
```

#### Step 5: Caddyfile Configuration (Automatic Let's Encrypt SSL)
Create `/opt/investiq/Caddyfile`:
```caddy
yourdomain.com {
    # Route API calls to Core API
    handle /api/* {
        reverse_proxy core-api:8000
    }

    # Route WebSocket connections to Core API
    handle /ws/* {
        reverse_proxy core-api:8000
    }

    # Route web pages to Next.js
    handle {
        reverse_proxy web:3000
    }
}
```

#### Step 6: Start Stack and Run Migrations
```bash
docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml exec core-api python -m alembic upgrade head
```

---

## 3. Production Healthcheck Verification

After deployment, test every layer from the external internet:
1. **Frontend**: `curl -I https://yourdomain.com` $\implies$ `HTTP/2 200 OK`
2. **Core API Health**: `curl https://yourdomain.com/api/health` $\implies$ `{"status":"ok"}`
3. **AI Service Internal Health**: `docker compose exec ai-service curl http://localhost:8001/health` $\implies$ `{"status":"ok","models_loaded":true}`
