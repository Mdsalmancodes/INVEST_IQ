# INVEST IQ — EXTERNAL CONFIGURATION & DEPENDENCY REQUIREMENTS

**Document:** External APIs, Integrations, and Service Dependencies  
**System:** INVEST IQ Microservices Platform  

---

## 1. External Third-Party Services Matrix

| Service / Provider | Purpose | Authentication | Rate Limit | Fallback Protocol |
|---|---|---|---|---|
| **Yahoo Finance (`yfinance`)** | Historical OHLCV bars & quote discovery | Unauthenticated | Variable by IP (approx. 2,000 req/hour) | Local PostgreSQL bar store & `is_stale_fallback: true` |
| **Finnhub API** | Real-time market news & US quote stream | API Key (`FINNHUB_API_KEY`) | Free tier: 60 req/min | Yahoo RSS financial news feed & honest "No Coverage" badge |
| **TradingView Widget CDN** | Advanced technical analysis charting | CDN script (no key) | Unlimited public CDN | Automated fallback to native `lightweight-charts` Candlestick / Line |
| **Hugging Face Model Hub** | FinBERT sentiment model weights (`ProsusAI/finbert`) | Unauthenticated | Standard CDN download | Weights pre-cached in Docker container image |

---

## 2. Service-Specific Configuration Details

### 2.1 Yahoo Finance Ingestion
- **Implementation:** Python `yfinance` package wrapped in `MarketDataRepository` and `YahooFinanceNewsRepository`.
- **User-Agent:** All HTTP requests send standard browser user-agent headers to prevent bot-blocking.
- **Handling Outages:** If Yahoo Finance returns HTTP 429 or is unreachable, the system queries the internal PostgreSQL database for the latest available historical price bar.

### 2.2 Finnhub API Key Provisioning
- **Environment Key:** `FINNHUB_API_KEY` in `apps/core-api/.env`.
- **Status When Unset:** If omitted or empty, the application does not fail; it automatically switches to Yahoo Finance RSS feeds for news ingestion.

### 2.3 TradingView Advanced Chart Integration
- **Script URL:** `https://s3.tradingview.com/external-embedding/embed-widget-advanced-chart.js`
- **CSP Requirements:** Content-Security-Policy must allow script loading from `s3.tradingview.com` and frame ancestors from `*.tradingview.com`.
- **Offline Protection:** If network connectivity is lost or CSP blocks the iframe, `TradingViewWidget.tsx` catches the `onerror` event and provides a one-click button to switch to the native zero-dependency chart.

---

## 3. Internal Hardware & Resource Recommendations

- **CPU:** 4+ Cores recommended (for concurrent background training and tree model fitting).
- **RAM:** Minimum 8 GB (16 GB recommended for running PyTorch and Next.js concurrently).
- **Disk Storage:** Minimum 10 GB free space for Docker images, PostgreSQL volumes, and versioned model checkpoints.

