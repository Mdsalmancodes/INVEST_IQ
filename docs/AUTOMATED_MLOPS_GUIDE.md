# INVEST IQ — AUTOMATED MLOPS LIFECYCLE GUIDE

**System:** INVEST IQ Background MLOps & Continuous Learning Architecture  
**Microservice:** `investiq-ai-service` (`port 8001`)  
**Storage & Queue:** Redis 7 (`redis://redis:6379/0` and `/1`) & File-System Model Registry  

---

## 1. MLOps Architecture Overview

INVEST IQ separates model inference from model training. Normal user prediction requests are strictly served from pre-warmed, registered champion models to guarantee sub-second response times. Heavy model training, validation, and hyperparameter tuning run asynchronously in the background via an autonomous Redis-backed worker.

```
+-------------------------------------------------------------------------+
|                              CORE API                                    |
|   Admin POST /api/v1/ai/jobs            User GET /api/v1/ai/predict     |
+--------------------┬----------------------------------┬------------------+
                     │                                  │
                     ▼ (HTTP Proxy)                     ▼ (HTTP Proxy)
+-------------------------------------------------------------------------+
|                             AI SERVICE                                  |
|                                                                         |
|  [HTTP Router]                                                          |
|       │                                                                 |
|       ▼                                                                 |
|  [TrainingJobQueue] ──► Distributed Lock (ml:training:locks:{sym}:{fam})|
|       │             ──► Redis Queue (ml:training:queue)                 |
|       ▼                                                                 |
|  [TrainingWorker] (Background Async Daemon)                             |
|       ├── Emits Heartbeat (ml:worker:heartbeat, 5s interval)           |
|       ├── Recovers Orphaned Jobs on Startup                             |
|       ├── Dequeues FIFO Job                                             |
|       ├── Fetches Training Data (lookback_days)                         |
|       ├── Fits Model Family (PyTorch / Scikit-Learn / XGBoost)          |
|       ├── Evaluates Challenger Performance (Accuracy, MAE, Sharpe)      |
|       ├── Saves Versioned Artifact to data/models/{family}/{symbol}/    |
|       ├── Registers Candidate in Model Registry                         |
|       └── Auto-promotes Challenger IF metrics exceed Champion threshold |
|                                                                         |
|  [Model Registry]                                                       |
|       ├── Active Champion (data/model_registry/{family}/{uuid}.json)    |
|       ├── Historical Versions Archive                                   |
|       ├── Promote Endpoint (POST /models/{id}/promote)                  |
|       └── Rollback Endpoint (POST /models/rollback)                     |
+-------------------------------------------------------------------------+
```

---

## 2. Core Operational Rules

### 2.1 When Does Training Occur?
1. **Startup Baseline Verification:** During AI Service lifespan startup (`lifecycle_service.py`), the system audits the 5 core equities (`RELIANCE.NS`, `TCS.NS`, `INFY.NS`, `HDFCBANK.NS`, `ICICIBANK.NS`) across all 4 model families. Any uninitialized or missing model family is automatically enqueued for initial training.
2. **Administrative Manual Retraining:** An administrator triggers training via the Model Administration Center (`/models` UI) or via `POST /api/v1/ai/jobs`.
3. **Scheduled Periodic Retraining:** The training worker can accept automated scheduled batch runs (e.g., weekend retrains) without disrupting inference.

### 2.2 Prevention of Duplicate Concurrent Training
To prevent CPU/GPU thrashing and resource contention, `TrainingJobQueue` utilizes Redis distributed locks:
- Lock key: `ml:training:locks:{symbol}:{family}` with a 30-minute expiration.
- If a training run is already in progress for a given symbol and family, new duplicate enqueue requests are safely rejected with `JobAlreadyActiveError`.

### 2.3 Worker Health & Heartbeats
The `TrainingWorker` runs as a continuous async background task inside the AI microservice process:
- Every 5 seconds, the worker touches `ml:worker:heartbeat` in Redis with worker metadata (worker ID, timestamp, queue size, active jobs).
- The heartbeat key has a 30-second TTL. If the worker crashes or freezes, the heartbeat expires and the frontend UI immediately reflects the offline worker state.
- On startup, the worker scans `ml:training:job_timeline` for any jobs stuck in `running` status and marks them `failed (orphaned)` so the queue never deadlocks.

### 2.4 How Progress Is Monitored
Every training job maintains a real-time status record in Redis:
- States: `queued` (0%) → `running` (10%–80%) → `validating` (90%) → `completed` (100%) / `failed` / `cancelled`.
- Administrators can poll `GET /api/v1/ai/jobs/{id}` or stream updates to observe live epoch/step progress.

---

## 3. Champion-Challenger Promotion & Rollback

### 3.1 Model Evaluation & Auto-Promotion Policy
When a challenger model finishes training:
1. It is evaluated against the out-of-sample test split.
2. Key evaluation metrics are computed: Directional Accuracy, MAE, RMSE, Sharpe Ratio.
3. If the challenger's directional accuracy beats the active champion by $\ge 1.0\%$, the challenger is automatically promoted to active champion status.
4. If it fails to outperform, it is registered as an inactive candidate version for audit and benchmarking purposes.

### 3.2 Manual Administrative Promotion
An administrator can inspect candidate models and explicitly promote any candidate:
- Endpoint: `POST /api/v1/ai/models/{version_id}/promote`
- Action: Sets `is_active: false` on the current champion and `is_active: true` on the target version. Updates the registry pointer atomically.

### 3.3 Instant Rollback Capability
If a newly deployed model exhibits anomalies in production, administrators can instantly roll back to any prior stable checkpoint:
- Endpoint: `POST /api/v1/ai/models/rollback`
- Payload: `{"symbol": "TCS.NS", "family": "random_forest", "target_version_id": "87f13a85-..."}`
- Action: Demotes current champion and reactivates the specified target version immediately.

---

## 4. Serving Normal Users

Normal users querying predictions (`GET /api/v1/ai/predict/{symbol}`) **never wait for training**:
- Predictions are served exclusively by the pre-loaded active champion model.
- Inference latency is consistently under 50 milliseconds.
- Retraining happens completely out-of-band in the background worker.

