/**
 * TanStack Query hooks for AI/ML features — Phase 8: now calls core-api's
 * authenticated /api/v1/ai/* proxy (lib/ai-api.ts) instead of ai-service
 * directly. Unlike Phase 7, these hooks do NOT need to read useAuthStore
 * themselves — lib/ai-api.ts's authorizedRequest<T>() reads the access
 * token internally, matching lib/portfolio-api.ts's exact established
 * convention (see that module's own docstring).
 */

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import {
  aiApi,
  type PortfolioRecommendationPayload,
  type PredictPayload,
  type SentimentAnalysisPayload,
  type TrainModelPayload,
} from "../../../lib/ai-api";

export const aiKeys = {
  recommendation: (symbol: string) => ["ai", "recommendation", symbol] as const,
  forecast: (symbol: string, lookbackDays?: number) =>
    ["ai", "forecast", symbol, lookbackDays] as const,
  history: (symbol: string, limit?: number) => ["ai", "history", symbol, limit] as const,
  modelStatus: (symbol?: string) => ["ai", "model-status", symbol ?? "all"] as const,
  backtest: (symbol: string, strategy?: string) => ["ai", "backtest", symbol, strategy] as const,
  workerStatus: () => ["ai", "worker-status"] as const,
  trainingJobs: (symbol?: string) => ["ai", "training-jobs", symbol ?? "all"] as const,
};

/** Buy/Sell/Hold Recommendation — GET variant, matching the backend's
 * disclosed design that /recommendation/{symbol} and POST /predict run
 * the identical Hybrid Decision Engine computation
 * (apps/ai-service/src/application/ml/predict_use_case.py's docstring). */
export function useRecommendation(symbol: string | undefined) {
  return useQuery({
    queryKey: aiKeys.recommendation(symbol ?? ""),
    queryFn: () => aiApi.getRecommendation(symbol as string),
    enabled: symbol !== undefined && symbol.length > 0,
  });
}

/** POST /predict — used when the caller needs to pass news_texts for
 * FinBERT sentiment inclusion, or a custom lookback window; otherwise
 * prefer useRecommendation's simpler GET form. */
export function usePredict() {
  return useMutation({
    mutationFn: (payload: PredictPayload) => aiApi.predict(payload),
  });
}

export function useForecast(symbol: string | undefined, lookbackDays?: number) {
  return useQuery({
    queryKey: aiKeys.forecast(symbol ?? "", lookbackDays),
    queryFn: () => aiApi.getForecast(symbol as string, lookbackDays),
    enabled: symbol !== undefined && symbol.length > 0,
  });
}

export function useSentimentAnalysis() {
  return useMutation({
    mutationFn: (payload: SentimentAnalysisPayload) => aiApi.analyzeSentiment(payload),
  });
}

export function usePortfolioRecommendation() {
  return useMutation({
    mutationFn: (payload: PortfolioRecommendationPayload) =>
      aiApi.getPortfolioRecommendation(payload),
  });
}

export function usePredictionHistory(symbol: string | undefined, limit?: number) {
  return useQuery({
    queryKey: aiKeys.history(symbol ?? "", limit),
    queryFn: () => aiApi.getPredictionHistory(symbol as string, limit),
    enabled: symbol !== undefined && symbol.length > 0,
  });
}

export function useModelStatus(symbol?: string) {
  return useQuery({
    queryKey: aiKeys.modelStatus(symbol),
    queryFn: () => aiApi.getModelStatus(symbol),
    staleTime: 30_000,
  });
}

export function useWorkerStatus() {
  return useQuery({
    queryKey: aiKeys.workerStatus(),
    queryFn: () => aiApi.getWorkerStatus(),
    refetchInterval: 5_000,
  });
}

export function useTrainingJobs(symbol?: string) {
  return useQuery({
    queryKey: aiKeys.trainingJobs(symbol),
    queryFn: () => aiApi.listJobs(symbol),
    refetchInterval: 3_000,
  });
}

export function useEnqueueJob() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: { symbol: string; family?: string; lookback_days?: number }) =>
      aiApi.enqueueJob(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["ai", "training-jobs"] });
      queryClient.invalidateQueries({ queryKey: ["ai", "model-status"] });
      queryClient.invalidateQueries({ queryKey: ["market-data", "catalog"] });
      queryClient.invalidateQueries({ queryKey: ["market-data", "search"] });
    },
  });
}

export function useCancelJob() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (jobId: string) => aiApi.cancelJob(jobId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["ai", "training-jobs"] });
    },
  });
}

export function usePromoteModel() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (versionId: string) => aiApi.promoteModel(versionId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["ai", "model-status"] });
      queryClient.invalidateQueries({ queryKey: ["market-data", "catalog"] });
      queryClient.invalidateQueries({ queryKey: ["market-data", "search"] });
    },
  });
}

export function useRollbackModel() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: { symbol: string; family: string; target_version_id?: string }) =>
      aiApi.rollbackModel(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["ai", "model-status"] });
      queryClient.invalidateQueries({ queryKey: ["market-data", "catalog"] });
      queryClient.invalidateQueries({ queryKey: ["market-data", "search"] });
    },
  });
}

export function useTrainModel() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: TrainModelPayload) => aiApi.trainModel(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: aiKeys.modelStatus() });
      queryClient.invalidateQueries({ queryKey: ["market-data", "catalog"] });
      queryClient.invalidateQueries({ queryKey: ["market-data", "search"] });
    },
  });
}

export function useRetrainModel() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: TrainModelPayload) => aiApi.retrainModel(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: aiKeys.modelStatus() });
      queryClient.invalidateQueries({ queryKey: ["market-data", "catalog"] });
      queryClient.invalidateQueries({ queryKey: ["market-data", "search"] });
    },
  });
}

/** Phase 8 addition — admin-only model deletion (core-api's require_role-gated DELETE /api/v1/ai/models/{id}). */
export function useDeleteModel() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (modelVersionId: string) => aiApi.deleteModel(modelVersionId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: aiKeys.modelStatus() });
      queryClient.invalidateQueries({ queryKey: ["market-data", "catalog"] });
      queryClient.invalidateQueries({ queryKey: ["market-data", "search"] });
    },
  });
}

export function useBacktest(symbol: string | undefined, strategy: string = "hybrid") {
  return useQuery({
    queryKey: aiKeys.backtest(symbol ?? "", strategy),
    queryFn: () => aiApi.getBacktest(symbol as string, strategy),
    enabled: symbol !== undefined && symbol.length > 0,
    staleTime: 120_000,
  });
}
