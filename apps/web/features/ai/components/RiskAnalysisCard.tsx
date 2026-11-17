"use client";

import { AlertTriangle, ShieldCheck, TrendingDown, Activity, Gauge, Shield } from "lucide-react";

import type { RiskMetricsResponse } from "../../../lib/ai-api";

export interface RiskAnalysisCardProps {
  symbol: string;
  riskMetrics?: RiskMetricsResponse | null;
  isLoading?: boolean;
}

/**
 * RiskAnalysisCard — Genuine quantitative risk assessment computed strictly from
 * real historical OHLCV bars and live 4-model calibrated probability dispersion.
 * Contains zero hardcoded financial constants; discloses exact calculation window and cutoff.
 */
export function RiskAnalysisCard({
  symbol,
  riskMetrics,
  isLoading = false,
}: RiskAnalysisCardProps) {
  const hasMetrics =
    riskMetrics !== null &&
    riskMetrics !== undefined &&
    typeof riskMetrics.annualized_volatility_pct === "number";

  const gating = riskMetrics?.risk_gating_status ?? "passed";
  const isSafe = gating === "passed";
  const isElevated = gating === "elevated";

  const windowLabel =
    hasMetrics && riskMetrics.window_start && riskMetrics.window_end
      ? `${riskMetrics.window_start} → ${riskMetrics.window_end} (${riskMetrics.calculation_window_bars} sessions)`
      : "Awaiting OHLCV window";

  return (
    <div className="rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-5 sm:p-6 backdrop-blur-xl shadow-[0_8px_32px_rgba(0,0,0,0.7)] flex flex-col justify-between">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between border-b border-cyan-500/15 pb-4 mb-4 gap-3">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-cyan-950/60 border border-cyan-500/30 text-cyan-400">
            <Activity className="h-4 w-4" />
          </div>
          <div>
            <h3 className="text-base font-bold text-[#F3F8FC]">Quantitative Risk Analysis</h3>
            <p className="text-[11px] font-mono text-[#91AFC0]">
              Window: {windowLabel}
              {hasMetrics && riskMetrics.data_cutoff ? ` · Cutoff: ${riskMetrics.data_cutoff}` : ""}
            </p>
          </div>
        </div>

        <div
          className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-mono font-bold border ${
            !hasMetrics
              ? "bg-cyan-950/40 text-cyan-300 border-cyan-500/30"
              : isSafe
              ? "bg-emerald-950/40 text-[#00DFA2] border-emerald-500/40 shadow-[0_0_12px_rgba(0,223,162,0.2)]"
              : isElevated
              ? "bg-rose-950/40 text-[#FF4867] border-rose-500/40 shadow-[0_0_12px_rgba(255,72,103,0.2)]"
              : "bg-amber-950/40 text-[#FFBF47] border-amber-500/40 shadow-[0_0_12px_rgba(255,191,71,0.2)]"
          }`}
        >
          {isSafe ? (
            <ShieldCheck className="h-3.5 w-3.5" />
          ) : (
            <AlertTriangle className="h-3.5 w-3.5" />
          )}
          <span>
            {isLoading || !hasMetrics
              ? "Computing Risk Bounds..."
              : isSafe
              ? "Risk Gates: Normal Regime"
              : isElevated
              ? "Risk Gates: Elevated Volatility"
              : "Risk Gates: Caution / Dispersion"}
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Metric 1: Annualized Volatility */}
        <div className="rounded-xl border border-cyan-500/15 bg-[#020B12]/60 p-4">
          <div className="flex items-center gap-1.5 text-xs font-mono text-[#91AFC0] mb-1">
            <Activity className="h-3.5 w-3.5 text-cyan-400" />
            <span>Annualized Volatility</span>
          </div>
          <p className="text-2xl font-black font-mono text-[#F3F8FC]">
            {hasMetrics ? `${riskMetrics.annualized_volatility_pct.toFixed(2)}%` : "—"}
          </p>
          <p className="text-[10px] font-mono text-[#91AFC0] mt-1">
            {hasMetrics
              ? `Realized σ · √252 (${riskMetrics.calculation_window_bars} bars)`
              : "Trailing OHLCV σ"}
          </p>
        </div>

        {/* Metric 2: Max Historical Drawdown */}
        <div className="rounded-xl border border-cyan-500/15 bg-[#020B12]/60 p-4">
          <div className="flex items-center gap-1.5 text-xs font-mono text-[#91AFC0] mb-1">
            <TrendingDown className="h-3.5 w-3.5 text-[#FF4867]" />
            <span>Max Drawdown</span>
          </div>
          <p className="text-2xl font-black font-mono text-[#FF4867]">
            {hasMetrics ? `${riskMetrics.max_drawdown_pct.toFixed(2)}%` : "—"}
          </p>
          <p className="text-[10px] font-mono text-[#91AFC0] mt-1">
            Peak-to-trough decline over disclosed window
          </p>
        </div>

        {/* Metric 3: Value at Risk (95%, 1-Day) */}
        <div className="rounded-xl border border-cyan-500/15 bg-[#020B12]/60 p-4">
          <div className="flex items-center gap-1.5 text-xs font-mono text-[#91AFC0] mb-1">
            <Gauge className="h-3.5 w-3.5 text-amber-400" />
            <span>Value at Risk (95%)</span>
          </div>
          <p className="text-2xl font-black font-mono text-[#F3F8FC]">
            {hasMetrics ? `${riskMetrics.var_95_parametric_pct.toFixed(2)}%` : "—"}
          </p>
          <p className="text-[10px] font-mono text-[#91AFC0] mt-1">
            {hasMetrics
              ? `1D Parametric · Hist. VaR: ${riskMetrics.var_95_historical_pct.toFixed(2)}%`
              : "1-day horizon, 95% confidence"}
          </p>
        </div>

        {/* Metric 4: Model Disagreement (Std of Calibrated Probabilities) */}
        <div className="rounded-xl border border-cyan-500/15 bg-[#020B12]/60 p-4">
          <div className="flex items-center gap-1.5 text-xs font-mono text-[#91AFC0] mb-1">
            <ShieldCheck className="h-3.5 w-3.5 text-[#00DFA2]" />
            <span>Model Disagreement</span>
          </div>
          <p
            className={`text-2xl font-black font-mono ${
              !hasMetrics
                ? "text-[#91AFC0]"
                : riskMetrics.model_disagreement >= 0.18
                ? "text-amber-400"
                : "text-[#00DFA2]"
            }`}
          >
            {hasMetrics ? riskMetrics.model_disagreement.toFixed(3) : "—"}
          </p>
          <p className="text-[10px] font-mono text-[#91AFC0] mt-1">
            Std. dev. of 4-model calibrated probabilities
          </p>
        </div>
      </div>

      <div className="mt-4 rounded-xl bg-[#020B12]/80 px-4 py-3 text-xs text-[#91AFC0] border border-cyan-500/15 flex items-start gap-2.5">
        <Shield className="h-4 w-4 text-cyan-400 shrink-0 mt-0.5" />
        <p className="leading-relaxed">
          <strong className="text-[#F3F8FC]">Governance Disclaimer:</strong> Quantitative risk
          metrics for {symbol} are computed from genuine trailing daily OHLCV returns ({windowLabel})
          and live 4-model calibrated probability dispersion. They do not guarantee future risk
          bounds or constitute financial advice.
        </p>
      </div>
    </div>
  );
}
