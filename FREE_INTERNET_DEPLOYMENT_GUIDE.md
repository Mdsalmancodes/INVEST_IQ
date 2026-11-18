# INVEST IQ — Free HTTPS Internet Deployment Guide (Cloudflare Quick Tunnel)

**Release:** `INVEST IQ TERMINAL V2.7.0`  
**Cost:** `$0` (No paid hosting, domain, or Cloudflare account required)  
**Architecture:** Single-origin HTTPS via `Cloudflare Quick Tunnel` → `127.0.0.1:8888` (`investiq-gateway` Nginx) → Production Next.js (`:3000`) & Approved Core API Routes (`core-api:8000`).

---

## 1. Security Topology

```
Public Internet (HTTPS / WSS)
        │
        ▼
Cloudflare Quick Tunnel (https://<random>.trycloudflare.com)
        │  (TLS terminated by Cloudflare; X-Forwarded-Proto: https)
        ▼
127.0.0.1:8888  [investiq-gateway — nginx:1.27-alpine]
   ├── / , /_next/* , /api/bff/* , /api/instruments  ──►  Next.js Production Server (localhost:3000)
   ├── /api/v1/realtime/ws                           ──►  Core API WebSocket (core-api:8000)
   ├── /api/v1/*                                     ──►  Approved Core API Routes (core-api:8000)
   └── /docs , /redoc , /openapi.json , /api/v1/ml/* ──►  HTTP 403 Forbidden (Blocked)

Strictly Private (Never Routed Externally):
   • PostgreSQL (5432)   • Redis (6379)   • AI-Service (8001)   • Docker Daemon
```

Browser JavaScript automatically uses **same-origin relative URLs** (`""` for REST and `wss://<current-host>/api/v1/realtime/ws` for WebSocket) whenever accessed via the gateway or any public HTTPS hostname — zero `localhost:8000` calls ever leave the browser.

---

## 2. One-Time Prerequisite (Windows CMD)

Install `cloudflared` (free, official Cloudflare CLI — no credit card or account required):

```cmd
winget install --id Cloudflare.cloudflared
```

Close and reopen Windows Command Prompt (`cmd.exe`) after installation, then verify:

```cmd
cloudflared --version
```

---

## 3. Exact Windows CMD Commands to Start Local Production Stack

Open **Command Prompt #1** (`cmd.exe`) and run:

```cmd
cd /d C:\md_salman\INVEST_IQ
scripts\start_public_demo.cmd
```

This starts:
1. Docker backend containers (`postgres`, `redis`, `ai-service`, `core-api`)
2. Single-origin Nginx reverse proxy (`investiq-gateway` on `http://127.0.0.1:8888`)
3. Production Next.js 15 server (`pnpm --filter @investiq/web run start` on port `3000`, never `next dev`)

Verify local single-origin gateway before opening the tunnel:

```cmd
curl http://127.0.0.1:8888/gateway-health
```

Expected output: `{"status":"ok","gateway":"investiq-single-origin-v2.7.0"}`

---

## 4. Exact Windows CMD Command to Start the Free Public HTTPS Tunnel

Open **Command Prompt #2** (`cmd.exe`) and run:

```cmd
cd /d C:\md_salman\INVEST_IQ
scripts\start_cloudflare_tunnel.cmd
```

(Or directly: `cloudflared tunnel --url http://127.0.0.1:8888`)

Cloudflare prints a live temporary HTTPS URL such as:
`https://example-words-here.trycloudflare.com`

*(Optional: If demonstrating SMTP password reset emails over the public URL, set `FRONTEND_URL=https://<your-tunnel-url>` in `apps/core-api/.env` and run `docker restart investiq-core-api`.)*

---

## 5. Public HTTPS URL Verification Checklist

After starting the tunnel, independently test the generated `https://*.trycloudflare.com` URL from a browser or mobile phone on cellular data:

- [ ] Open `https://<tunnel-url>/` — confirm HTTPS padlock, `INVEST IQ TERMINAL V2.7.0` title/navbar, and zero console/hydration errors.
- [ ] Confirm `https://<tunnel-url>/docs`, `/openapi.json`, and `/api/v1/ml/models/status` return HTTP `403`.
- [ ] Sign in at `/login` — verify `/api/bff/login` succeeds, `Set-Cookie` has `HttpOnly; Secure; SameSite=Strict`, and DevTools Network shows zero `localhost:8000` requests.
- [ ] Verify navbar badge shows `STREAM: CONNECTED` (WSS WebSocket connected over `wss://<tunnel-url>/api/v1/realtime/ws`).
- [ ] Open `/dashboard`, `/markets` (click RELIANCE → `/markets/RELIANCE.NS`), `/dashboard/ai` (`4/4 Full Ensemble`), `/dashboard/portfolios`, `/dashboard/watchlists`, `/dashboard/alerts`, and `/dashboard/notifications`.
- [ ] Click `Disconnect` and verify clean logout and redirect to `/login`.

---

## 6. Safe Shutdown Instructions (Windows CMD)

1. Press `Ctrl + C` in the `cloudflared` CMD window.
2. Run the shutdown script:
   ```cmd
   cd /d C:\md_salman\INVEST_IQ
   scripts\stop_public_demo.cmd
   ```
3. Close the `INVEST IQ Web Production (3000)` CMD window.
4. *(Optional)* Stop Docker backend containers without deleting PostgreSQL volumes or models:
   ```cmd
   docker compose stop
   ```

---

## 7. Honest Deployment Limitations

- **Laptop Must Stay Awake:** This host laptop, Docker Desktop, production Next.js server, Nginx gateway, and `cloudflared` must remain running for the duration of the demo.
- **Ephemeral URL:** Quick Tunnel URLs change every time `cloudflared` restarts.
- **Demonstration Only:** Cloudflare Quick Tunnel is for temporary academic/project demonstrations, not permanent 24/7 production hosting.
- **Demo Account Hygiene:** Do not enter personal real-world banking or brokerage credentials; INVEST IQ operates exclusively in simulated paper trading and `Research / Shadow Mode`.

