# INVEST IQ — Final Release Checklist (`v2.7.0`)

**Target Release:** `INVEST IQ TERMINAL V2.7.0`  
**Prior Preserved Checkpoint:** `401d8af` (`v2.7.0-scientific-verified`)  
**Governance Mode:** `Research / Shadow Mode`

---

## Pre-Release & Acceptance Gates

- [x] **Backups Created:** PostgreSQL dump (`3.3 MB`), `data/models/`, `data/model_registry/`, and `data/prediction_runs/` safely backed up outside repository at `C:\md_salman\INVEST_IQ_BACKUPS\20261118_pre_final\`.
- [x] **Version Synchronization:** Centralized in `apps/web/lib/app-version.ts` (`INVEST IQ TERMINAL V2.7.0`); zero outdated `V2.4`/`v2.5`/`v2.6` labels remain.
- [x] **Submitted Academic Reports:** Preserved 100% untouched.
- [x] **Landing Page Integrity:** Fixed dead anchors (`#ml-models`, `#why`), added `/terms` & `/privacy` footer links, removed `"Zero guesswork"` & `"live portfolios"` claims, aligned 4-model weights + Prophet/FinBERT disclosures, eliminated SSR React #418 hydration error in `CyberMarketChart.tsx`.
- [x] **Auth, RBAC & Privacy:** Ordinary users receive HTTP `403` on all 5 admin ML endpoints; cross-account portfolio/watchlist isolation returns HTTP `403`; OAuth buttons explicitly labeled `OAuth SSO (Not Configured)`; reset tokens redacted from console logs; SMTP reset URLs honor `FRONTEND_URL`.
- [x] **Dashboard & Markets:** Canonical Indian ticker routing (`/markets/RELIANCE.NS`), live quote hydration on `MarketOverviewBar` & `/markets`, `IIQ COMPOSITE` clearly labeled `Illustrative Composite` (`pts`), zero mojibake Unicode characters.
- [x] **AI Insights & 5 Core Equities:** Verified `RELIANCE.NS`, `TCS.NS`, `INFY.NS`, `HDFCBANK.NS`, `ICICIBANK.NS` — all `4/4 Full Ensemble`, unified FinBERT sentiment, IST session reconciliation, single-model TreeSHAP (`E[f(x)]` log-odds), genuine 252-day OHLCV risk metrics, exact Buy & Hold backtest reconciliation, zero-lookahead proof, and UI governance flag for sub-baseline classifiers.
- [x] **Portfolios & Paper Trading:** Deterministic 10-step acceptance test passed (`₹300,000` deposit → buy `200 @ ₹1,367` → cash `₹26,600` → sell `50 @ ₹1,380` → `150` shares, realized gain `₹650`, cash `₹95,600`), HHI single-stock `10000` (`highly_concentrated`), genuine GICS/NSE sectors populated, strict `422` rejections on `qty<=0`, `price<=0`, `fees<0`, over-cash, and over-sell.
- [x] **Watchlists, Alerts & Notifications:** Full CRUD + duplicate prevention (`409`) + isolation (`403`) + strict alert threshold bounds (`422` on negative/zero price or out-of-range RSI).
- [x] **Single-Origin Reverse Proxy Ready:** `investiq-gateway` (`127.0.0.1:8888`) verified live for HTTP, `HttpOnly; Secure; SameSite=Strict` BFF cookies, WSS WebSocket telemetry, and `403` blocking of `/docs`, `/redoc`, `/openapi.json`, and `/api/v1/ml/*`.
- [ ] **Public Internet Tunnel Verification (Owner Action Required):** Install `cloudflared` (`winget install --id Cloudflare.cloudflared`), run `scripts\start_cloudflare_tunnel.cmd`, and independently verify the generated `https://*.trycloudflare.com` URL before sharing.

