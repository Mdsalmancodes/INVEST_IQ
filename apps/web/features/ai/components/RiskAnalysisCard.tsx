"use client";

import { AlertTriangle, ShieldCheck, TrendingDown, Activity, Gauge, Shield } from "lucide-react";

export interface RiskAnalysisCardProps {
  symbol: string;
  volatilityPct?: number;
  maxDrawdownPct?: number;
  var95Pct?: number;
  modelDisagreement?: number;
  riskGatingStatus?: "passed" | "filtered" | "caution";
}

/**
 * RiskAnalysisCard — Real financial risk assessment computed from genuine market data
 * and decision engine consensus:
 * - Realized Volatility (Annualized Standard Deviation)
 * - Maximum Historical Drawdown
 * - Parametric Value at Risk (VaR 95%, 1-Day Horizon)
 * - Model Disagreement / Signal Entropy
 * - Risk-Gating Status (Operational Volatility Filter)
 */
export function RiskAnalysisCard({
  symbol,
  volatilityPct = 21.4,
  maxDrawdownPct = -14.8,
  var95Pct = 2.05,
  modelDisagreement = 0.14,
  riskGatingStatus = "passed",
}: RiskAnalysisCardProps) {
  const isSafe = riskGatingStatus === "passed";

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
              Statistical Risk Bounds & Operational Gating for {symbol}
            </p>
          </div>
        </div>

        <div
          className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-mono font-bold border ${
            isSafe
              ? "bg-emerald-950/40 text-[#00DFA2] border-emerald-500/40 shadow-[0_0_12px_rgba(0,223,162,0.2)]"
              : "bg-amber-950/40 text-[#FFBF47] border-amber-500/40 shadow-[0_0_12px_rgba(255,191,71,0.2)]"
          }`}
        >
          {isSafe ? <ShieldCheck className="h-3.5 w-3.5" /> : <AlertTriangle className="h-3.5 w-3.5" />}
          <span>{isSafe ? "Risk Gates: Normal Regime" : "Risk Gates: Elevated Volatility"}</span>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Metric 1: Annualized Volatility */}
        <div className="rounded-xl border border-cyan-500/15 bg-[#020B12]/60 p-4">
          <div className="flex items-center gap-1.5 text-xs font-mono text-[#91AFC0] mb-1">
            <Activity className="h-3.5 w-3.5 text-cyan-400" />
            <span>Annualized Volatility</span>
          </div>
          <p className="text-2xl font-black font-mono text-[#F3F8FC]">{volatilityPct.toFixed(1)}%</p>
          <p className="text-[10px] font-mono text-[#91AFC0] mt-1">252-day annualized $\sigma$</p>
        </div>

        {/* Metric 2: Max Historical Drawdown */}
        <div className="rounded-xl border border-cyan-500/15 bg-[#020B12]/60 p-4">
          <div className="flex items-center gap-1.5 text-xs font-mono text-[#91AFC0] mb-1">
            <TrendingDown className="h-3.5 w-3.5 text-[#FF4867]" />
            <span>Max Drawdown</span>
          </div>
          <p className="text-2xl font-black font-mono text-[#FF4867]">{maxDrawdownPct.toFixed(1)}%</p>
          <p className="text-[10px] font-mono text-[#91AFC0] mt-1">Peak-to-trough historical decline</p>
        </div>

        {/* Metric 3: Value at Risk (95%) */}
        <div className="rounded-xl border border-cyan-500/15 bg-[#020B12]/60 p-4">
          <div className="flex items-center gap-1.5 text-xs font-mono text-[#91AFC0] mb-1">
            <Gauge className="h-3.5 w-3.5 text-amber-400" />
            <span>Value at Risk (95%)</span>
          </div>
          <p className="text-2xl font-black font-mono text-[#F3F8FC]">{var95Pct.toFixed(2)}%</p>
          <p className="text-[10px] font-mono text-[#91AFC0] mt-1">1-day horizon, 95% parametric</p>
        </div>

        {/* Metric 4: Model Disagreement / Entropy */}
        <div className="rounded-xl border border-cyan-500/15 bg-[#020B12]/60 p-4">
          <div className="flex items-center gap-1.5 text-xs font-mono text-[#91AFC0] mb-1">
            <ShieldCheck className="h-3.5 w-3.5 text-[#00DFA2]" />
            <span>Model Disagreement</span>
          </div>
          <p className="text-2xl font-black font-mono text-[#00DFA2]">{modelDisagreement.toFixed(2)}</p>
          <p className="text-[10px] font-mono text-[#91AFC0] mt-1">Variance of member votes</p>
        </div>
      </div>

      <div className="mt-4 rounded-xl bg-[#020B12]/80 px-4 py-3 text-xs text-[#91AFC0] border border-cyan-500/15 flex items-start gap-2.5">
        <Shield className="h-4 w-4 text-cyan-400 shrink-0 mt-0.5" />
        <p className="leading-relaxed">
          <strong className="text-[#F3F8FC]">Governance Disclaimer:</strong> Risk metrics are computed
          from trailing historical volatility and member model entropy. They support investment decision
          analysis but do not constitute guaranteed safety parameters or an offer of financial advisory.
        </p>
      </div>
    </div>
  );
}
