# INVEST IQ — Final Security Verification Report

**Release:** `INVEST IQ TERMINAL V2.7.0`  
**Audit Date:** 2026-11-18 (IST)  
**Scope:** Authentication, RBAC, Session/Cookie Security, Input Validation, Reverse-Proxy Exposure, Secrets Hygiene

---

## 1. Security Control Verification Matrix

| Control | Implementation & Verification Evidence | Status |
|---|---|---|
| **Password Hashing** | Argon2id password hashing verified in `core-api`; cleartext passwords never persisted or logged. | **PASS** |
| **Session & Cookie Security** | Next.js BFF (`/api/bff/login`, `/api/bff/refresh`, `/api/bff/logout`) holds refresh token exclusively in `HttpOnly; SameSite=strict; Secure` cookie (honors `X-Forwarded-Proto: https`). Access token kept in memory only. Verified via live gateway smoke test (`has_httponly=True has_secure=True has_samesite=True`). | **PASS** |
| **Server-Side RBAC** | All admin ML routes (`train`, `retrain`, `rollback`, `promote`, `delete`) enforce `require_role([Role.ADMIN, Role.SUPER_ADMIN])`. Live verified: ordinary user receives HTTP `403` on all 5 endpoints; admin UI controls hidden in browser. Public admin registration disabled. | **PASS** |
| **Cross-Account Isolation** | User-to-user portfolio and watchlist reads return HTTP `403` when requested by another account (`cross_user=403` verified live for both portfolios and watchlists). | **PASS** |
| **Reset Token Hygiene & Public URLs** | Fixed `smtp_email_service.py` to use `settings.frontend_url` instead of hardcoded `http://localhost:3000`. Hardened `console_email_service.py` to log `[REDACTED]` instead of raw verification/reset tokens. | **PASS** |
| **Accounting & Alert Input Validation** | Added strict Pydantic `model_validator` bounds on `AddTransactionRequest`, `CashMovementRequest`, `CreateAlertRequest`, and `UpdateAlertRequest`. Verified live HTTP `422` rejections for `quantity=0`, `price=-10`, `fees=-5`, over-cash buy, over-sell, `price_above=-5`, `price_below=0`, and `rsi_threshold=150`. | **PASS** |
| **OAuth Honesty** | Google, Apple, and GitHub SSO are explicitly labeled `OAuth SSO (Not Configured)` and display an honest unconfigured notice; no fake social login exists. | **PASS** |
| **Reverse-Proxy Public Surface** | Hardened `infra/nginx/public-demo.conf` (`investiq-gateway` bound ONLY to `127.0.0.1:8888`) blocks `/docs`, `/redoc`, `/openapi.json`, and `/api/v1/ml/*` with HTTP `403` (verified live). Sets `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `server_tokens off`. | **PASS** |
| **Private Internal Services** | PostgreSQL (`5432`), Redis (`6379`), and AI-Service (`8001`) are never routed through the reverse proxy or Cloudflare Tunnel. | **PASS** |
| **WebSocket Auth & CSP** | WebSocket `/api/v1/realtime/ws` requires valid JWT (`token` query validated server-side) and passes through single-origin reverse proxy (`connected=True` verified live). Next.js CSP allows same-origin `wss:` without exposing localhost URLs in public deployments. | **PASS** |
| **Secrets & Repo Hygiene** | Audited `git diff` and staged files: zero `.env` files, API keys, SMTP passwords, OAuth secrets, JWT signing keys, or reset tokens tracked or staged. | **PASS** |

---

## 2. Residual Operational Notes

- **SMTP / OAuth Credentials:** Live external email delivery and OAuth SSO require external provider credentials in `.env` (never committed to Git). Without external SMTP credentials, `EMAIL_PROVIDER=console` operates safely with redacted tokens.
- **Temporary Quick Tunnel Exposure:** Cloudflare Quick Tunnel exposes the local gateway on a temporary `https://*.trycloudflare.com` URL only while `cloudflared` is running. Shut down immediately after demonstration using `scripts\stop_public_demo.cmd`.

