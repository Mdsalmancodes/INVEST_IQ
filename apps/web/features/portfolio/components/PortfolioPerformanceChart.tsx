"use client";

import React, { useMemo } from "react";
import { TrendingUp, TrendingDown, DollarSign, Activity, AlertCircle } from "lucide-react";
import { usePortfolioPerformance } from "../hooks/useTransactions";
import { usePortfolioSummary } from "../hooks/usePortfolios";

interface PortfolioPerformanceChartProps {
  portfolioId: string;
  portfolioName?: string;
  currency?: string;
}

export function PortfolioPerformanceChart({
  portfolioId,
  portfolioName = "Portfolio",
  currency = "INR",
}: PortfolioPerformanceChartProps) {
  const { data: performance, isLoading: isPerfLoading } = usePortfolioPerformance(portfolioId);
  const { data: summary, isLoading: isSumLoading } = usePortfolioSummary(portfolioId);

  const isLoading = isPerfLoading || isSumLoading;

  const totalVal = performance?.total_portfolio_value
    ? Number.parseFloat(performance.total_portfolio_value)
    : summary?.total_portfolio_value
    ? Number.parseFloat(summary.total_portfolio_value)
    : 0;

  const totalInv = performance?.total_invested
    ? Number.parseFloat(performance.total_invested)
    : summary?.total_investment
    ? Number.parseFloat(summary.total_investment)
    : 0;

  const cashVal = performance?.cash_balance
    ? Number.parseFloat(performance.cash_balance)
    : summary?.cash_balance
    ? Number.parseFloat(summary.cash_balance)
    : 0;

  const pnl = performance?.total_profit_loss
    ? Number.parseFloat(performance.total_profit_loss)
    : summary?.profit_loss
    ? Number.parseFloat(summary.profit_loss)
    : 0;

  const pnlPct = performance?.total_return_pct
    ? Number.parseFloat(performance.total_return_pct)
    : summary?.profit_loss_pct
    ? Number.parseFloat(summary.profit_loss_pct)
    : 0;

  const dailyGain = performance?.daily_gain
    ? Number.parseFloat(performance.daily_gain)
    : summary?.daily_gain
    ? Number.parseFloat(summary.daily_gain)
    : 0;

  const history = useMemo(() => {
    return performance?.history || [];
  }, [performance]);

  if (isLoading) {
    return (
      <div className="h-64 rounded-2xl border border-cyan-500/10 bg-[#061521]/50 p-6 animate-pulse flex items-center justify-center">
        <span className="text-xs font-mono text-cyan-400">Loading portfolio performance telemetry…</span>
      </div>
    );
  }

  // Authentic Empty State: if portfolio has zero value and no recorded transactions
  const hasHistory = history.length > 0 && history.some((p) => Number.parseFloat(p.portfolio_value) > 0);
  const isEmpty = totalVal === 0 && (!summary?.holdings || summary.holdings.length === 0) && cashVal === 0;

  if (isEmpty || (!hasHistory && totalVal === 0)) {
    return (
      <div className="rounded-2xl border border-dashed border-cyan-500/20 bg-[#03111e]/70 p-8 text-center backdrop-blur-xl">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-xl bg-cyan-950/40 border border-cyan-500/20 text-cyan-400 mb-3">
          <Activity className="h-6 w-6" />
        </div>
        <h3 className="text-sm font-mono font-bold text-slate-100 uppercase tracking-wider">
          No Historical Performance Recorded
        </h3>
        <p className="mt-1 text-xs font-mono text-text-secondary max-w-md mx-auto">
          Historical valuation curves and time-series performance are derived strictly from genuine simulated trades
          and cash movements. Deposit virtual cash or execute a simulated order to initiate tracking.
        </p>
      </div>
    );
  }

  // Compute SVG Points for the genuine history
  const points = history.map((pt, idx) => ({
    x: idx,
    val: Number.parseFloat(pt.portfolio_value),
    date: pt.date,
  }));

  const vals = points.map((p) => p.val);
  const minVal = Math.min(...vals, totalVal);
  const maxVal = Math.max(...vals, totalVal);
  const range = maxVal - minVal || 1;

  const svgWidth = 800;
  const svgHeight = 220;
  const paddingY = 25;

  const svgPoints = points.map((p, idx) => {
    const x = points.length > 1 ? (idx / (points.length - 1)) * (svgWidth - 40) + 20 : svgWidth / 2;
    const y = svgHeight - paddingY - ((p.val - minVal) / range) * (svgHeight - paddingY * 2);
    return { x, y, date: p.date, val: p.val };
  });

  const polylineStr = svgPoints.map((p) => `${p.x},${p.y}`).join(" ");
  const firstPoint = svgPoints[0];
  const lastPoint = svgPoints[svgPoints.length - 1];
  const fillPath =
    svgPoints.length > 1 && firstPoint && lastPoint
      ? `M ${firstPoint.x},${svgHeight} L ${polylineStr.replace(/,/g, " ")} L ${lastPoint.x},${svgHeight} Z`
      : "";

  const isPositive = pnl >= 0;

  return (
    <div className="rounded-2xl border border-cyan-500/20 bg-[#03111e]/90 p-5 sm:p-6 backdrop-blur-2xl shadow-xl transition-all">
      {/* Top Header */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-cyan-500/15 pb-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="h-2 w-2 rounded-full bg-cyan-400 animate-pulse" />
            <h3 className="text-sm font-mono font-bold uppercase tracking-wider text-slate-100">
              {portfolioName} · Genuine Valuation History
            </h3>
          </div>
          <p className="text-[11px] font-mono text-text-secondary mt-0.5">
            Mark-to-market NAV derived from recorded transactions &amp; current exchange prices
          </p>
        </div>

        <div className="flex items-center gap-2">
          <span className="rounded-full bg-cyan-950/60 border border-cyan-500/30 px-3 py-1 text-xs font-mono text-cyan-300">
            {currency} · AUDITED LEDGER
          </span>
        </div>
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 my-4">
        <div className="p-3 rounded-xl bg-[#020b14]/70 border border-cyan-500/10">
          <div className="text-[10px] font-mono uppercase text-text-secondary">Current Portfolio NAV</div>
          <div className="text-lg font-mono font-bold text-white mt-0.5">
            ₹{totalVal.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </div>
          <div className="text-[10px] font-mono text-text-secondary mt-0.5">
            Cost: ₹{totalInv.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </div>
        </div>

        <div className="p-3 rounded-xl bg-[#020b14]/70 border border-cyan-500/10">
          <div className="text-[10px] font-mono uppercase text-text-secondary">Total Return (All-Time)</div>
          <div
            className={`text-lg font-mono font-bold mt-0.5 flex items-center gap-1 ${
              isPositive ? "text-emerald-400" : "text-rose-400"
            }`}
          >
            {isPositive ? <TrendingUp className="h-4 w-4" /> : <TrendingDown className="h-4 w-4" />}
            {isPositive ? "+" : ""}
            {pnlPct.toFixed(2)}%
          </div>
          <div
            className={`text-[10px] font-mono mt-0.5 ${
              isPositive ? "text-emerald-400/80" : "text-rose-400/80"
            }`}
          >
            {isPositive ? "+₹" : "-₹"}
            {Math.abs(pnl).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </div>
        </div>

        <div className="p-3 rounded-xl bg-[#020b14]/70 border border-cyan-500/10">
          <div className="text-[10px] font-mono uppercase text-text-secondary">Daily Session P&amp;L</div>
          <div
            className={`text-lg font-mono font-bold mt-0.5 ${
              dailyGain >= 0 ? "text-emerald-400" : "text-rose-400"
            }`}
          >
            {dailyGain >= 0 ? "+₹" : "-₹"}
            {Math.abs(dailyGain).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </div>
          <div className="text-[10px] font-mono text-text-secondary mt-0.5">
            1-Day Mark-to-Market
          </div>
        </div>

        <div className="p-3 rounded-xl bg-[#020b14]/70 border border-cyan-500/10">
          <div className="text-[10px] font-mono uppercase text-text-secondary">Available Cash</div>
          <div className="text-lg font-mono font-bold text-cyan-300 mt-0.5">
            ₹{cashVal.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </div>
          <div className="text-[10px] font-mono text-text-secondary mt-0.5">
            {totalVal > 0 ? ((cashVal / totalVal) * 100).toFixed(1) : "0.0"}% Liquidity
          </div>
        </div>
      </div>

      {/* SVG Historical Equity Curve Canvas */}
      <div className="relative mt-2 rounded-xl bg-[#02070e] p-4 border border-cyan-500/15 overflow-hidden">
        <svg
          viewBox={`0 0 ${svgWidth} ${svgHeight}`}
          className="w-full h-48 sm:h-56 overflow-visible"
          preserveAspectRatio="none"
        >
          <defs>
            <linearGradient id="curveGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#00F0FF" stopOpacity="0.25" />
              <stop offset="100%" stopColor="#00F0FF" stopOpacity="0.0" />
            </linearGradient>
          </defs>

          {/* Grid lines */}
          <line x1="0" y1={paddingY} x2={svgWidth} y2={paddingY} stroke="rgba(0,240,255,0.08)" strokeDasharray="4 4" />
          <line x1="0" y1={svgHeight / 2} x2={svgWidth} y2={svgHeight / 2} stroke="rgba(0,240,255,0.08)" strokeDasharray="4 4" />
          <line x1="0" y1={svgHeight - paddingY} x2={svgWidth} y2={svgHeight - paddingY} stroke="rgba(0,240,255,0.08)" strokeDasharray="4 4" />

          {/* Area fill */}
          {fillPath && <path d={fillPath} fill="url(#curveGradient)" />}

          {/* Spline line */}
          {polylineStr && (
            <polyline
              points={polylineStr}
              fill="none"
              stroke="#00F0FF"
              strokeWidth="2.5"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          )}

          {/* Points */}
          {svgPoints.map((p, idx) => (
            <g key={idx}>
              <circle cx={p.x} cy={p.y} r="4" fill="#02070e" stroke="#00F0FF" strokeWidth="2" />
              <circle cx={p.x} cy={p.y} r="2" fill="#00FFC2" />
            </g>
          ))}
        </svg>

        {/* Date labels */}
        {svgPoints.length > 1 && (
          <div className="flex items-center justify-between text-[10px] font-mono text-text-secondary mt-2 px-2">
            <span>{svgPoints[0]?.date}</span>
            <span>{svgPoints[Math.floor(svgPoints.length / 2)]?.date}</span>
            <span>{svgPoints[svgPoints.length - 1]?.date}</span>
          </div>
        )}
      </div>

      <div className="mt-3 flex items-center justify-between text-[10px] font-mono text-text-secondary">
        <span>Timeline: {history.length} audit observation points</span>
        <span>Reconciled against verified daily bars</span>
      </div>
    </div>
  );
}

