"use client";

import React from "react";
import Link from "next/link";
import {
  Bookmark,
  ExternalLink,
  Crosshair,
  Plus,
} from "lucide-react";
import type { StockData } from "./types";
import { VERIFIED_STOCKS } from "./types";
import { CompanyLogo } from "./CompanyLogo";
import { useWatchlists, useWatchlist } from "../../../features/watchlist/hooks/useWatchlists";

interface WatchlistPreviewSectionProps {
  activeSymbol: string;
  stocks?: StockData[];
  onSelectStock: (stock: StockData) => void;
}

interface WatchlistItemDisplay {
  symbol: string;
  canonicalSymbol: string;
  name: string;
  price: number;
  change: number;
  changePct: number;
  sparkline: number[];
  sector: string;
  branding?: StockData["branding"];
  logoUrl?: string | null;
  logoBg?: string | null;
  logoPadding?: string | null;
}

export const WatchlistPreviewSection: React.FC<WatchlistPreviewSectionProps> = ({
  activeSymbol,
  stocks,
  onSelectStock,
}) => {
  const catalogStocks = stocks && stocks.length > 0 ? stocks : VERIFIED_STOCKS;
  const { data: watchlistsData } = useWatchlists();
  const firstWatchlist = watchlistsData?.items?.[0];
  const { data: watchlistDetail } = useWatchlist(firstWatchlist?.id);

  // If live watchlist items exist with enriched quotes, map them, else fallback to dynamic catalog list
  const items = React.useMemo(() => {
    if (watchlistDetail?.items && watchlistDetail.items.length > 0) {
      return watchlistDetail.items.map((item) => {
        const price = item.quote?.price ? parseFloat(item.quote.price) : 0;
        const change = item.quote?.daily_change ? parseFloat(item.quote.daily_change) : 0;
        const changePct = item.quote?.daily_change_pct ? parseFloat(item.quote.daily_change_pct) : 0;
        const sym = item.symbol || "EQUITY";
        const matched = catalogStocks.find(
          (s) =>
            s.symbol.toUpperCase() === sym.replace(/\.(NS|BO)$/i, "").toUpperCase() ||
            s.canonicalSymbol.toUpperCase() === sym.toUpperCase()
        );
        return {
          symbol: sym.replace(/\.(NS|BO)$/i, ""),
          canonicalSymbol: sym.includes(".") ? sym : `${sym}.NS`,
          name: matched?.name || sym,
          price,
          change,
          changePct,
          sparkline: price > 0 ? [price - change, price - change * 0.5, price] : [],
          sector: matched?.sector || "Equities",
          branding: matched?.branding,
          logoUrl: matched?.logoUrl ?? null,
          logoBg: matched?.logoBg ?? null,
          logoPadding: matched?.logoPadding ?? null,
        };
      });
    }
    return catalogStocks.map((s) => ({
      symbol: s.symbol,
      canonicalSymbol: s.canonicalSymbol,
      name: s.name,
      price: s.price,
      change: s.change,
      changePct: s.changePct,
      sparkline: s.candles.slice(-7).map((c) => c.c),
      sector: s.sector,
      branding: s.branding,
      logoUrl: s.logoUrl ?? null,
      logoBg: s.logoBg ?? null,
      logoPadding: s.logoPadding ?? null,
    }));
  }, [watchlistDetail, catalogStocks]);

  const handleInspect = (symbol: string) => {
    const cleanSym = symbol.replace(/\.(NS|BO)$/i, "").toUpperCase();
    const matched = catalogStocks.find((s) => s.symbol.toUpperCase() === cleanSym);
    if (matched) {
      onSelectStock(matched);
    }
  };

  return (
    <div
      className="relative rounded-2xl border border-slate-200 dark:border-cyan-500/20 bg-white dark:bg-gradient-to-b dark:from-[#03111e]/90 dark:via-[#020b14]/95 dark:to-[#01080e]/95 p-6 backdrop-blur-2xl shadow-[0_4px_20px_-2px_rgba(15,23,42,0.06),0_1px_3px_rgba(15,23,42,0.04)] dark:shadow-[0_8px_32px_rgba(0,0,0,0.6),0_0_24px_rgba(0,240,255,0.06)] flex flex-col justify-between transition-all"
      data-testid="watchlist-preview-section"
    >
      <div>
        {/* Header */}
        <div className="flex items-center justify-between pb-4 border-b border-slate-100 dark:border-cyan-500/15">
          <div className="flex items-center gap-3">
            <div className="h-10 w-10 rounded-xl bg-amber-50 dark:bg-amber-500/10 border border-amber-200 dark:border-amber-500/30 flex items-center justify-center text-amber-600 dark:text-amber-400 shadow-sm dark:shadow-[0_0_15px_rgba(245,158,11,0.2)]">
              <Bookmark className="h-5 w-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-base font-semibold tracking-tight text-slate-900 dark:text-white">
                  Institutional Watchlist
                </h3>
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-mono font-medium bg-amber-50 dark:bg-amber-950/60 text-amber-700 dark:text-amber-300 border border-amber-200 dark:border-amber-500/30">
                  {firstWatchlist?.name || "NSE Blue Chips"}
                </span>
              </div>
              <p className="text-xs text-slate-500 dark:text-text-secondary mt-0.5">
                Real-time tracking with one-click terminal crosshair
              </p>
            </div>
          </div>

          <Link
            href="/dashboard/watchlists"
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium text-cyan-800 dark:text-cyan-300 bg-cyan-50 dark:bg-cyan-950/30 hover:bg-cyan-100 dark:hover:bg-cyan-900/40 border border-cyan-200 dark:border-cyan-500/30 transition-all group"
          >
            <span>All Watchlists</span>
            <ExternalLink className="h-3 w-3 text-cyan-600 dark:text-cyan-400 group-hover:translate-x-0.5 transition-transform" />
          </Link>
        </div>

        {/* Watchlist Items List */}
        <div className="mt-4 space-y-2">
          {items.map((item) => {
            const isSelected = activeSymbol.toUpperCase() === item.symbol.toUpperCase();
            const isPositive = item.change >= 0;

            // Sparkline points (require at least 2 observations to avoid NaN)
            const hasSparkline = item.sparkline.length >= 2;
            const min = hasSparkline ? Math.min(...item.sparkline) : 0;
            const max = hasSparkline ? Math.max(...item.sparkline) : 1;
            const range = max - min || 1;
            const points = hasSparkline
              ? item.sparkline
                  .map((val, idx) => {
                    const x = (idx / (item.sparkline.length - 1)) * 65;
                    const y = 20 - ((val - min) / range) * 16;
                    return `${x},${y}`;
                  })
                  .join(" ")
              : "";

            return (
              <div
                key={item.symbol}
                className={`flex items-center justify-between p-3 rounded-xl border transition-all group ${
                  isSelected
                    ? "bg-cyan-50 dark:bg-cyan-500/15 border-cyan-500 dark:border-cyan-400/50 shadow-sm dark:shadow-[0_0_20px_rgba(0,240,255,0.18)] ring-1 ring-cyan-500/30 dark:ring-cyan-400/30"
                    : "bg-slate-50 dark:bg-[#041422]/50 border-slate-200 dark:border-cyan-500/10 hover:bg-slate-100 dark:hover:bg-[#051c30]/70 hover:border-slate-300 dark:hover:border-cyan-500/30"
                }`}
              >
                {/* Stock Monogram & Name */}
                <button
                  type="button"
                  onClick={() => handleInspect(item.symbol)}
                  className="flex items-center gap-3 text-left focus:outline-none flex-1"
                >
                  <CompanyLogo
                    symbol={item.symbol}
                    name={item.name}
                    branding={item.branding}
                    logoUrl={item.logoUrl}
                    logoBg={item.logoBg}
                    logoPadding={item.logoPadding}
                    size="sm"
                  />
                  <div>
                    <div className="flex items-center gap-1.5">
                      <span className="font-bold text-xs text-slate-900 dark:text-white group-hover:text-cyan-700 dark:group-hover:text-cyan-300 transition-colors">
                        {item.symbol}
                      </span>
                      {isSelected && (
                        <span className="h-1.5 w-1.5 rounded-full bg-cyan-500 dark:bg-cyan-400 animate-pulse" />
                      )}
                    </div>
                    <div className="text-[11px] text-slate-500 dark:text-text-secondary truncate max-w-[130px] sm:max-w-[170px]">
                      {item.name}
                    </div>
                  </div>
                </button>

                {/* Sparkline Curve */}
                <div className="hidden sm:block">
                  <svg width="65" height="22" className="overflow-visible">
                    <polyline
                      fill="none"
                      stroke={isPositive ? "#10B981" : "#EF4444"}
                      strokeWidth="1.75"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      points={points}
                    />
                  </svg>
                </div>

                {/* Price & Terminal Inspection Action */}
                <div className="flex items-center gap-3">
                  <div className="text-right font-mono">
                    <div className="font-bold text-xs text-slate-900 dark:text-white">
                      {item.price > 0
                        ? `₹${item.price.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
                        : "—"}
                    </div>
                    <div
                      className={`text-[11px] font-semibold flex items-center justify-end gap-0.5 ${
                        isPositive ? "text-emerald-600 dark:text-emerald-400" : "text-rose-600 dark:text-rose-400"
                      }`}
                    >
                      {isPositive ? "▲ +" : "▼ "}
                      {item.changePct.toFixed(2)}%
                    </div>
                  </div>

                  {/* Terminal crosshair button */}
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      handleInspect(item.symbol);
                    }}
                    title="Inspect on Interactive Terminal"
                    className={`h-8 w-8 rounded-lg flex items-center justify-center transition-all ${
                      isSelected
                        ? "bg-cyan-600 dark:bg-cyan-500 text-white dark:text-black shadow-md shadow-cyan-500/30"
                        : "bg-slate-100 dark:bg-cyan-950/40 text-cyan-700 dark:text-cyan-400 hover:bg-cyan-50 dark:hover:bg-cyan-500/20 hover:text-cyan-800 dark:hover:text-cyan-300 border border-slate-200 dark:border-cyan-500/20"
                    }`}
                  >
                    <Crosshair className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Footer helper */}
      <div className="mt-4 pt-3.5 border-t border-slate-100 dark:border-cyan-500/15 flex items-center justify-between text-xs text-slate-500 dark:text-text-secondary">
        <span>Click any stock to inspect on Terminal Chart &amp; AI Engine</span>
        <Link
          href="/dashboard/watchlists"
          className="inline-flex items-center gap-1 font-medium text-cyan-700 dark:text-cyan-400 hover:underline text-xs"
        >
          Add Symbol <Plus className="h-3.5 w-3.5" />
        </Link>
      </div>
    </div>
  );
};
