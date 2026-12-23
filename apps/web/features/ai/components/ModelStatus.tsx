"use client";

import { Card } from "@investiq/ui";
import { useQueryClient } from "@tanstack/react-query";
import { useEffect, useRef, useState } from "react";

import { ADMIN_ROLES, RequireRole } from "../../auth/components/RequireRole";
import { marketDataApi, type InstrumentOnboardingResponse } from "../../../lib/market-data-api";
import { useInstrumentCatalog } from "../../market-data/hooks/useMarketData";
import {
  useCancelJob,
  useDeleteModel,
  useEnqueueJob,
  useModelStatus,
  usePromoteModel,
  useRetrainModel,
  useRollbackModel,
  useTrainingJobs,
  useTrainModel,
  useWorkerStatus,
} from "../hooks/useAi";

const FAMILY_LABELS: Record<string, string> = {
  lstm: "LSTM",
  arima: "ARIMA",
  prophet: "Prophet",
  random_forest: "Random Forest",
  xgboost: "XGBoost",
  finbert: "FinBERT",
};

/** Families FinBERT excluded — it is always pretrained-only, never trainable. */
const TRAINABLE_FAMILIES = ["lstm", "arima", "prophet", "random_forest", "xgboost"];

const CORE_STOCK_PRESETS = [
  "RELIANCE.NS",
  "TCS.NS",
  "INFY.NS",
  "HDFCBANK.NS",
  "ICICIBANK.NS",
  "WIPRO.NS",
];

function ModelAdminPanel({
  selectedStock,
  onSelectStock,
}: {
  selectedStock?: string;
  onSelectStock?: (sym: string) => void;
}) {
  const [family, setFamily] = useState(TRAINABLE_FAMILIES[0] ?? "lstm");
  const [symbol, setSymbol] = useState(selectedStock ?? "");
  const [lookbackDays, setLookbackDays] = useState(400);
  const [onboardingResult, setOnboardingResult] = useState<InstrumentOnboardingResponse | null>(null);
  const [onboardingError, setOnboardingError] = useState<string | null>(null);
  const [isOnboarding, setIsOnboarding] = useState(false);

  const trainModel = useTrainModel();
  const retrainModel = useRetrainModel();
  const deleteModel = useDeleteModel();
  const enqueueJob = useEnqueueJob();
  const cancelJob = useCancelJob();
  const rollbackModel = useRollbackModel();
  const promoteModel = usePromoteModel();

  const queryClient = useQueryClient();
  const completedJobIdsRef = useRef<Set<string>>(new Set());
  const { data: workerStatus } = useWorkerStatus();
  const { data: jobsData } = useTrainingJobs(symbol.trim() || undefined);
  const { data: catalogData } = useInstrumentCatalog({
    ai_ready_only: true,
    exchange: "NSE",
  });

  const presetStocks =
    catalogData?.items && catalogData.items.length > 0
      ? catalogData.items.map((item) => ({
          symbol: item.symbol,
          count: item.active_price_models_count,
          isAiReady: item.is_ai_ready,
        }))
      : CORE_STOCK_PRESETS.map((s) => ({ symbol: s, count: 0, isAiReady: false }));

  // Automatically refresh catalog & model status when any background training job completes
  useEffect(() => {
    const jobs = jobsData?.jobs ?? [];
    let hasNewlyCompleted = false;
    for (const job of jobs) {
      if (job.status === "completed" && !completedJobIdsRef.current.has(job.job_id)) {
        completedJobIdsRef.current.add(job.job_id);
        hasNewlyCompleted = true;
      }
    }
    if (hasNewlyCompleted) {
      queryClient.invalidateQueries({ queryKey: ["market-data", "catalog"] });
      queryClient.invalidateQueries({ queryKey: ["market-data", "search"] });
      queryClient.invalidateQueries({ queryKey: ["ai", "model-status"] });
    }
  }, [jobsData?.jobs, queryClient]);

  const isAllSelected = family === "all";
  const isBusy =
    trainModel.isPending ||
    retrainModel.isPending ||
    deleteModel.isPending ||
    enqueueJob.isPending ||
    isOnboarding;
  const canSubmit = symbol.trim().length > 0 && !isBusy;
  const canSingleFamilySync = canSubmit && !isAllSelected;

  const handlePrepareData = async () => {
    const clean = symbol.trim().toUpperCase();
    if (!clean || isBusy) return;
    setIsOnboarding(true);
    setOnboardingError(null);
    setOnboardingResult(null);
    try {
      const res = await marketDataApi.onboardInstrument(clean, { lookback_days: lookbackDays });
      setOnboardingResult(res);
      queryClient.invalidateQueries({ queryKey: ["market-data", "catalog"] });
      queryClient.invalidateQueries({ queryKey: ["market-data", "search"] });
    } catch (err) {
      setOnboardingError(err instanceof Error ? err.message : "Failed to prepare instrument data.");
    } finally {
      setIsOnboarding(false);
    }
  };

  const handleTrain = () => {
    if (!canSingleFamilySync) return;
    trainModel.mutate({ family, symbol: symbol.trim().toUpperCase() });
  };

  const handleRetrain = () => {
    if (!canSingleFamilySync) return;
    retrainModel.mutate({ family, symbol: symbol.trim().toUpperCase() });
  };

  const handleEnqueueBackground = () => {
    if (!canSubmit) return;
    enqueueJob.mutate({
      symbol: symbol.trim().toUpperCase(),
      family,
      lookback_days: lookbackDays,
    });
  };

  const lastError =
    trainModel.error ??
    retrainModel.error ??
    deleteModel.error ??
    enqueueJob.error ??
    rollbackModel.error ??
    promoteModel.error;

  return (
    <Card className="flex flex-col gap-4 border-cyan-500/30 bg-[#07131D]/90 shadow-xl">
      {/* Header & Worker Heartbeat */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-[#122B3F] pb-3">
        <div>
          <h3 className="text-sm font-semibold text-text-primary">Model Administration</h3>
          <p className="text-xs text-text-secondary">
            Admin-only: champion-challenger registry operations, durable background training jobs, and worker telemetry.
          </p>
        </div>

        {/* Worker Heartbeat Badge */}
        <div className="flex items-center gap-2 self-start sm:self-auto rounded-full bg-[#0B1E2D] px-3 py-1 border border-[#16384F]">
          <span
            className={`inline-block h-2.5 w-2.5 rounded-full ${
              workerStatus?.alive
                ? "bg-emerald-400 animate-pulse shadow-[0_0_8px_rgba(52,211,153,0.8)]"
                : "bg-rose-500 shadow-[0_0_8px_rgba(244,63,94,0.8)]"
            }`}
          />
          <span className="text-xs font-mono font-medium text-text-primary">
            Worker:{" "}
            {workerStatus?.alive ? (
              <span className="text-emerald-400 font-semibold">ONLINE</span>
            ) : (
              <span className="text-rose-400">OFFLINE</span>
            )}
          </span>
          {workerStatus?.worker_id && (
            <span className="text-[10px] text-text-secondary border-l border-[#1E435E] pl-2 font-mono">
              {workerStatus.worker_id}
            </span>
          )}
        </div>
      </div>

      {/* Preset Equities & Controls */}
      <div className="flex flex-col gap-2">
        <label className="text-xs font-semibold text-text-secondary uppercase tracking-wider">
          Core Universe Quick Select
        </label>
        <div className="flex flex-wrap gap-1.5">
          {presetStocks.map((stock) => (
            <button
              key={stock.symbol}
              type="button"
              onClick={() => {
                setSymbol(stock.symbol);
                onSelectStock?.(stock.symbol);
              }}
              className={`rounded px-2.5 py-1 text-xs font-mono transition-colors inline-flex items-center gap-1.5 ${
                symbol === stock.symbol
                  ? "bg-cyan-500/20 text-cyan-300 border border-cyan-500/40"
                  : "bg-[#0A1824] text-text-secondary hover:text-text-primary border border-transparent hover:border-[#1E435E]"
              }`}
            >
              <span>{stock.symbol}</span>
              {stock.isAiReady && (
                <span className="text-[9px] text-emerald-400">{stock.count}/4</span>
              )}
            </button>
          ))}
        </div>
      </div>

      {/* Training Dispatch Controls */}
      <div className="flex flex-wrap items-end gap-2.5 pt-1">
        <div className="flex flex-col gap-1">
          <label htmlFor="admin-family-select" className="text-xs font-medium text-text-primary">
            Family
          </label>
          <select
            id="admin-family-select"
            value={family}
            onChange={(event) => setFamily(event.target.value)}
            className="h-9 rounded-md border border-[#16384F] bg-[#0A1824] px-2.5 text-sm text-text-primary focus:border-cyan-500 focus:outline-none"
          >
            <option value="all">All Trainable (Ensemble)</option>
            {TRAINABLE_FAMILIES.map((familyOption) => (
              <option key={familyOption} value={familyOption}>
                {FAMILY_LABELS[familyOption] ?? familyOption}
              </option>
            ))}
          </select>
        </div>

        <div className="flex flex-col gap-1">
          <label htmlFor="admin-symbol-input" className="text-xs font-medium text-text-primary">
            Symbol
          </label>
          <input
            id="admin-symbol-input"
            type="text"
            value={symbol}
            onChange={(event) => setSymbol(event.target.value)}
            placeholder="e.g. RELIANCE.NS"
            className="h-9 w-40 rounded-md border border-[#16384F] bg-[#0A1824] px-2.5 text-sm text-text-primary focus:border-cyan-500 focus:outline-none font-mono"
          />
        </div>

        <div className="flex flex-col gap-1">
          <label htmlFor="admin-lookback-input" className="text-xs font-medium text-text-primary">
            Lookback (Days)
          </label>
          <input
            id="admin-lookback-input"
            type="number"
            value={lookbackDays}
            onChange={(e) => setLookbackDays(Number(e.target.value))}
            min={30}
            max={2000}
            className="h-9 w-24 rounded-md border border-[#16384F] bg-[#0A1824] px-2.5 text-sm text-text-primary focus:border-cyan-500 focus:outline-none font-mono"
          />
        </div>

        <button
          type="button"
          onClick={handlePrepareData}
          disabled={!canSubmit}
          className="h-9 rounded-md border border-cyan-500/50 hover:bg-cyan-500/10 px-3 text-sm font-medium text-cyan-300 transition-colors disabled:opacity-50"
          title="Validate NSE symbol, register instrument, backfill OHLCV history, and resolve verified logo without starting training"
        >
          {isOnboarding ? "Preparing…" : "Prepare & Verify Data"}
        </button>

        <button
          type="button"
          onClick={handleEnqueueBackground}
          disabled={!canSubmit}
          className="h-9 rounded-md bg-cyan-600 hover:bg-cyan-500 px-3.5 text-sm font-semibold text-white transition-colors disabled:opacity-50 shadow-md shadow-cyan-900/40"
        >
          {enqueueJob.isPending ? "Queuing…" : "Enqueue Background Job"}
        </button>

        <button
          type="button"
          onClick={handleTrain}
          disabled={!canSingleFamilySync}
          title={
            isAllSelected
              ? "Single-family synchronous endpoint does not accept family='all'. Use 'Enqueue Background Job' for all 5 trainable families."
              : "Train selected model family synchronously"
          }
          className="h-9 rounded-md bg-primary hover:bg-primary-600 px-3 text-sm font-medium text-white disabled:opacity-50"
        >
          {trainModel.isPending ? "Training…" : "Train"}
        </button>

        <button
          type="button"
          onClick={handleRetrain}
          disabled={!canSingleFamilySync}
          title={
            isAllSelected
              ? "Single-family synchronous endpoint does not accept family='all'. Use 'Enqueue Background Job' for all 5 trainable families."
              : "Retrain selected model family synchronously"
          }
          className="h-9 rounded-md border border-primary px-3 text-sm font-medium text-primary hover:bg-primary/10 disabled:opacity-50"
        >
          {retrainModel.isPending ? "Retraining…" : "Retrain"}
        </button>

        {symbol.trim().length > 0 && (
          <button
            type="button"
            onClick={() =>
              rollbackModel.mutate({
                symbol: symbol.trim().toUpperCase(),
                family: family === "all" ? "random_forest" : family,
              })
            }
            disabled={isBusy}
            className="h-9 rounded-md border border-amber-500/50 hover:bg-amber-500/10 px-3 text-sm font-medium text-amber-400 transition-colors disabled:opacity-50"
            title="Rollback active model to the previous champion"
          >
            {rollbackModel.isPending ? "Rolling back…" : "Rollback Model"}
          </button>
        )}
      </div>

      {isAllSelected && (
        <p className="rounded-md border border-cyan-500/25 bg-cyan-950/30 px-3 py-2 text-xs text-cyan-200">
          Synchronous <strong>Train</strong> and <strong>Retrain</strong> require a single family
          (<code>lstm</code>, <code>arima</code>, <code>prophet</code>, <code>random_forest</code>, or{" "}
          <code>xgboost</code>). Use <strong>Enqueue Background Job</strong> to safely queue all 5 trainable families
          (FinBERT is pretrained-only and never trained as a price-prediction model).
        </p>
      )}

      {onboardingError && (
        <p role="alert" className="rounded-md bg-danger/10 px-3 py-2 text-xs text-danger border border-danger/20">
          {onboardingError}
        </p>
      )}
      {onboardingResult && (
        <div
          role="status"
          className={`rounded-md px-3 py-2 text-xs border ${
            onboardingResult.ready_for_training
              ? "border-emerald-500/30 bg-emerald-950/30 text-emerald-300"
              : "border-amber-500/30 bg-amber-950/30 text-amber-300"
          }`}
        >
          <p className="font-medium">{onboardingResult.message}</p>
          <p className="mt-1 font-mono text-[11px] opacity-90">
            {onboardingResult.symbol} · {onboardingResult.name} · {onboardingResult.exchange} ·{" "}
            {onboardingResult.currency} · Bars: {onboardingResult.bars_count} · Logo:{" "}
            {onboardingResult.logo_status === "verified" ? "Verified" : "Needs verification (monogram fallback)"}
          </p>
        </div>
      )}

      {/* Real-time Background Training Jobs Monitor */}
      {jobsData && jobsData.jobs.length > 0 && (
        <div className="flex flex-col gap-2 rounded-md border border-[#16384F] bg-[#0A1824]/60 p-3 mt-1">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-text-primary flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-cyan-400" />
              Active & Recent Background Jobs ({jobsData.jobs.length})
            </span>
            <span className="text-[11px] font-mono text-text-secondary">Durable Redis Queue</span>
          </div>

          <div className="flex flex-col gap-2 max-h-56 overflow-y-auto pr-1">
            {jobsData.jobs.slice(0, 5).map((job) => (
              <div
                key={job.job_id}
                className="flex flex-col gap-1.5 rounded border border-[#1A3A52] bg-[#081520] p-2.5 text-xs"
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="font-mono font-semibold text-text-primary">
                      {job.symbol}
                    </span>
                    <span className="rounded bg-[#122A3E] px-1.5 py-0.5 text-[10px] uppercase text-cyan-300 font-mono">
                      {job.family}
                    </span>
                    <span
                      className={`rounded px-1.5 py-0.5 text-[10px] font-semibold uppercase ${
                        job.status === "completed"
                          ? "bg-emerald-950 text-emerald-400 border border-emerald-800"
                          : job.status === "running" || job.status === "validating"
                          ? "bg-cyan-950 text-cyan-400 border border-cyan-800 animate-pulse"
                          : job.status === "failed"
                          ? "bg-rose-950 text-rose-400 border border-rose-800"
                          : "bg-amber-950 text-amber-400 border border-amber-800"
                      }`}
                    >
                      {job.status}
                    </span>
                  </div>

                  {(job.status === "queued" || job.status === "running") && (
                    <button
                      type="button"
                      onClick={() => cancelJob.mutate(job.job_id)}
                      className="rounded border border-rose-500/40 px-2 py-0.5 text-[10px] text-rose-400 hover:bg-rose-500/10"
                    >
                      Cancel
                    </button>
                  )}
                  {job.status === "failed" && (
                    <button
                      type="button"
                      onClick={() =>
                        enqueueJob.mutate({
                          symbol: job.symbol,
                          family: job.family,
                          lookback_days: job.lookback_days ?? lookbackDays,
                        })
                      }
                      className="rounded border border-cyan-500/40 px-2 py-0.5 text-[10px] text-cyan-300 hover:bg-cyan-500/10"
                    >
                      Retry
                    </button>
                  )}
                </div>

                {/* Progress bar */}
                {(job.status === "running" || job.status === "validating") && (
                  <div className="w-full bg-[#122838] rounded-full h-1.5 overflow-hidden">
                    <div
                      className="bg-cyan-400 h-1.5 rounded-full transition-all duration-300"
                      style={{ width: `${Math.max(job.progress, 5)}%` }}
                    />
                  </div>
                )}

                <div className="flex items-center justify-between text-[11px] text-text-secondary">
                  <span className="truncate pr-2">{job.message}</span>
                  <span className="font-mono shrink-0">
                    {job.progress}% | {new Date(job.created_at).toLocaleTimeString()}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      <DeleteModelForm isBusy={isBusy} onDelete={(id) => deleteModel.mutate(id)} />

      {lastError && (
        <p role="alert" className="rounded-md bg-danger/10 px-3 py-2 text-sm text-danger border border-danger/20">
          {lastError instanceof Error ? lastError.message : "The request failed."}
        </p>
      )}
      {(trainModel.isSuccess ||
        retrainModel.isSuccess ||
        deleteModel.isSuccess ||
        enqueueJob.isSuccess ||
        rollbackModel.isSuccess ||
        promoteModel.isSuccess) && (
        <p role="status" className="rounded-md bg-success/10 px-3 py-2 text-sm text-success border border-success/20">
          Model registry updated successfully.
        </p>
      )}
    </Card>
  );
}

function DeleteModelForm({
  isBusy,
  onDelete,
}: {
  isBusy: boolean;
  onDelete: (modelVersionId: string) => void;
}) {
  const [modelVersionId, setModelVersionId] = useState("");

  return (
    <div className="flex flex-wrap items-end gap-2 border-t border-[#122B3F] pt-3">
      <div className="flex flex-col gap-1">
        <label htmlFor="admin-delete-id-input" className="text-xs font-medium text-text-primary">
          Model version id (to delete)
        </label>
        <input
          id="admin-delete-id-input"
          type="text"
          value={modelVersionId}
          onChange={(event) => setModelVersionId(event.target.value)}
          placeholder="UUID"
          className="h-9 w-72 rounded-md border border-[#16384F] bg-[#0A1824] px-2 text-sm text-text-primary font-mono focus:border-danger focus:outline-none"
        />
      </div>
      <button
        type="button"
        onClick={() => {
          if (modelVersionId.trim().length > 0) onDelete(modelVersionId.trim());
        }}
        disabled={isBusy || modelVersionId.trim().length === 0}
        className="h-9 rounded-md border border-danger px-3 text-sm font-medium text-danger hover:bg-danger/10 disabled:opacity-50"
      >
        Delete
      </button>
    </div>
  );
}

/**
 * ModelStatus — the "Model Status" panel showing all 6 required model
 * families (Document 4 §10.8's ModelVersion lifecycle), each family's
 * active version tag/training date/validation metrics if one exists.
 */
export function ModelStatus({ symbol }: { symbol?: string }) {
  const [activeStock, setActiveStock] = useState<string | undefined>(symbol);
  const { data, isLoading, isError, error } = useModelStatus(activeStock);
  const promoteModel = usePromoteModel();

  if (isLoading) {
    return (
      <Card
        role="status"
        aria-live="polite"
        className="flex h-40 items-center justify-center animate-pulse bg-primary-50"
      >
        <span className="sr-only">Loading model status…</span>
      </Card>
    );
  }

  if (isError) {
    if (error instanceof Error && error.message.toLowerCase().includes("permission")) {
      return null;
    }
    return (
      <Card role="alert" className="border-danger/40 bg-danger/5 text-danger">
        Failed to load model status{error instanceof Error ? `: ${error.message}` : "."}
      </Card>
    );
  }

  if (!data) return null;

  return (
    <div className="flex flex-col gap-3">
      <Card className="flex flex-col gap-3">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-primary-100 pb-2">
          <div>
            <h3 className="text-sm font-semibold text-text-primary">Model Status</h3>
            <p className="text-xs text-text-secondary">
              Active operational production models registered in the model registry
              {activeStock ? ` for ${activeStock}` : ""}.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2 self-start sm:self-auto">
            {data.next_scheduled_evaluation && (
              <span className="rounded bg-cyan-950/60 px-2 py-0.5 text-[10px] font-mono text-cyan-300 border border-cyan-500/30">
                Next Auto-Eval:{" "}
                {new Date(data.next_scheduled_evaluation).toLocaleString("en-IN", {
                  day: "2-digit",
                  month: "short",
                  hour: "2-digit",
                  minute: "2-digit",
                })}
              </span>
            )}
            <span className="rounded bg-success/10 px-2 py-0.5 text-[11px] font-medium text-success border border-success/20">
              Live Production Registry
            </span>
          </div>
        </div>

        <ul className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {data.families.map((family) => {
            const isFinbert = family.family === "finbert";
            const cutoffEnd = family.active_version?.training_data_range_end;
            const cutoffStart = family.active_version?.training_data_range_start;
            return (
              <li
                key={family.family}
                className="flex flex-col gap-1 rounded-md border border-primary-100 p-3 text-sm bg-surface/50"
              >
                <div className="flex items-center justify-between">
                  <span className="font-medium text-text-primary">
                    {FAMILY_LABELS[family.family] ?? family.family}
                  </span>
                  <span
                    className={`text-xs ${
                      family.active_version ? "text-success" : "text-text-secondary"
                    }`}
                  >
                    {isFinbert && family.active_version
                      ? "Pretrained · Active"
                      : family.active_version
                      ? "Active"
                      : "Not trained"}
                  </span>
                </div>
                {family.active_version && (
                  <>
                    <p className="text-xs text-text-secondary font-mono truncate">
                      Version: {family.active_version.version_tag}
                    </p>
                    <p className="text-xs text-text-secondary">
                      {isFinbert ? "Model Release" : "Trained"}:{" "}
                      {new Date(family.active_version.trained_at).toLocaleDateString()}
                    </p>
                    {cutoffEnd && (
                      <p className="text-[11px] font-mono text-cyan-400/90">
                        Data Cutoff:{" "}
                        {cutoffStart ? `${cutoffStart.slice(0, 10)} → ` : ""}
                        {cutoffEnd.slice(0, 10)}
                      </p>
                    )}
                    {family.active_version.validation_metrics &&
                      Object.keys(family.active_version.validation_metrics).length > 0 && (
                        <div className="mt-1 border-t border-primary-100/60 pt-1 text-[11px] font-mono text-text-secondary space-y-1">
                          <div>
                            <span className="font-semibold text-text-primary">Metrics: </span>
                            {Object.entries(family.active_version.validation_metrics)
                              .filter(([k]) => k !== "status" && k !== "promoted")
                              .slice(0, 4)
                              .map(([k, v]) => `${k}: ${typeof v === "number" ? v.toFixed(3) : v}`)
                              .join(", ")}
                          </div>
                          {typeof family.active_version.validation_metrics.accuracy === "number" &&
                            typeof family.active_version.validation_metrics.majority_baseline_accuracy ===
                              "number" &&
                            family.active_version.validation_metrics.accuracy <
                              family.active_version.validation_metrics.majority_baseline_accuracy && (
                              <div className="rounded border border-amber-500/40 bg-amber-950/40 px-2 py-0.5 text-[10px] font-mono text-amber-300">
                                Governance Flag: Below majority baseline (Research / Shadow Mode)
                              </div>
                            )}
                        </div>
                      )}
                  </>
                )}
                <p className="text-xs text-text-secondary mt-auto pt-1">
                  {family.version_count} version(s) total
                </p>
              </li>
            );
          })}
        </ul>

        {/* Uncertainty & Operational Limitations Notice */}
        <div className="rounded-md border border-amber-500/20 bg-amber-500/5 p-3 text-xs text-text-secondary space-y-1">
          <p className="font-semibold text-amber-400">Model Uncertainty & Risk Limitations</p>
          <p className="leading-relaxed">
            Financial price time series are non-stationary with stochastic volatility. Forecast confidence intervals
            reflect historical error distributions and do not guarantee future gains. Recommendations between
            40% and 60% probability consensus automatically trigger conservative capital preservation (HOLD).
          </p>
        </div>

        {/* Distinction: Live Active Models vs Offline Experimental Benchmarks */}
        <div className="rounded-md border border-cyan-500/20 bg-cyan-950/20 p-3 text-xs text-text-secondary space-y-1">
          <div className="flex items-center justify-between">
            <span className="font-semibold text-cyan-400">Active Consensus vs. Experimental Benchmarks</span>
            <span className="rounded bg-cyan-900/50 px-2 py-0.5 text-[10px] font-mono text-cyan-300">Architecture Policy</span>
          </div>
          <p className="leading-relaxed">
            <strong>Active Production Consensus:</strong> 4-model weighted ensemble consisting of XGBoost (35%),
            Random Forest (30%), LSTM (20%), and ARIMA (15%) with FinBERT news sentiment gating.
          </p>
          <p className="leading-relaxed text-[11px] text-[#91AFC0]">
            <strong>Experimental Research Benchmarks:</strong> Candidate models (regularized rolling 1-step ARIMA,
            univariate LSTM, and dynamic fallback ensembles) are research artifacts evaluated in{" "}
            <code className="text-cyan-300 font-mono">data/experimental_models/</code>. They are not active in live execution
            without rigorous forward walk-forward validation.
          </p>
        </div>
      </Card>

      <RequireRole allowedRoles={ADMIN_ROLES}>
        <ModelAdminPanel
          selectedStock={activeStock}
          onSelectStock={(sym) => setActiveStock(sym)}
        />
      </RequireRole>
    </div>
  );
}
