/**
 * Typed API client for AI/ML features — Phase 8: rewired to call
 * core-api's AI proxy (/api/v1/ai/*, src/presentation/routers/
 * ai_proxy_router.py) instead of calling ai-service directly.
 *
 * PHASE 7 → PHASE 8 CHANGE (closing the disclosed Phase 7 gap): this
 * module previously called ai-service's own base URL
 * (NEXT_PUBLIC_AI_SERVICE_BASE_URL) with no authentication at all — see
 * docs/phase-7/known-issues.md's A1/A2 entries. Phase 8 built a proper
 * API Gateway/proxy layer in core-api (src/application/ai_proxy/
 * ai_service_client.py + src/infrastructure/http/ai_service_client.py)
 * specifically so the AI Service is never directly reachable by a
 * browser client — ai-service's own presentation layer now rejects any
 * request lacking the internal-only X-Internal-Service-Token header
 * (src/presentation/internal_auth_middleware.py), a header only
 * core-api's HttpAiServiceClient ever sends. This client therefore now
 * follows lib/portfolio-api.ts's authorizedRequest<T>() convention
 * exactly: every call requires a bearer access token (read from
 * useAuthStore, matching that module's own pattern precisely), and the
 * 4 admin-only endpoints (models/status, train, retrain, delete) are
 * additionally gated server-side by require_role([Role.ADMIN,
 * Role.SUPER_ADMIN]) — a non-admin caller reaching one of those still
 * gets a 403 from core-api even if this client is called directly,
 * matching the disclosed principle that the UI-level RequireRole guard
 * (features/auth/components/RequireRole.tsx) is a UX convenience, not
 * the real authorization boundary.
 */

import { authorizedRequest, buildQueryString } from "./api-client-helpers";

export interface FeatureContributionResponse {
  name: string;
  value: number;
  direction: string;
}

export interface ExplainabilityResponse {
  top_contributions: FeatureContributionResponse[];
  base_value: number;
  method: string;
  reasoning: string;
  explained_model?: string | null;
  shap_base_value?: number | null;
  output_scale?: string | null;
  attribution_scope?: string | null;
}

export interface RiskMetricsResponse {
  annualized_volatility_pct: number;
  max_drawdown_pct: number;
  var_95_parametric_pct: number;
  var_95_historical_pct: number;
  model_disagreement: number;
  risk_gating_status: "passed" | "caution" | "elevated" | string;
  calculation_window_bars: number;
  window_start: string;
  window_end: string;
  data_cutoff: string;
}

export interface HorizonPointResponse {
  horizon_days: number;
  predicted_price: number;
  lower_bound: number;
  upper_bound: number;
}

export interface MemberForecastResponse {
  model_family: string;
  points: HorizonPointResponse[];
  confidence: number;
  data_quality: string;
}

export interface MemberSignalResponse {
  model_family: string;
  signal: number;
  confidence: number;
  weight: number;
  raw_probability?: number | null;
  calibrated_probability?: number | null;
}

export interface RecommendationResponse {
  symbol: string;
  verdict: "buy" | "sell" | "hold";
  confidence: number;
  price_forecast: number;
  sentiment_score: number;
  data_quality: "full" | "insufficientHistory" | "partialEnsemble";
  contributing_models: string[];
  explainability: ExplainabilityResponse;
  member_signals: MemberSignalResponse[];
  excluded_models: string[];
  price_forecast_7d: number;
  price_forecast_30d: number;
  consensus_probability?: number;
  delta?: number;
  calibrated_probabilities?: Record<string, number>;
  advisory_warnings?: string[];
  divergence_flag?: boolean;
  exclusion_reasons?: Record<string, string>;
  active_price_models?: string[];
  expected_price_models_count?: number;
  ensemble_status?: "full" | "partial" | string;
  auxiliary_models?: string[];
  experimental_models?: string[];
  unexpected_exclusions?: string[];
  reference_price?: number | null;
  risk_metrics?: RiskMetricsResponse;
}

export interface PredictPayload {
  symbol: string;
  news_texts?: string[];
  lookback_days?: number;
}

export interface ForecastResponse {
  symbol: string;
  member_forecasts: MemberForecastResponse[];
  excluded_models: string[];
  reference_price?: number | null;
  market_data_cutoff?: string | null;
  daily_volatility?: number | null;
  interval_methodology?: string | null;
  prophet_divergence_note?: string | null;
}

export interface SentimentAnalysisPayload {
  symbol: string;
  texts: string[];
}

export interface SentimentItemResponse {
  label: "positive" | "negative" | "neutral";
  confidence: number;
  source_text: string | null;
}

export interface SentimentAnalysisResponse {
  symbol: string;
  per_item_scores: SentimentItemResponse[];
  aggregate_label: "positive" | "negative" | "neutral";
  aggregate_confidence: number;
  aggregate_article_count: number;
}

export interface PortfolioHoldingPayload {
  symbol: string;
  quantity: number;
}

export interface PortfolioRecommendationPayload {
  holdings: PortfolioHoldingPayload[];
  lookback_days?: number;
}

export interface PortfolioRecommendationItemResponse {
  symbol: string;
  quantity: number;
  verdict: "buy" | "sell" | "hold";
  confidence: number;
  price_forecast: number;
}

export interface PortfolioRecommendationResponse {
  items: PortfolioRecommendationItemResponse[];
  overall_verdict: "buy" | "sell" | "hold";
  overall_sentiment_score: number;
}

export interface PredictionRunResponse {
  id: string;
  symbol: string;
  ensemble_price: number;
  ensemble_confidence: number;
  data_quality: string;
  created_at: string;
  actual_price: number | null;
  reference_price?: number | null;
  target_session_date?: string | null;
  forecast_horizon_days?: number;
  market_data_cutoff?: string | null;
  model_versions?: Record<string, string>;
  absolute_error?: number | null;
  percentage_error?: number | null;
  direction_correct?: boolean | null;
  reconciliation_status?: "reconciled" | "pending" | "unavailable" | string;
}

export interface PredictionHistoryResponse {
  symbol: string;
  items: PredictionRunResponse[];
}

export interface ModelVersionResponse {
  id: string;
  version_tag: string;
  trained_at: string;
  status: string;
  validation_metrics: Record<string, number>;
  artifact_location: string;
  training_data_range_start?: string | null;
  training_data_range_end?: string | null;
}

export interface BacktestPoint {
  date: string;
  portfolio_value: number;
  benchmark_value: number;
  cash: number;
  position_units: number;
}

export interface BacktestStrategyComparison {
  strategy: string;
  label: string;
  cumulative_return_pct: number;
  sharpe_ratio: number;
  max_drawdown_pct: number;
  win_rate_pct: number;
  total_trades: number;
  deployment_mode: string;
}

export interface BacktestResponse {
  symbol: string;
  initial_capital: number;
  final_portfolio_value: number;
  cumulative_return_pct: number;
  benchmark_return_pct: number;
  annualized_return_pct: number;
  max_drawdown_pct: number;
  sharpe_ratio: number;
  sortino_ratio: number;
  win_rate_pct: number;
  total_trades: number;
  winning_trades: number;
  losing_trades: number;
  turnover_pct: number;
  equity_curve: BacktestPoint[];
  strategy_id?: string;
  strategy_name?: string;
  deployment_mode?: string;
  evaluation_start?: string;
  evaluation_end?: string;
  evaluation_bars?: number;
  execution_timing?: string;
  friction_model?: string;
  benchmark_max_drawdown_pct?: number;
  backtest_model_lineage?: string;
  model_versions?: Record<string, string>;
  strategy_comparisons?: BacktestStrategyComparison[];
}

export interface ModelFamilyStatusResponse {
  family: string;
  active_version: ModelVersionResponse | null;
  version_count: number;
  all_versions?: ModelVersionResponse[];
}

export interface ModelStatusResponse {
  families: ModelFamilyStatusResponse[];
  symbol?: string | null;
  last_evaluation_at?: string | null;
  next_scheduled_evaluation?: string | null;
  auto_training_enabled?: boolean;
}

export interface TrainingJob {
  job_id: string;
  symbol: string;
  family: string;
  status: "queued" | "running" | "validating" | "completed" | "failed" | "cancelled" | string;
  progress: number;
  message: string;
  created_at: string;
  updated_at: string;
  started_at?: string | null;
  completed_at?: string | null;
  triggered_by?: string;
  lookback_days?: number;
  cancelled?: boolean;
  error?: string | null;
  model_version_id?: string | null;
  metrics?: Record<string, unknown>;
}

export interface TrainingJobListResponse {
  jobs: TrainingJob[];
}

export interface WorkerHeartbeatResponse {
  status: string;
  alive: boolean;
  worker_id?: string | null;
  timestamp?: string | null;
  message?: string | null;
}

export interface TrainModelPayload {
  family: string;
  symbol: string;
  lookback_days?: number;
}

export interface TrainModelResponse {
  model_version: ModelVersionResponse;
  validation_metrics: Record<string, number>;
}

export const aiApi = {
  predict: (payload: PredictPayload) =>
    authorizedRequest<RecommendationResponse>("/api/v1/ai/predict", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getRecommendation: (symbol: string) =>
    authorizedRequest<RecommendationResponse>(`/api/v1/ai/recommendation/${symbol}`),

  getForecast: (symbol: string, lookbackDays?: number) =>
    authorizedRequest<ForecastResponse>(
      `/api/v1/ai/forecast/${symbol}${buildQueryString({ lookback_days: lookbackDays })}`
    ),

  analyzeSentiment: (payload: SentimentAnalysisPayload) =>
    authorizedRequest<SentimentAnalysisResponse>("/api/v1/ai/sentiment", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getPortfolioRecommendation: (payload: PortfolioRecommendationPayload) =>
    authorizedRequest<PortfolioRecommendationResponse>("/api/v1/ai/portfolio-recommendation", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getPredictionHistory: (symbol: string, limit?: number) =>
    authorizedRequest<PredictionHistoryResponse>(
      `/api/v1/ai/history/${symbol}${buildQueryString({ limit })}`
    ),

  // --- Admin-only (core-api's require_role([Role.ADMIN, Role.SUPER_ADMIN])
  // gates these 4 server-side; a non-admin caller still gets a 403 from
  // core-api even if this client method is invoked directly) ---

  getModelStatus: (symbol?: string) =>
    authorizedRequest<ModelStatusResponse>(
      `/api/v1/ai/models/status${buildQueryString({ symbol })}`
    ),

  promoteModel: (versionId: string) =>
    authorizedRequest<ModelVersionResponse>(`/api/v1/ai/models/${versionId}/promote`, {
      method: "POST",
    }),

  rollbackModel: (payload: { symbol: string; family: string; target_version_id?: string }) =>
    authorizedRequest<ModelVersionResponse>("/api/v1/ai/models/rollback", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  enqueueJob: (payload: { symbol: string; family?: string; lookback_days?: number }) =>
    authorizedRequest<TrainingJob>("/api/v1/ai/jobs", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  listJobs: (symbol?: string, limit?: number) =>
    authorizedRequest<TrainingJobListResponse>(
      `/api/v1/ai/jobs${buildQueryString({ symbol, limit })}`
    ),

  getJob: (jobId: string) => authorizedRequest<TrainingJob>(`/api/v1/ai/jobs/${jobId}`),

  cancelJob: (jobId: string) =>
    authorizedRequest<TrainingJob>(`/api/v1/ai/jobs/${jobId}/cancel`, {
      method: "POST",
    }),

  getWorkerStatus: () =>
    authorizedRequest<WorkerHeartbeatResponse>("/api/v1/ai/worker/status"),

  trainModel: (payload: TrainModelPayload) =>
    authorizedRequest<TrainModelResponse>("/api/v1/ai/models/train", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  retrainModel: (payload: TrainModelPayload) =>
    authorizedRequest<TrainModelResponse>("/api/v1/ai/models/retrain", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  /** Phase 8 addition — core-api's DELETE /api/v1/ai/models/{id}, proxying ai-service's Task 3-added DeleteModelUseCase. */
  deleteModel: (modelVersionId: string) =>
    authorizedRequest<undefined>(`/api/v1/ai/models/${modelVersionId}`, {
      method: "DELETE",
    }),

  getBacktest: (symbol: string, strategy: string = "hybrid", initialCapital: number = 100000) =>
    authorizedRequest<BacktestResponse>(
      `/api/v1/ai/backtest/${symbol}${buildQueryString({ strategy, initial_capital: initialCapital })}`
    ),
};
