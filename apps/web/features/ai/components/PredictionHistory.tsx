"use client";

import { History } from "lucide-react";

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
 * PredictionHistory — Immutable audit trail of historical AI ensemble forecasts
 * with sticky table headers, data quality status, and actual vs forecasted prices.
 */
export function PredictionHistory({ symbol }: PredictionHistoryProps) {
  const { data, isLoading, isError, error } = usePredictionHistory(symbol);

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

  return (
    <div className="rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-5 sm:p-6 backdrop-blur-xl shadow-[0_8px_32px_rgba(0,0,0,0.7)]">
      <div className="flex items-center justify-between border-b border-cyan-500/15 pb-4 mb-4">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-cyan-950/60 border border-cyan-500/30 text-cyan-400">
            <History className="h-4 w-4" />
          </div>
          <div>
            <h3 className="text-base font-bold text-[#F3F8FC]">Prediction History</h3>
            <p className="text-[11px] font-mono text-[#91AFC0]">
              Audited Historical Model Runs for {symbol}
            </p>
          </div>
        </div>

        <span className="rounded-full bg-cyan-950/80 px-3 py-1 text-xs font-mono text-cyan-300 border border-cyan-500/30">
          IMMUTABLE LEDGER
        </span>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs font-mono">
          <thead>
            <tr className="border-b border-cyan-500/15 text-[#91AFC0] uppercase text-[10px] tracking-wider sticky top-0 bg-[#071824]">
              <th className="pb-3 pr-4">Date</th>
              <th className="pb-3 pr-4">Ensemble Price</th>
              <th className="pb-3 pr-4">Confidence</th>
              <th className="pb-3 pr-4">Actual Price</th>
              <th className="pb-3">Data Quality</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-cyan-500/10">
            {data.items.map((run) => (
              <tr key={run.id} className="hover:bg-cyan-950/20 transition-colors">
                <td className="py-3 pr-4 text-[#91AFC0] whitespace-nowrap">
                  {formatDate(run.created_at)}
                </td>
                <td className="py-3 pr-4 font-bold text-[#F3F8FC]">
                  {formatCurrency(run.ensemble_price, resolveCurrency(symbol))}
                </td>
                <td className="py-3 pr-4 text-cyan-400 font-bold">
                  {Math.round(run.ensemble_confidence * 100)}%
                </td>
                <td className="py-3 pr-4 text-[#91AFC0]">
                  {run.actual_price !== null
                    ? formatCurrency(run.actual_price, resolveCurrency(symbol))
                    : "—"}
                </td>
                <td className="py-3 text-[#91AFC0]">
                  <span className="rounded bg-[#020B12] px-2 py-0.5 border border-cyan-500/20">
                    {run.data_quality}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
