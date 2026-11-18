# INVEST IQ — MODEL TRAINING AND REGISTRY GUIDE

**Target System:** INVEST IQ Model Lifecycle & Registry Infrastructure  
**Locations:** `data/models/` and `data/model_registry/`  
**API Endpoints:** `/api/v1/ml/models/*` and `/api/v1/ml/jobs/*`  

---

## 1. Storage Architecture

All trained models and their governance metadata are stored in versioned directory trees:

```
INVEST_IQ/
├── data/
│   ├── models/                               # Binary artifact weights
│   │   ├── lstm/{symbol}/{timestamp}.pt
│   │   ├── arima/{symbol}/{timestamp}.pkl
│   │   ├── random_forest/{symbol}/{timestamp}.pkl
│   │   └── xgboost/{symbol}/{timestamp}.json
│   │
│   └── model_registry/                       # Model metadata records
│       ├── lstm/{version_uuid}.json
│       ├── arima/{version_uuid}.json
│       ├── random_forest/{version_uuid}.json
│       └── xgboost/{version_uuid}.json
```

---

## 2. Model Registry Metadata Schema

Each model artifact registered in INVEST IQ contains a strict JSON metadata schema:

```json
{
  "id": "e7a92cb1-ae22-4937-800e-66e2b3087c07",
  "symbol": "TCS.NS",
  "family": "random_forest",
  "version": "v1.2.0",
  "model_path": "data/models/random_forest/TCS.NS/20261117T132933446318Z.pkl",
  "metrics": {
    "accuracy": 0.75,
    "directional_accuracy": 0.75,
    "mae": 14.82,
    "rmse": 19.34,
    "sharpe_ratio": 1.42
  },
  "hyperparameters": {
    "n_estimators": 100,
    "max_depth": 12,
    "min_samples_split": 5,
    "lookback_days": 400
  },
  "is_active": true,
  "trained_at": "2026-11-17T13:29:33.446318Z",
  "promoted_at": "2026-11-17T13:30:15.112940Z",
  "created_by": "background_worker"
}
```

---

## 3. Training & Registry REST API

### 3.1 Enqueue Background Training Job
- **HTTP Method:** `POST /api/v1/ai/jobs`
- **Authorization:** `Bearer <admin_jwt>`
- **Request Body:**
```json
{
  "symbol": "RELIANCE.NS",
  "family": "random_forest",
  "lookback_days": 400
}
```
- **Response (202 Accepted):**
```json
{
  "job_id": "2d689626-d66d-49d7-84e1-22921a9c3365",
  "symbol": "RELIANCE.NS",
  "family": "random_forest",
  "status": "queued",
  "progress_pct": 0,
  "enqueued_at": "2026-11-17T13:28:18Z"
}
```

### 3.2 Promote Model Version (Champion Selection)
- **HTTP Method:** `POST /api/v1/ai/models/{version_id}/promote`
- **Authorization:** `Bearer <admin_jwt>`
- **Response (200 OK):**
```json
{
  "success": true,
  "promoted_version_id": "e7a92cb1-ae22-4937-800e-66e2b3087c07",
  "symbol": "TCS.NS",
  "family": "random_forest",
  "message": "Model promoted to active champion."
}
```

### 3.3 Rollback to Prior Version
- **HTTP Method:** `POST /api/v1/ai/models/rollback`
- **Authorization:** `Bearer <admin_jwt>`
- **Request Body:**
```json
{
  "symbol": "TCS.NS",
  "family": "random_forest",
  "target_version_id": "87f13a85-59e6-4a9b-b36c-8ab49bd73020"
}
```
- **Response (200 OK):**
```json
{
  "success": true,
  "symbol": "TCS.NS",
  "family": "random_forest",
  "active_version_id": "87f13a85-59e6-4a9b-b36c-8ab49bd73020",
  "message": "Rollback successful. Version 87f13a85-59e6-4a9b-b36c-8ab49bd73020 is now active."
}
```

### 3.4 Worker Status & Heartbeat Telemetry
- **HTTP Method:** `GET /api/v1/ai/worker/status`
- **Authorization:** `Bearer <admin_jwt>`
- **Response (200 OK):**
```json
{
  "status": "online",
  "worker_id": "worker-ai-service-1",
  "last_heartbeat": "2026-11-17T14:10:02Z",
  "heartbeat_age_seconds": 1.2,
  "queue_size": 0,
  "active_jobs_count": 0
}
```

