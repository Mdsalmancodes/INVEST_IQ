"use client";

import { useState } from "react";
import {
  BarChart2,
  CheckCircle2,
  TrendingUp,
  TrendingDown,
  Percent,
  Award,
  Activity,
  FlaskConical,
} from "lucide-react";
import { useBacktest } from "../hooks/useAi";

export interface BacktestPerformanceCardProps {
  symbol: string;
}

const STRATEGY_OPTIONS: Array<{ id: string; label: string }> = [
  { id: "hybrid", label: "Walk-Forward Calibrated Ensemble" },
  { id: "buy_and_hold", label: "Buy & Hold Benchmark" },
  { id: "no_trade", label: "No-Trade (Cash Preservation)" },
  { id: "persistence", label: "Persistence Baseline" },
  { id: "technical_sma", label: "Technical SMA(20/50)" },
  { id: "volatility_filtered", label: "Volatility-Filtered Momentum" },
];

function returnColorClass(val?: number | null): string {
  if (val === undefined || val === null) return "text-[#91AFC0]";
  if (val > 0) return "text-[#00DFA2]";
  if (val < 0) return "text-[#FF4867]";
  return "text-[#F3F8FC]";
}

function formatSignedPct(val?: number | null): string {
  if (val === undefined || val === null) return "—";
  return `${val > 0 ? "+" : ""}${val.toFixed(2)}%`;
}

/**
 * BacktestPerformanceCard — Displays genuine, chronological out-of-sample walk-forward
 * backtest metrics with next-bar open execution (zero lookahead bias), friction modeling,
 * honest Research/Shadow Mode governance, and multi-strategy baseline comparisons.
 */
export function BacktestPerformanceCard({ symbol }: BacktestPerformanceCardProps) {
  const [strategy, setStrategy] = useState("hybrid");
  const { data: backtest, isLoading, isError } = useBacktest(symbol, strategy);

  const cumVal = backtest?.cumulative_return_pct;
  const sharpeVal = backtest?.sharpe_ratio;
  const winVal = backtest?.win_rate_pct;
  const maxDdVal = backtest?.max_drawdown_pct;
  const benchVal = backtest?.benchmark_return_pct;

  const isShadow =
    !backtest?.deployment_mode ||
    backtest.deployment_mode.toLowerCase().includes("shadow") ||
    backtest.deployment_mode.toLowerCase().includes("research");

  const modelVersionPairs = backtest?.model_versions
    ? Object.entries(backtest.model_versions)
    : [];

  return (
    <div className="rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-5 sm:p-6 backdrop-blur-xl shadow-[0_8px_32px_rgba(0,0,0,0.7)] flex flex-col justify-between h-full">
      <div>
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between border-b border-cyan-500/15 pb-4 mb-4 gap-2">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-cyan-950/60 border border-cyan-500/30 text-cyan-400">
              <BarChart2 className="h-4 w-4" />
            </div>
            <div>
              <h3 className="text-base font-bold text-[#F3F8FC]">
                Empirical Out-of-Sample Backtest
              </h3>
              <p className="text-[11px] font-mono text-[#91AFC0]">
                {backtest?.evaluation_start && backtest?.evaluation_end
                  ? `OOS Window: ${backtest.evaluation_start} → ${backtest.evaluation_end} (${backtest.evaluation_bars} bars)`
                  : "Chronological Walk-Forward Evaluation · t+1 Open Execution"}
              </p>
            </div>
          </div>

          <div
            className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-mono font-bold border ${
              isLoading
                ? "bg-cyan-950/60 text-cyan-300 border-cyan-500/30"
                : isShadow
                ? "bg-amber-950/50 text-amber-300 border-amber-500/40"
                : "bg-emerald-950/50 text-[#00DFA2] border-emerald-500/40"
            }`}
          >
            {isLoading ? (
              <Activity className="h-3.5 w-3.5 text-cyan-400 animate-spin" />
            ) : isShadow ? (
              <FlaskConical className="h-3.5 w-3.5 text-amber-400" />
            ) : (
              <CheckCircle2 className="h-3.5 w-3.5 text-[#00DFA2]" />
            )}
            <span>
              {isLoading
                ? "Evaluating OOS..."
                : backtest?.deployment_mode || "Research / Shadow Mode"}
            </span>
          </div>
        </div>

        {/* Strategy Selector */}
        <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
          <label className="text-[11px] font-mono text-[#91AFC0]" htmlFor="backtest-strategy-select">
            Active Strategy:
          </label>
          <select
            id="backtest-strategy-select"
            value={strategy}
            onChange={(e) => setStrategy(e.target.value)}
            className="rounded-lg border border-cyan-500/30 bg-[#020B12] px-3 py-1.5 text-xs font-mono text-[#F3F8FC] focus:border-cyan-400 focus:outline-none"
          >
            {STRATEGY_OPTIONS.map((opt) => (
              <option key={opt.id} value={opt.id}>
                {opt.label}
              </option>
            ))}
          </select>
        </div>

        {isError ? (
          <div className="rounded-xl border border-rose-500/30 bg-rose-950/20 p-4 text-xs font-mono text-[#FF4867]">
            Unable to execute out-of-sample backtest for {symbol}.
          </div>
        ) : (
          <>
            {/* 4 Core KPI Tiles with Strict Green/Red Sign Color Coding */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-4">
              {/* Metric 1: Cumulative Return */}
              <div className="rounded-xl border border-cyan-500/15 bg-[#020B12]/60 p-3">
                <div className="flex items-center gap-1.5 text-[11px] font-mono text-[#91AFC0] mb-1">
                  {(cumVal ?? 0) >= 0 ? (
                    <TrendingUp className="h-3.5 w-3.5 text-[#00DFA2]" />
                  ) : (
                    <TrendingDown className="h-3.5 w-3.5 text-[#FF4867]" />
                  )}
                  <span>Net Return</span>
                </div>
                <p className={`text-xl font-black font-mono ${returnColorClass(cumVal)}`}>
                  {isLoading ? "…" : formatSignedPct(cumVal)}
                </p>
                <p className="text-[10px] font-mono text-[#91AFC0] mt-1">
                  {backtest ? `${backtest.total_trades} closed trades` : "Loading…"}
                </p>
              </div>

              {/* Metric 2: Annualized Sharpe */}
              <div className="rounded-xl border border-cyan-500/15 bg-[#020B12]/60 p-3">
                <div className="flex items-center gap-1.5 text-[11px] font-mono text-[#91AFC0] mb-1">
                  <Award className="h-3.5 w-3.5 text-cyan-400" />
                  <span>Sharpe Ratio</span>
                </div>
                <p className={`text-xl font-black font-mono ${returnColorClass(sharpeVal)}`}>
                  {isLoading ? "…" : sharpeVal !== undefined ? sharpeVal.toFixed(2) : "—"}
                </p>
                <p className="text-[10px] font-mono text-[#91AFC0] mt-1">Risk-adjusted (6% Rf)</p>
              </div>

              {/* Metric 3: Trading Strategy Win Rate */}
              <div className="rounded-xl border border-cyan-500/15 bg-[#020B12]/60 p-3">
                <div className="flex items-center gap-1.5 text-[11px] font-mono text-[#91AFC0] mb-1">
                  <Percent className="h-3.5 w-3.5 text-cyan-400" />
                  <span>Trade Win Rate</span>
                </div>
                <p className="text-xl font-black font-mono text-[#F3F8FC]">
                  {isLoading ? "…" : winVal !== undefined ? `${winVal.toFixed(1)}%` : "—"}
                </p>
                <p className="text-[10px] font-mono text-[#91AFC0] mt-1">
                  {backtest
                    ? `${backtest.winning_trades}W / ${backtest.losing_trades}L closed trades`
                    : "—"}
                </p>
              </div>

              {/* Metric 4: Max Drawdown */}
              <div className="rounded-xl border border-cyan-500/15 bg-[#020B12]/60 p-3">
                <div className="flex items-center gap-1.5 text-[11px] font-mono text-[#91AFC0] mb-1">
                  <TrendingDown className="h-3.5 w-3.5 text-[#FF4867]" />
                  <span>Max Drawdown</span>
                </div>
                <p className="text-xl font-black font-mono text-[#FF4867]">
                  {isLoading
                    ? "…"
                    : maxDdVal !== undefined
                    ? `-${Math.abs(maxDdVal).toFixed(2)}%`
                    : "—"}
                </p>
                <p className="text-[10px] font-mono mt-1 text-[#91AFC0]">
                  {backtest?.benchmark_max_drawdown_pct !== undefined
                    ? `vs -${Math.abs(backtest.benchmark_max_drawdown_pct).toFixed(2)}% B&H DD`
                    : benchVal !== undefined
                    ? `vs ${formatSignedPct(benchVal)} B&H`
                    : "—"}
                </p>
              </div>
            </div>

            {/* Multi-Strategy Baseline Comparison Table */}
            {backtest?.strategy_comparisons && backtest.strategy_comparisons.length > 0 && (
              <div className="rounded-xl border border-cyan-500/15 bg-[#020B12]/80 p-3 mb-3 overflow-x-auto">
                <div className="text-[10px] font-mono uppercase tracking-wider text-cyan-300 mb-2">
                  Identical Out-of-Sample Baseline Comparison ({symbol} · 95% Alloc · 10 bps RT Friction)
                </div>
                <table className="w-full text-left font-mono text-[11px]">
                  <thead>
                    <tr className="border-b border-cyan-500/15 text-[#91AFC0] text-[10px]">
                      <th className="pb-1.5 pr-2">Strategy</th>
                      <th className="pb-1.5 pr-2 text-right">Return</th>
                      <th className="pb-1.5 pr-2 text-right">Sharpe</th>
                      <th className="pb-1.5 pr-2 text-right">Max DD</th>
                      <th className="pb-1.5 pr-2 text-right">Trade Win %</th>
                      <th className="pb-1.5 text-right">Trades</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-cyan-500/10">
                    {backtest.strategy_comparisons.map((row) => {
                      const isActiveRow = row.strategy === strategy;
                      return (
                        <tr
                          key={row.strategy}
                          className={
                            isActiveRow ? "bg-cyan-950/35 text-[#F3F8FC]" : "text-[#91AFC0]"
                          }
                        >
                          <td className="py-1.5 pr-2 font-medium">{row.label}</td>
                          <td
                            className={`py-1.5 pr-2 text-right font-bold ${returnColorClass(
                              row.cumulative_return_pct
                            )}`}
                          >
                            {formatSignedPct(row.cumulative_return_pct)}
                          </td>
                          <td
                            className={`py-1.5 pr-2 text-right ${returnColorClass(
                              row.sharpe_ratio
                            )}`}
                          >
                            {row.sharpe_ratio.toFixed(2)}
                          </td>
                          <td className="py-1.5 pr-2 text-right text-[#FF4867]">
                            -{Math.abs(row.max_drawdown_pct).toFixed(2)}%
                          </td>
                          <td className="py-1.5 pr-2 text-right">
                            {row.win_rate_pct.toFixed(1)}%
                          </td>
                          <td className="py-1.5 text-right">{row.total_trades}</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}

            {/* Governance, Execution Timing & Zero-Lookahead Model Lineage */}
            <div className="rounded-xl border border-cyan-500/15 bg-[#020B12]/70 p-3 text-[11px] font-mono text-[#91AFC0] space-y-1">
              <div className="flex flex-wrap items-center justify-between gap-1 text-[#F3F8FC]">
                <span>Strategy: {backtest?.strategy_name || strategy}</span>
                <span className={returnColorClass(benchVal)}>
                  Buy &amp; Hold: {formatSignedPct(benchVal)}
                  {backtest?.benchmark_max_drawdown_pct !== undefined
                    ? ` (DD -${Math.abs(backtest.benchmark_max_drawdown_pct).toFixed(2)}%)`
                    : ""}
                </span>
              </div>
              <p className="text-[10px]">
                {backtest?.execution_timing ||
                  "Signal at bar t close -> executed at bar t+1 open (zero lookahead)"}{" "}
                · {backtest?.friction_model || "5 bps slippage + 5 bps brokerage per side"}.
              </p>
              <p className="text-[10px] text-emerald-300/80">
                Backtest Provenance:{" "}
                {backtest?.backtest_model_lineage ||
                  "Chronological walk-forward fit strictly on past bars [t0..t-1] (zero retrospective use of post-evaluation registry models)."}
              </p>
              {modelVersionPairs.length > 0 && (
                <p className="text-[10px] text-cyan-300/70 truncate">
                  Live Inference Registry (not used retrospectively here):{" "}
                  {modelVersionPairs
                    .map(([fam, tag]) => `${fam}:${tag.slice(0, 10)}`)
                    .join(" · ")}
                </p>
              )}
            </div>
          </>
        )}
      </div>

      <div className="mt-3 border-t border-cyan-500/15 pt-2.5 text-[10px] font-mono text-[#91AFC0]">
        <span>
          Chronological Out-of-Sample Validation (Zero Lookahead). Research/Shadow Mode retained
          unless strategy demonstrates verified positive out-of-sample risk-adjusted alpha.
        </span>
      </div>
    </div>
  );
}
