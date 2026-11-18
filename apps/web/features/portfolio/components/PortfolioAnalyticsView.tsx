"use client";

import { usePortfolioAnalytics, usePortfolioRecommendations } from "../hooks/useTransactions";
import { usePortfolioRisk } from "../hooks/usePortfolios";

interface PortfolioAnalyticsViewProps {
  portfolioId: string;
}

function formatMetric(val: number | null | undefined, suffix: string = "", precision = 2): string {
  if (val === null || val === undefined) return "N/A";
  return `${val.toFixed(precision)}${suffix}`;
}

export function PortfolioAnalyticsView({ portfolioId }: PortfolioAnalyticsViewProps) {
  const { data: analytics, isLoading: isAnalyticsLoading } = usePortfolioAnalytics(portfolioId);
  const { data: recommendations, isLoading: isRecsLoading } = usePortfolioRecommendations(portfolioId);
  const { data: riskResult } = usePortfolioRisk(portfolioId);

  const isLoading = isAnalyticsLoading || isRecsLoading;

  if (isLoading) {
    return (
      <div className="h-64 rounded-2xl border border-cyan-500/10 bg-[#061521]/50 p-6 animate-pulse">
        <span className="sr-only">Calculating portfolio intelligence & risk telemetry…</span>
      </div>
    );
  }

  const hasAnalytics = analytics && analytics.status !== "empty";
  const hasRecs = recommendations && recommendations.status !== "empty";

  if (!hasAnalytics && !hasRecs) {
    return (
      <div className="rounded-2xl border border-cyan-500/15 bg-[#061521]/50 p-6 text-center">
        <p className="text-xs font-mono text-text-secondary">
          Portfolio analytics and AI intelligence will activate once transactions and asset positions are recorded.
        </p>
      </div>
    );
  }

  const riskMetrics = analytics?.risk_metrics;
  const isAnalyticsUnavailable = analytics?.status === "unavailable";
  const isRecsUnavailable = recommendations?.status === "unavailable";

  const currencySymbol = riskResult?.base_currency === "USD" ? "$" : riskResult?.base_currency === "EUR" ? "€" : riskResult?.base_currency === "GBP" ? "£" : "₹";

  return (
    <div className="space-y-6">
      {/* Risk Metrics & Quantitative Analytics HUD */}
      <div className="rounded-2xl border border-cyan-500/20 bg-[#061521]/75 backdrop-blur-xl p-5 sm:p-6 shadow-xl">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-cyan-500/15 pb-4">
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-xs font-mono uppercase tracking-widest text-cyan-400">
                Quantitative Risk & Performance Analytics
              </h3>
              <span className="rounded bg-cyan-950/60 border border-cyan-500/30 px-2 py-0.5 text-[10px] font-mono text-cyan-300">
                AI Service · Real Model Output
              </span>
            </div>
            <p className="text-[11px] font-mono text-text-secondary mt-1">
              Historical volatility, risk-adjusted returns, and Value-at-Risk computed across active assets
            </p>
          </div>

          {analytics?.risk_profile && (
            <div className="flex items-center gap-2 text-xs font-mono">
              <span className="text-text-secondary">Risk Profile:</span>
              <span className="rounded-full border border-purple-500/30 bg-purple-950/40 px-2.5 py-0.5 font-bold uppercase text-purple-300">
                {analytics.risk_profile}
              </span>
            </div>
          )}
        </div>

        {isAnalyticsUnavailable ? (
          <div className="mt-4 rounded-xl border border-amber-500/20 bg-amber-950/10 p-4 text-xs font-mono text-amber-300">
            ℹ Risk analytics service currently unavailable or waiting for minimum trade history:{" "}
            {analytics?.message || "Ensure AI service is running and portfolio has historical price feeds."}
          </div>
        ) : (
          <div className="mt-5 grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-3">
            <div className="rounded-xl border border-cyan-500/15 bg-[#030e18]/60 p-3.5">
              <span className="text-[10px] font-mono uppercase tracking-wider text-text-secondary">
                Sharpe Ratio
              </span>
              <p className="mt-1 font-mono text-lg font-bold text-cyan-300">
                {formatMetric(riskMetrics?.sharpe_ratio)}
              </p>
            </div>

            <div className="rounded-xl border border-cyan-500/15 bg-[#030e18]/60 p-3.5">
              <span className="text-[10px] font-mono uppercase tracking-wider text-text-secondary">
                Portfolio Beta
              </span>
              <p className="mt-1 font-mono text-lg font-bold text-white">
                {formatMetric(riskMetrics?.beta)}
              </p>
            </div>

            <div className="rounded-xl border border-cyan-500/15 bg-[#030e18]/60 p-3.5">
              <span className="text-[10px] font-mono uppercase tracking-wider text-text-secondary">
                Alpha (CAPM)
              </span>
              <p className="mt-1 font-mono text-lg font-bold text-emerald-400">
                {formatMetric(riskMetrics?.alpha_pct, "%")}
              </p>
            </div>

            <div className="rounded-xl border border-cyan-500/15 bg-[#030e18]/60 p-3.5">
              <span className="text-[10px] font-mono uppercase tracking-wider text-text-secondary">
                Treynor Ratio
              </span>
              <p className="mt-1 font-mono text-lg font-bold text-indigo-300">
                {formatMetric(riskMetrics?.treynor_ratio)}
              </p>
            </div>

            <div className="rounded-xl border border-cyan-500/15 bg-[#030e18]/60 p-3.5">
              <span className="text-[10px] font-mono uppercase tracking-wider text-text-secondary">
                Volatility (Ann.)
              </span>
              <p className="mt-1 font-mono text-lg font-bold text-amber-400">
                {formatMetric(riskMetrics?.volatility_pct, "%")}
              </p>
            </div>

            <div className="rounded-xl border border-cyan-500/15 bg-[#030e18]/60 p-3.5">
              <span className="text-[10px] font-mono uppercase tracking-wider text-text-secondary">
                Max Drawdown
              </span>
              <p className="mt-1 font-mono text-lg font-bold text-red-400">
                {formatMetric(riskMetrics?.max_drawdown_pct, "%")}
              </p>
            </div>

            <div className="rounded-xl border border-cyan-500/15 bg-[#030e18]/60 p-3.5">
              <span className="text-[10px] font-mono uppercase tracking-wider text-text-secondary">
                Historical VaR (95%)
              </span>
              <p className="mt-1 font-mono text-lg font-bold text-orange-400">
                {formatMetric(riskMetrics?.var_95_pct, "%")}
              </p>
              {riskMetrics?.var_95_monetary !== null && riskMetrics?.var_95_monetary !== undefined && (
                <p className="text-[10px] font-mono text-orange-400/80 mt-0.5">
                  {currencySymbol}{Number(riskMetrics.var_95_monetary).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                </p>
              )}
            </div>

            <div className="rounded-xl border border-cyan-500/15 bg-[#030e18]/60 p-3.5">
              <span className="text-[10px] font-mono uppercase tracking-wider text-text-secondary">
                Parametric VaR (95%)
              </span>
              <p className="mt-1 font-mono text-lg font-bold text-amber-400">
                {formatMetric(riskMetrics?.parametric_var_95_pct, "%")}
              </p>
              {riskMetrics?.parametric_var_95_monetary !== null && riskMetrics?.parametric_var_95_monetary !== undefined && (
                <p className="text-[10px] font-mono text-amber-400/80 mt-0.5">
                  {currencySymbol}{Number(riskMetrics.parametric_var_95_monetary).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                </p>
              )}
            </div>

            <div className="rounded-xl border border-cyan-500/15 bg-[#030e18]/60 p-3.5">
              <span className="text-[10px] font-mono uppercase tracking-wider text-text-secondary">
                Historical CVaR (95%)
              </span>
              <p className="mt-1 font-mono text-lg font-bold text-rose-400">
                {formatMetric(riskMetrics?.cvar_95_pct, "%")}
              </p>
              {riskMetrics?.cvar_95_monetary !== null && riskMetrics?.cvar_95_monetary !== undefined && (
                <p className="text-[10px] font-mono text-rose-400/80 mt-0.5">
                  {currencySymbol}{Number(riskMetrics.cvar_95_monetary).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                </p>
              )}
            </div>

            <div className="rounded-xl border border-cyan-500/15 bg-[#030e18]/60 p-3.5">
              <span className="text-[10px] font-mono uppercase tracking-wider text-text-secondary">
                HHI Concentration
              </span>
              <p className="mt-1 font-mono text-lg font-bold text-teal-400">
                {riskResult?.hhi_index !== null && riskResult?.hhi_index !== undefined
                  ? riskResult.hhi_index.toFixed(0)
                  : "N/A"}
              </p>
              {riskResult?.hhi_status && (
                <p className="text-[10px] font-mono text-teal-400/80 mt-0.5 capitalize">
                  {riskResult.hhi_status.replace("_", " ")}
                </p>
              )}
            </div>
          </div>
        )}
      </div>

      {/* AI Decision Engine Recommendations & Rebalancing Guidance */}
      <div className="rounded-2xl border border-cyan-500/20 bg-[#061521]/75 backdrop-blur-xl p-5 sm:p-6 shadow-xl">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-cyan-500/15 pb-4">
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-xs font-mono uppercase tracking-widest text-[#00FFC2]">
                AI Decision Engine Recommendations & Rebalancing
              </h3>
              <span className="rounded bg-emerald-950/60 border border-emerald-500/30 px-2 py-0.5 text-[10px] font-mono text-emerald-300">
                Hybrid Machine Learning
              </span>
            </div>
            <p className="text-[11px] font-mono text-text-secondary mt-1">
              Position adjustments derived from sentiment, volatility forecasts, and risk tolerances
            </p>
          </div>

          {recommendations?.overall_verdict && (
            <div className="flex items-center gap-2 text-xs font-mono">
              <span className="text-text-secondary">Verdict:</span>
              <span
                className={`rounded-full px-3 py-1 font-black uppercase tracking-wider ${
                  recommendations.overall_verdict === "buy"
                    ? "bg-emerald-500/20 text-emerald-300 border border-emerald-500/40"
                    : recommendations.overall_verdict === "sell"
                    ? "bg-red-500/20 text-red-300 border border-red-500/40"
                    : recommendations.overall_verdict === "rebalance"
                    ? "bg-cyan-500/20 text-cyan-300 border border-cyan-500/40"
                    : "bg-amber-500/20 text-amber-300 border border-amber-500/40"
                }`}
              >
                {recommendations.overall_verdict}
              </span>
            </div>
          )}
        </div>

        {isRecsUnavailable ? (
          <div className="mt-4 rounded-xl border border-amber-500/20 bg-amber-950/10 p-4 text-xs font-mono text-amber-300">
            ℹ AI recommendation engine status: {recommendations?.message || "Awaiting real model predictions."}
          </div>
        ) : (
          <div className="mt-5 grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Suggested Rebalancing Targets */}
            <div>
              <h4 className="text-xs font-mono font-semibold uppercase text-text-secondary mb-3">
                Suggested Rebalancing Targets
              </h4>
              {recommendations?.suggested_rebalancing && recommendations.suggested_rebalancing.length > 0 ? (
                <div className="space-y-2.5">
                  {recommendations.suggested_rebalancing.map((reb) => (
                    <div
                      key={reb.symbol}
                      className="rounded-lg border border-cyan-500/10 bg-[#030e18]/60 p-3 text-xs font-mono"
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-cyan-300">{reb.symbol}</span>
                        <span
                          className={`font-bold ${
                            reb.weight_delta_pct > 0
                              ? "text-emerald-400"
                              : reb.weight_delta_pct < 0
                              ? "text-rose-400"
                              : "text-text-secondary"
                          }`}
                        >
                          {reb.weight_delta_pct > 0 ? "+" : ""}
                          {reb.weight_delta_pct.toFixed(1)}% delta
                        </span>
                      </div>
                      <div className="mt-2 flex items-center justify-between text-[11px] text-text-secondary">
                        <span>Current: {reb.current_weight_pct.toFixed(1)}%</span>
                        <span>Target: {reb.suggested_weight_pct.toFixed(1)}%</span>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs font-mono text-text-secondary">
                  Current holdings align with recommended risk allocation boundaries.
                </p>
              )}
            </div>

            {/* Strategic Insights */}
            <div>
              <h4 className="text-xs font-mono font-semibold uppercase text-text-secondary mb-3">
                Model Insights & Rationale
              </h4>
              {recommendations?.recommendations && recommendations.recommendations.length > 0 ? (
                <div className="space-y-3">
                  {recommendations.recommendations.map((rec, idx) => (
                    <div
                      key={idx}
                      className="rounded-lg border border-cyan-500/10 bg-[#030e18]/60 p-3.5 text-xs font-mono"
                    >
                      <div className="flex items-center justify-between mb-1.5">
                        <span className="font-bold uppercase text-white tracking-wider">
                          {rec.type}
                        </span>
                        <span className="text-[10px] text-cyan-400 bg-cyan-950/40 px-2 py-0.5 rounded border border-cyan-500/20">
                          Confidence: {(rec.confidence * 100).toFixed(0)}%
                        </span>
                      </div>
                      <p className="text-text-secondary text-[11px] leading-relaxed">
                        {rec.reason}
                      </p>
                      {rec.expected_improvement && (
                        <div className="mt-2 text-[10px] text-emerald-400">
                          ✦ Expected Impact: {rec.expected_improvement}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs font-mono text-text-secondary">
                  No active tactical adjustments required for current market conditions.
                </p>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
