# INVEST IQ — MARKET DATA INTEGRITY REPORT

**System:** Market Data Ingestion, Normalization, & Caching Infrastructure  
**Data Sources:** Yahoo Finance (`yfinance`), Finnhub Financial API, Internal PostgreSQL Store  
**Asset Classes:** Equities, Market Benchmarks, Indices  
**Exchanges Supported:** NSE (National Stock Exchange of India), BSE (Bombay Stock Exchange), NASDAQ, NYSE  

---

## 1. Data Ingestion Architecture

Market data in INVEST IQ is handled by a unified abstraction layer that insulates quantitative models and portfolio accounting from raw third-party API fluctuations.

```
                  ┌──────────────────────┐   ┌──────────────────────┐
                  │    Yahoo Finance     │   │     Finnhub API      │
                  │  (yfinance library)  │   │     (REST API)       │
                  └──────────┬───────────┘   └──────────┬───────────┘
                             │                          │
                             ▼                          ▼
                  ┌─────────────────────────────────────────────────┐
                  │          Instrument Resolution Engine           │
                  │   - Symbol canonicalization (e.g., RELIANCE.NS) │
                  │   - Exchange routing (NSE vs BSE vs US)         │
                  └────────────────────────┬────────────────────────┘
                                           │
                                           ▼
                  ┌─────────────────────────────────────────────────┐
                  │             Market Data Repository              │
                  │   - PostgreSQL 16 `ohlcv_bars` table            │
                  │   - Memory & Redis 5-minute cache               │
                  │   - Deduplication & Adjusted Close alignment    │
                  └────────────────────────┬────────────────────────┘
                                           │
                        ┌──────────────────┴──────────────────┐
                        ▼                                     ▼
             [Live Quote Pipeline]                 [Historical Bar Store]
           Real-time price & volume               Normalized OHLCV arrays
           Graceful stale fallback                Date-aligned daily returns
```

---

## 2. Canonical Symbol Normalization

To ensure identical instruments are recognized seamlessly across both backend engines and external providers:
- **Indian Equities (NSE):** `RELIANCE.NS`, `TCS.NS`, `INFY.NS`, `HDFCBANK.NS`, `ICICIBANK.NS`
- **Indian Equities (BSE):** `RELIANCE.BO`, `TCS.BO`, `INFY.BO`
- **US Equities (NASDAQ/NYSE):** `AAPL`, `MSFT`, `GOOGL`, `NVDA`, `TSLA`
- **Benchmark Indices:** `^NSEI` (NIFTY 50), `^GSPC` (S&P 500)

When users search or enter symbols without exchange suffixes (e.g., `RELIANCE`), the `InstrumentResolution` service resolves to the primary NSE listing automatically.

---

## 3. Resilient Offline & Stale Fallback Protocol

Network instability or third-party rate limits must never crash the user interface or corrupt quantitative models. INVEST IQ enforces a transparent fallback protocol:

1. **Live Quote Fallback:**
   - When external feeds are reachable, live prices are returned with `is_stale_fallback: false`.
   - If the external network request times out or is blocked, the engine retrieves the latest available close price from the local PostgreSQL `ohlcv_bars` store, flagging `is_stale_fallback: true`.
   - The frontend renders an informative amber "STALE DATA" warning badge indicating the timestamp of the last verified trade.
2. **Missing History Handling:**
   - Downstream MLOps training requires at least 30 historical trading observations. If fewer than 2 bars exist, endpoints return explicit HTTP 400 or HTTP 422 errors instead of generating corrupted calculations.

---

## 4. Corporate Actions & Data Quality Invariants

- **Stock Splits:** Ratios are tracked in `corporate_actions`. When historical bars are ingested, `adjusted_close` is computed to adjust for split dilution, ensuring return calculations are continuous.
- **Midnight Normalization:** Timestamps across multi-exchange bars are normalized to UTC midnight date boundaries to prevent intraday timezone mismatch during covariance matrix estimation.
- **Zero Synthetic Fill:** Missing bars are never hallucinated or filled with random values. If an asset is suspended or untraded, it is excluded with an explicit warning.

