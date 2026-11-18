# INVEST IQ — ADMINISTRATOR USER GUIDE

**Audience:** Platform Administrators, Quantitative Operations, MLOps Engineers  
**Administrative Portal:** `http://localhost:3000/models`  
**API Documentation:** `http://localhost:8000/docs` & `http://localhost:8001/docs`  

---

## 1. Authentication & Admin Access

To access the privileged administrative capabilities:
1. Navigate to the login screen at `http://localhost:3000/login`.
2. Authenticate with verified administrator credentials:
   - **Email:** `mdsalman.codeson@gmail.com`
   - **Password:** `Password123!`
   - **Role:** `admin` / `super_admin`
3. Upon authentication, the JWT token embeds `role: "admin"`, unlocking access to administrative endpoints and navigation items.

---

## 2. Model Administration & MLOps Center

Navigate to `/models` in your browser. This portal provides centralized control over the background MLOps training lifecycle.

### 2.1 Live Worker Heartbeat Monitor
At the top-right of the Model Administration screen, the **MLOps Worker Status Badge** displays:
- **Status:** Pulsing green badge when `ONLINE`, amber when `IDLE`, red when `OFFLINE`.
- **Worker ID:** Identifier of the active async training daemon.
- **Queue Depth:** Total number of jobs currently pending execution in Redis.

### 2.2 Enqueueing Retraining Runs
1. **Select Equity:** Choose from the quick-select universe buttons (`RELIANCE.NS`, `TCS.NS`, `INFY.NS`, `HDFCBANK.NS`, `ICICIBANK.NS`) or enter any custom ticker.
2. **Select Model Family:**
   - `Random Forest` (Fastest, directional classification)
   - `XGBoost` (Gradient boosting, volatility-filtered trend)
   - `PyTorch LSTM` (Deep recurrent neural sequence forecasting)
   - `ARIMA` (Classical econometric benchmark)
   - `All Ensemble Families` (Retrains the entire hybrid ensemble)
3. **Configure Training Lookback:** Default is 400 trading days (approx. 18 months).
4. **Click "Enqueue Training Job":**
   - The job is dispatched to Redis (`ml:training:queue`).
   - The distributed lock immediately guards against duplicate runs.
   - Progress bar updates dynamically from `0% (Queued)` to `100% (Completed)`.

---

## 3. Champion-Challenger Governance

### 3.1 Inspecting Active Champions
The **Registered Models Table** lists all active champion versions for the selected equity:
- Displays Model Family, Version UUID, Directional Accuracy, MAE, Out-of-Sample Sharpe Ratio, and Promotion Timestamp.

### 3.2 Rollback Procedure
If an active model underperforms during sudden market volatility:
1. Locate the model family in the Model Administration table.
2. In the "Target Version UUID" field, enter the ID of a prior stable checkpoint.
3. Click **"Rollback Model"**:
   - The system demotes the current model and reinstates the chosen version as champion.
   - Normal user predictions switch immediately to the restored model.

### 3.3 Candidate Model Promotion
If an offline training run produces a high-accuracy candidate:
1. Provide the Candidate Version ID in the promotion dialogue.
2. Click **"Promote to Champion"**:
   - The prior champion is archived as inactive.
   - The new candidate is promoted and immediately begins serving live user inference.

