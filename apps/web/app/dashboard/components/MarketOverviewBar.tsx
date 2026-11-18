"use client";

import React from "react";
import { TrendingDown, TrendingUp } from "lucide-react";
import { type MarketIndex, VERIFIED_INDICES } from "./types";
import { useCurrentPrice } from "../../../features/market-data/hooks/useMarketData";

export interface MarketOverviewBarProps {
  indices?: MarketIndex[];
  onSelectIndex?: (symbol: string) => void;
}

export function MarketOverviewBar({
  indices = VERIFIED_INDICES,
  onSelectIndex,
}: MarketOverviewBarProps) {
  const { data: niftyQuote } = useCurrentPrice("^NSEI");
  const { data: sensexQuote } = useCurrentPrice("^BSESN");
  const { data: bankNiftyQuote } = useCurrentPrice("^NSEBANK");

  const liveBySymbol: Record<string, typeof niftyQuote> = {
    "NIFTY 50": niftyQuote,
    SENSEX: sensexQuote,
    "BANK NIFTY": bankNiftyQuote,
  };

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {indices.map((rawIdx) => {
        const live = liveBySymbol[rawIdx.symbol];
        const livePrice = live?.price ? parseFloat(live.price) : NaN;
        const liveChange = live?.daily_change ? parseFloat(live.daily_change) : NaN;
        const liveChangePct = live?.daily_change_pct ? parseFloat(live.daily_change_pct) : NaN;
        const hasLive = !rawIdx.isResearchIndex && Number.isFinite(livePrice) && livePrice > 0;

        const idx: MarketIndex = hasLive
          ? {
              ...rawIdx,
              price: livePrice,
              change: Number.isFinite(liveChange) ? liveChange : rawIdx.change,
              changePct: Number.isFinite(liveChangePct) ? liveChangePct : rawIdx.changePct,
              dayHigh: live?.high ? parseFloat(live.high) || rawIdx.dayHigh : rawIdx.dayHigh,
              dayLow: live?.low ? parseFloat(live.low) || rawIdx.dayLow : rawIdx.dayLow,
            }
          : rawIdx;

        const isPositive = idx.change >= 0;
        const currencySymbol = idx.isResearchIndex ? "" : idx.currency === "INR" ? "₹" : "$";

        // Sparkline coordinates
        const minVal = Math.min(...idx.sparkline);
        const maxVal = Math.max(...idx.sparkline);
        const range = maxVal - minVal || 1;
        const width = 120;
        const height = 38;
        const points = idx.sparkline
          .map((val, i) => {
            const x = (i / (idx.sparkline.length - 1)) * width;
            const y = height - ((val - minVal) / range) * (height - 8) - 4;
            return `${x},${y}`;
          })
          .join(" ");

        const strokeColor = isPositive ? "#10B981" : "#EF4444";
        const gradientId = `sparkline-grad-${idx.symbol.replace(/\s+/g, "-")}`;

        return (
          <button
            key={idx.symbol}
            type="button"
            onClick={() => onSelectIndex?.(idx.symbol)}
            className="group relative overflow-hidden rounded-2xl border border-slate-200 dark:border-cyan-500/20 bg-white dark:bg-gradient-to-br dark:from-[#03111e]/90 dark:via-[#041624]/85 dark:to-[#020b14]/90 p-5 backdrop-blur-2xl shadow-[0_4px_20px_-2px_rgba(15,23,42,0.06),0_1px_3px_rgba(15,23,42,0.04)] dark:shadow-[0_8px_32px_rgba(0,0,0,0.6),0_0_20px_rgba(0,240,255,0.04)] transition-all duration-300 hover:border-cyan-500/40 hover:shadow-lg dark:hover:shadow-[0_12px_40px_rgba(0,0,0,0.7),0_0_28px_rgba(0,240,255,0.12)] cursor-pointer text-left w-full"
          >
            {/* Top ambient highlight */}
            <div className="pointer-events-none absolute -top-12 -right-12 h-28 w-28 rounded-full bg-cyan-500/05 dark:bg-cyan-500/10 blur-2xl group-hover:bg-cyan-500/15 dark:group-hover:bg-cyan-500/20 transition-all" />

            {/* Header: Index Name, Exchange Badge & Research Tag */}
            <div className="flex items-start justify-between gap-2">
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-mono text-xs font-black tracking-wider text-slate-900 dark:text-text-primary">
                    {idx.symbol}
                  </span>
                  <span
                    className={`rounded px-1.5 py-0.5 text-[10px] font-mono font-semibold uppercase ${
                      idx.isResearchIndex
                        ? "bg-purple-50 dark:bg-purple-950/80 text-purple-700 dark:text-purple-300 border border-purple-200 dark:border-purple-500/30"
                        : "bg-cyan-50 dark:bg-cyan-950/80 text-cyan-800 dark:text-cyan-300 border border-cyan-200 dark:border-cyan-500/30"
                    }`}
                  >
                    {idx.exchange}
                  </span>
                </div>
                <p className="text-[11px] text-slate-500 dark:text-text-secondary mt-0.5 truncate max-w-[150px]">
                  {idx.name}
                </p>
              </div>

              {/* Direction Indicator Icon */}
              <div
                className={`flex h-7 w-7 items-center justify-center rounded-lg border ${
                  isPositive
                    ? "border-emerald-200 dark:border-emerald-500/30 bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-400"
                    : "border-rose-200 dark:border-rose-500/30 bg-rose-50 dark:bg-rose-950/40 text-rose-700 dark:text-rose-400"
                }`}
              >
                {isPositive ? (
                  <TrendingUp className="h-4 w-4" />
                ) : (
                  <TrendingDown className="h-4 w-4" />
                )}
              </div>
            </div>

            {/* Price & Direction Movement */}
            <div className="mt-3.5 flex items-baseline justify-between">
              <div>
                <div className="font-mono text-xl font-black tracking-tight text-slate-900 dark:text-white sm:text-2xl">
                  {currencySymbol}
                  {idx.price.toLocaleString(idx.currency === "INR" ? "en-IN" : "en-US", {
                    minimumFractionDigits: 2,
                    maximumFractionDigits: 2,
                  })}
                  {idx.isResearchIndex ? <span className="ml-1 text-xs font-normal text-purple-300">pts</span> : null}
                </div>

                <div className="mt-1 flex items-center gap-1.5 font-mono text-xs font-semibold">
                  <span className={isPositive ? "text-emerald-600 dark:text-emerald-400" : "text-rose-600 dark:text-rose-400"}>
                    {isPositive ? "▲ +" : "▼ "}
                    {idx.change.toFixed(2)} ({isPositive ? "+" : ""}
                    {idx.changePct.toFixed(2)}%)
                  </span>
                </div>
              </div>

              {/* Sparkline Canvas */}
              <div className="shrink-0">
                <svg width={width} height={height} className="overflow-visible">
                  <defs>
                    <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor={isPositive ? "#10B981" : "#EF4444"} stopOpacity="0.3" />
                      <stop offset="100%" stopColor={isPositive ? "#10B981" : "#EF4444"} stopOpacity="0.0" />
                    </linearGradient>
                  </defs>
                  {/* Area fill */}
                  <polygon
                    points={`0,${height} ${points} ${width},${height}`}
                    fill={`url(#${gradientId})`}
                  />
                  {/* Stroke curve */}
                  <polyline
                    fill="none"
                    stroke={strokeColor}
                    strokeWidth="2"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    points={points}
                  />
                </svg>
              </div>
            </div>

            {/* Footer: Day Range Progress Bar & Source Label */}
            <div className="mt-4 border-t border-slate-100 dark:border-cyan-500/10 pt-3">
              <div className="flex items-center justify-between text-[10px] font-mono text-slate-500 dark:text-text-secondary">
                <span>L: {idx.dayLow.toLocaleString()}</span>
                <span className="text-[9px] uppercase tracking-wider text-cyan-600 dark:text-cyan-400/80">
                  {idx.isResearchIndex ? "Illustrative Composite" : hasLive ? "Quoted Feed" : "Reference Snapshot"}
                </span>
                <span>H: {idx.dayHigh.toLocaleString()}</span>
              </div>
              <div className="mt-1 h-1 w-full overflow-hidden rounded-full bg-slate-100 dark:bg-cyan-950/40">
                <div
                  className={`h-full rounded-full ${
                    isPositive ? "bg-emerald-500" : "bg-rose-500"
                  }`}
                  style={{
                    width: `${Math.min(
                      100,
                      Math.max(10, ((idx.price - idx.dayLow) / (idx.dayHigh - idx.dayLow || 1)) * 100)
                    )}%`,
                  }}
                />
              </div>
            </div>
          </button>
        );
      })}
    </div>
  );
}
