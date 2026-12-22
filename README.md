# INVEST IQ

AI-powered investment intelligence platform. Educational/informational tooling — **not a licensed broker-dealer and not financial advice** (see `docs/architecture/01-product-and-system-architecture.md` §1.1).

## Architecture

The architecture is **frozen** as of founder approval on 2026-07-21. Full blueprint: [`docs/architecture/`](./docs/architecture/) (documents 01–08 + `REVIEW-LOG.md`). Any deviation from the blueprint during implementation requires an ADR in [`docs/architecture/adr/`](./docs/architecture/adr/) — see that directory's `README.md` for the process. Do not silently modify the documented design.

## Monorepo Structure

```
apps/
  web/          Next.js 15 frontend
  core-api/     FastAPI — auth, users, portfolio, watchlist, screener, alerts,
                notifications (WS), market data ingestion
  ai-service/   FastAPI — hybrid ML decision engine (LSTM/ARIMA/Prophet/
                Random Forest/XGBoost/FinBERT), portfolio recommendations
packages/
  ui/           Shared design system (design tokens, primitives, charts, motion)
  config/       Shared eslint/tsconfig/tailwind config
  validation/   Shared Zod schemas
libs/           Python shared libraries (domain_common, auth_common, observability)
infra/          Docker Compose blueprint and Nginx gateway config (`infra/nginx/`)
scripts/        Windows CMD scripts for single-origin local demo & Cloudflare Quick Tunnel
data/           Versioned ML artifacts (`models/`, `model_registry/`), OHLCV CSVs, research datasets
docs/           Architecture blueprint, ADRs, deployment guides, per-phase records
```

`packages/types/` and a top-level `ml/` training-pipeline directory are named in the
architecture blueprint (`docs/architecture/02-clean-architecture-folder-frontend.md`)
but not yet built — ML training and inference pipelines live under `apps/ai-service/src/`,
and operational startup/tunnel scripts live under `scripts/` (`start_public_demo.cmd`,
`stop_public_demo.cmd`, `start_cloudflare_tunnel.cmd`, `set-public-origin.cmd`).

See `docs/architecture/02-clean-architecture-folder-frontend.md` §5 for the full rationale and per-service internal structure.

## Local Development

Requires Docker, Docker Compose, Node.js ≥20, pnpm, Python ≥3.11, Poetry.

```bash
# Copy env templates and fill in real values
cp apps/core-api/.env.example apps/core-api/.env
cp apps/ai-service/.env.example apps/ai-service/.env
cp apps/web/.env.example apps/web/.env

# Option A: Standard live full-stack services (root docker-compose.yml)
docker compose up -d

# Option B: Single-origin Nginx gateway overlay + public HTTPS demo (see FREE_INTERNET_DEPLOYMENT_GUIDE.md)
docker compose -f docker-compose.yml -f docker-compose.public-demo.yml up -d

# Option C: Multi-profile compose blueprint (infra/docker-compose.yml: core / ml / full)
docker compose -f infra/docker-compose.yml --profile full up
```

Health checks: `GET /health` (liveness) and `GET /ready` (readiness) on every backend service, per `docs/architecture/05-data-pipeline-notifications-caching-monitoring.md` §14.4.

## Status

Core functionality across auth, portfolios, watchlists, alerts, notifications,
real-time market data (WebSocket), and the AI/ML decision engine (predictions,
sentiment, portfolio recommendations) is implemented and covered by an
automated test suite. See `docs/phase-*/` for the per-phase implementation
records and `docs/architecture/08-coding-standards-git-roadmap.md` §24 for the
original phase roadmap (phase names/scope evolved during implementation —
the per-phase docs under `docs/phase-*/` reflect what was actually built,
which is the authoritative record of current status).
