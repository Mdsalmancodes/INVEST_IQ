"use client";

import { CheckCircle2, Clock, History, XCircle, AlertCircle } from "lucide-react";

import { usePredictionHistory } from "../hooks/useAi";
import { formatCurrency, resolveCurrency } from "../../../lib/currency";

export interface PredictionHistoryProps {
  symbol: string;
}

function formatDate(iso: string): string {
  return new Date(iso).toLocaleString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

/**
 * PredictionHistory — Immutable reconciled audit trail of historical AI ensemble forecasts
 * with reference price, forecasted price, matched target trading session close,
 * absolute/percentage error, directional accuracy, and model version lineage.
 */
export function PredictionHistory({ symbol }: PredictionHistoryProps) {
  const { data, isLoading, isError, error } = usePredictionHistory(symbol);
  const currency = resolveCurrency(symbol);

  if (isLoading) {
    return (
      <div
        role="status"
        aria-live="polite"
        className="flex h-32 items-center justify-center rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-5 animate-pulse"
      >
        <span className="font-mono text-xs text-[#91AFC0]">Loading prediction history…</span>
      </div>
    );
  }

  if (isError) {
    return (
      <div
        role="alert"
        className="rounded-2xl border border-rose-500/40 bg-rose-950/30 p-4 text-xs font-mono text-[#FF4867]"
      >
        Failed to load prediction history{error instanceof Error ? `: ${error.message}` : "."}
      </div>
    );
  }

  if (!data || data.items.length === 0) {
    return (
      <div className="flex h-32 items-center justify-center rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-5 text-sm font-mono text-[#91AFC0]">
        No prediction history yet for {symbol}.
      </div>
    );
  }

  const reconciledItems = data.items.filter(
    (r) => r.actual_price !== null && r.actual_price !== undefined
  );
  const dirEvaluated = reconciledItems.filter(
    (r) => r.direction_correct !== null && r.direction_correct !== undefined
  );
  const dirHits = dirEvaluated.filter((r) => r.direction_correct === true).length;
  const hitRatePct =
    dirEvaluated.length > 0 ? ((dirHits / dirEvaluated.length) * 100).toFixed(1) : null;
  const mapeValues = reconciledItems
    .map((r) => r.percentage_error)
    .filter((v): v is number => typeof v === "number");
  const meanMape =
    mapeValues.length > 0
      ? (mapeValues.reduce((a, b) => a + b, 0) / mapeValues.length).toFixed(2)
      : null;

  return (
    <div className="rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-5 sm:p-6 backdrop-blur-xl shadow-[0_8px_32px_rgba(0,0,0,0.7)]">
      <div className="flex flex-wrap items-center justify-between border-b border-cyan-500/15 pb-4 mb-4 gap-3">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-cyan-950/60 border border-cyan-500/30 text-cyan-400">
            <History className="h-4 w-4" />
          </div>
          <div>
            <h3 className="text-base font-bold text-[#F3F8FC]">
              Reconciled Prediction History
            </h3>
            <p className="text-[11px] font-mono text-[#91AFC0]">
              Audited Deduplicated Forecasts &amp; OHLCV Session Reconciliation for {symbol}
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2 text-[11px] font-mono">
          <span className="rounded-full bg-cyan-950/80 px-3 py-1 text-cyan-300 border border-cyan-500/30">
            {reconciledItems.length}/{data.items.length} Reconciled
          </span>
          {meanMape !== null && (
            <span className="rounded-full bg-[#020B12] px-3 py-1 text-[#F3F8FC] border border-cyan-500/20">
              MAPE: {meanMape}%
            </span>
          )}
          {hitRatePct !== null && (
            <span
              className="rounded-full bg-emerald-950/60 px-3 py-1 text-emerald-300 border border-emerald-500/30"
              title="1D point-price forecast direction vs actual next-session close (distinct from classifier validation accuracy and trading strategy win rate)"
            >
              Forecast-Price Dir. Accuracy: {hitRatePct}% ({dirHits}/{dirEvaluated.length})
            </span>
          )}
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs font-mono">
          <thead>
            <tr className="border-b border-cyan-500/15 text-[#91AFC0] uppercase text-[10px] tracking-wider sticky top-0 bg-[#071824]">
              <th className="pb-3 pr-3">Predicted / Cutoff</th>
              <th className="pb-3 pr-3">Target Session</th>
              <th className="pb-3 pr-3">Ref. Price</th>
              <th className="pb-3 pr-3">Forecast</th>
              <th className="pb-3 pr-3">Conviction</th>
              <th className="pb-3 pr-3">Actual Close</th>
              <th className="pb-3 pr-3">Error (Abs / %)</th>
              <th className="pb-3 pr-3">Direction</th>
              <th className="pb-3">Model Lineage</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-cyan-500/10">
            {data.items.map((run) => {
              const status = run.reconciliation_status;
              const isReconciled = run.actual_price !== null && run.actual_price !== undefined;
              const versionEntries = run.model_versions
                ? Object.entries(run.model_versions)
                : [];

              return (
                <tr key={run.id} className="hover:bg-cyan-950/20 transition-colors">
                  <td className="py-3 pr-3 text-[#91AFC0] whitespace-nowrap">
                    <div>{formatDate(run.created_at)}</div>
                    {run.market_data_cutoff && (
                      <div className="text-[10px] text-[#91AFC0]/70">
                        Cutoff: {run.market_data_cutoff}
                      </div>
                    )}
                  </td>
                  <td className="py-3 pr-3 text-[#91AFC0] whitespace-nowrap">
                    <div>{run.target_session_date ?? "Next Session"}</div>
                    <div className="text-[10px] text-cyan-400/80">
                      +{run.forecast_horizon_days ?? 1}D Horizon
                    </div>
                  </td>
                  <td className="py-3 pr-3 text-[#91AFC0] whitespace-nowrap">
                    {run.reference_price !== null && run.reference_price !== undefined
                      ? formatCurrency(run.reference_price, currency)
                      : "—"}
                  </td>
                  <td className="py-3 pr-3 font-bold text-[#F3F8FC] whitespace-nowrap">
                    {formatCurrency(run.ensemble_price, currency)}
                  </td>
                  <td className="py-3 pr-3 text-cyan-400 font-bold whitespace-nowrap">
                    {Math.round(run.ensemble_confidence * 100)}%
                  </td>
                  <td className="py-3 pr-3 whitespace-nowrap">
                    {isReconciled ? (
                      <span className="font-bold text-[#F3F8FC]">
                        {formatCurrency(run.actual_price as number, currency)}
                      </span>
                    ) : status === "pending" ? (
                      <span className="inline-flex items-center gap-1 rounded bg-amber-950/50 px-2 py-0.5 text-[10px] text-amber-300 border border-amber-500/30">
                        <Clock className="h-3 w-3" />
                        Pending
                      </span>
                    ) : status === "unavailable" ? (
                      <span className="inline-flex items-center gap-1 rounded bg-slate-900/70 px-2 py-0.5 text-[10px] text-slate-400 border border-slate-600/40">
                        <AlertCircle className="h-3 w-3" />
                        Unavailable
                      </span>
                    ) : (
                      <span className="text-[#91AFC0]">—</span>
                    )}
                  </td>
                  <td className="py-3 pr-3 whitespace-nowrap text-[#91AFC0]">
                    {run.absolute_error !== null &&
                    run.absolute_error !== undefined &&
                    run.percentage_error !== null &&
                    run.percentage_error !== undefined ? (
                      <span>
                        {formatCurrency(run.absolute_error, currency)}{" "}
                        <span
                          className={
                            run.percentage_error <= 2.0
                              ? "text-[#00DFA2]"
                              : run.percentage_error <= 5.0
                              ? "text-amber-300"
                              : "text-[#FF4867]"
                          }
                        >
                          ({run.percentage_error.toFixed(2)}%)
                        </span>
                      </span>
                    ) : (
                      "—"
                    )}
                  </td>
                  <td className="py-3 pr-3 whitespace-nowrap">
                    {run.direction_correct === true ? (
                      <span className="inline-flex items-center gap-1 rounded bg-emerald-950/60 px-2 py-0.5 text-[10px] text-[#00DFA2] border border-emerald-500/30">
                        <CheckCircle2 className="h-3 w-3" />
                        Hit
                      </span>
                    ) : run.direction_correct === false ? (
                      <span className="inline-flex items-center gap-1 rounded bg-rose-950/60 px-2 py-0.5 text-[10px] text-[#FF4867] border border-rose-500/30">
                        <XCircle className="h-3 w-3" />
                        Miss
                      </span>
                    ) : (
                      <span className="text-[10px] text-[#91AFC0]">
                        {status === "pending"
                          ? "Pending"
                          : status === "unavailable"
                          ? "N/A"
                          : "—"}
                      </span>
                    )}
                  </td>
                  <td className="py-3 text-[#91AFC0]">
                    {versionEntries.length > 0 ? (
                      <div className="flex flex-wrap gap-1">
                        {versionEntries.map(([fam, ver]) => (
                          <span
                            key={fam}
                            className="rounded bg-[#020B12] px-1.5 py-0.5 text-[9px] border border-cyan-500/20"
                          >
                            {fam}:{ver}
                          </span>
                        ))}
                      </div>
                    ) : (
                      <span className="rounded bg-[#020B12] px-2 py-0.5 border border-cyan-500/20">
                        {run.data_quality}
                      </span>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
