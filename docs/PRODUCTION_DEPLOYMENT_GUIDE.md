# INVEST IQ — PRODUCTION DEPLOYMENT GUIDE

**Target Audience:** DevOps Engineers, Cloud Architects, System Administrators  
**Deployment Model:** Containerized Microservices Orchestration (Docker / Kubernetes)  
**Security Tier:** Production Enterprise Hardened  

> **NOTICE:** Per system instructions, this platform is configured and verified for local machine execution (`localhost`). This guide documents the verified operational specifications for future cloud deployment when authorized.

---

## 1. Production Topology Architecture

```
                          Internet Traffic
                                 │
                                 ▼
                     [Cloudflare / AWS ALB]
                    - DDoS Protection & WAF
                    - TLS 1.3 Termination (Strict SSL)
                                 │
                                 ▼
                    [Nginx Reverse Proxy / Ingress]
                    - Port 443 / 80
                    - Security headers (CSP, HSTS, X-Frame-Options)
                                 │
           ┌─────────────────────┴─────────────────────┐
           ▼                                           ▼
   [Web Frontend Cluster]                     [Core API Cluster]
   - Next.js 15 SSR / Static                   - FastAPI ASGI (Uvicorn)
   - Port 3000                                 - Horizontal auto-scaling
                                                       │
                               ┌───────────────────────┴───────────────────────┐
                               ▼                                               ▼
                      [AI Service Workers]                           [Managed PostgreSQL]
                      - Celery / Redis queue workers                 - RDS / Cloud SQL (PostgreSQL 16)
                      - Model inference & retraining                 - Read replicas & automated WAL
```

---

## 2. Environment Configuration & Secret Management

All production secrets must be provisioned via secret managers (AWS Secrets Manager, HashiCorp Vault) and injected into container environments:

| Variable | Recommended Production Setting | Description |
|---|---|---|
| `ENVIRONMENT` | `production` | Enables production security policies and disables Swagger in public tiers. |
| `DATABASE_URL` | `postgresql+asyncpg://user:pass@host:5432/investiq?ssl=require` | TLS-encrypted connection to managed Postgres cluster. |
| `REDIS_CACHE_URL` | `rediss://:strong_password@host:6379/0` | TLS-encrypted Redis connection with authentication. |
| `JWT_SECRET_KEY` | 64-character cryptographically random hex | Key for signing HMAC-SHA256 JWT access tokens. |
| `CORS_ALLOWED_ORIGINS`| `https://app.investiq.com` | Restricts API cross-origin requests to production domain. |
| `FINNHUB_API_KEY` | Production Finnhub API Key | High-throughput financial market data feed. |

---

## 3. Storage & Model Checkpoint Persistence

1. **Relational Data:** PostgreSQL database volume must be backed by persistent SSD block storage with automated daily snapshots and 7-day retention.
2. **Model Registry & Weights:**
   - Artifacts in `data/models/` and `data/model_registry/` should be mounted to persistent shared storage (NFS / Amazon EFS) or backed up to an object store (Amazon S3 / Google Cloud Storage) with versioning enabled.

---

## 4. Monitoring & Telemetry

- **Application Performance Monitoring (APM):** Prometheus metrics exporter integrated into FastAPI endpoints (`/metrics`).
- **Distributed Tracing:** OpenTelemetry tracing forwarding traces to Jaeger / Datadog.
- **Log Aggregation:** JSON-structured log output forwarded to ELK Stack or AWS CloudWatch.
- **Worker Heartbeat Alerting:** Alert triggered if `ml:worker:heartbeat` key in Redis is missing for > 30 seconds.

