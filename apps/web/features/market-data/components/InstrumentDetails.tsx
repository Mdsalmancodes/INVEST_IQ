"use client";

import { Card } from "@investiq/ui";
import { motion } from "motion/react";
import { useState } from "react";
import { BarChart3, Newspaper, Sparkles, TrendingUp } from "lucide-react";

import { useCorporateActions, useHistoricalPrices, useOhlcvBars } from "../hooks/useMarketData";
import { LiveQuote } from "./LiveQuote";
import { NewsSentimentCard } from "./NewsSentimentCard";
import { OhlcvChart } from "./OhlcvChart";
import { PriceChart } from "./PriceChart";
import { StockNews } from "./StockNews";
import { TradingViewWidget } from "./TradingViewWidget";

export interface InstrumentDetailsProps {
  symbol: string;
}

const TYPE_LABELS: Record<string, string> = {
  split: "Split",
  dividend: "Dividend",
  spinoff: "Spinoff",
};

const INTERVAL_OPTIONS = [
  { label: "1D", interval: "5min", days: 1 },
  { label: "1W", interval: "15min", days: 7 },
  { label: "1M", interval: "1h", days: 30 },
  { label: "3M", interval: "1d", days: 90 },
  { label: "6M", interval: "1d", days: 180 },
  { label: "1Y", interval: "1d", days: 365 },
] as const;

/**
 * InstrumentDetails — comprehensive instrument view with:
 * - Live real-time quote & day metrics
 * - Multi-mode charts (Native Candlestick, Native Line, and TradingView Advanced Widget)
 * - Supported interval / timeframe selection
 * - Real financial company news
 * - FinBERT news sentiment intelligence
 * - Corporate actions ledger
 */
export function InstrumentDetails({ symbol }: InstrumentDetailsProps) {
  const [chartMode, setChartMode] = useState<"candlestick" | "line" | "tradingview">("candlestick");
  const [activeTab, setActiveTab] = useState<"charts" | "news" | "sentiment">("charts");
  const [selectedLabel, setSelectedLabel] = useState<string>("3M");

  const activeOption = INTERVAL_OPTIONS.find((opt) => opt.label === selectedLabel) ?? INTERVAL_OPTIONS[3];

  // Calculate start date based on selected timeframe option
  const now = new Date();
  const startDate = new Date();
  startDate.setDate(now.getDate() - activeOption.days);
  const startStr = startDate.toISOString().split("T")[0];
  const endStr = now.toISOString().split("T")[0];

  const { data: pricesData, isLoading: pricesLoading, isError: pricesError } = useHistoricalPrices(
    symbol,
    { interval: activeOption.interval, start: startStr, end: endStr }
  );

  const { data: barsData, isLoading: barsLoading, isError: barsError } = useOhlcvBars(symbol, {
    interval: activeOption.interval,
    start: startStr,
    end: endStr,
  });

  const {
    data: actionsData,
    isLoading: actionsLoading,
    isError: actionsError,
  } = useCorporateActions(symbol);

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      className="flex flex-col gap-5"
    >
      {/* Live Quote Banner */}
      <LiveQuote symbol={symbol} />

      {/* Primary Section Switcher Tabs */}
      <div className="flex items-center justify-between border-b border-cyan-500/20 pb-2">
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => setActiveTab("charts")}
            className={`flex items-center gap-1.5 rounded-lg px-3.5 py-1.5 text-xs font-medium transition-all ${
              activeTab === "charts"
                ? "border border-cyan-500/40 bg-cyan-950/50 text-cyan-300 shadow-[0_0_12px_rgba(0,240,255,0.18)]"
                : "text-text-secondary hover:text-text-primary hover:bg-cyan-950/20"
            }`}
          >
            <BarChart3 className="h-3.5 w-3.5" />
            <span>Market Charts</span>
          </button>
          <button
            type="button"
            onClick={() => setActiveTab("news")}
            className={`flex items-center gap-1.5 rounded-lg px-3.5 py-1.5 text-xs font-medium transition-all ${
              activeTab === "news"
                ? "border border-cyan-500/40 bg-cyan-950/50 text-cyan-300 shadow-[0_0_12px_rgba(0,240,255,0.18)]"
                : "text-text-secondary hover:text-text-primary hover:bg-cyan-950/20"
            }`}
          >
            <Newspaper className="h-3.5 w-3.5" />
            <span>Company News</span>
          </button>
          <button
            type="button"
            onClick={() => setActiveTab("sentiment")}
            className={`flex items-center gap-1.5 rounded-lg px-3.5 py-1.5 text-xs font-medium transition-all ${
              activeTab === "sentiment"
                ? "border border-cyan-500/40 bg-cyan-950/50 text-cyan-300 shadow-[0_0_12px_rgba(0,240,255,0.18)]"
                : "text-text-secondary hover:text-text-primary hover:bg-cyan-950/20"
            }`}
          >
            <Sparkles className="h-3.5 w-3.5" />
            <span>FinBERT Sentiment</span>
          </button>
        </div>
      </div>

      {/* CHARTS TAB */}
      {activeTab === "charts" && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            {/* Chart Type Toggle */}
            <div className="flex gap-1.5 rounded-lg border border-cyan-500/20 bg-[#030C16] p-1">
              <button
                type="button"
                onClick={() => setChartMode("candlestick")}
                className={`rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
                  chartMode === "candlestick"
                    ? "bg-cyan-500/20 text-cyan-300 border border-cyan-500/40"
                    : "text-text-secondary hover:text-text-primary"
                }`}
              >
                Candlestick
              </button>
              <button
                type="button"
                onClick={() => setChartMode("line")}
                className={`rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
                  chartMode === "line"
                    ? "bg-cyan-500/20 text-cyan-300 border border-cyan-500/40"
                    : "text-text-secondary hover:text-text-primary"
                }`}
              >
                Line
              </button>
              <button
                type="button"
                onClick={() => setChartMode("tradingview")}
                className={`rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
                  chartMode === "tradingview"
                    ? "bg-cyan-500/20 text-cyan-300 border border-cyan-500/40"
                    : "text-text-secondary hover:text-text-primary"
                }`}
              >
                TradingView Terminal
              </button>
            </div>

            {/* Timeframe intervals (for native charts) */}
            {chartMode !== "tradingview" && (
              <div className="flex items-center gap-1 rounded-lg border border-cyan-500/20 bg-[#030C16] p-1 text-xs">
                {INTERVAL_OPTIONS.map((opt) => (
                  <button
                    key={opt.label}
                    type="button"
                    onClick={() => setSelectedLabel(opt.label)}
                    className={`rounded px-2.5 py-1 text-[11px] font-mono transition-colors ${
                      selectedLabel === opt.label
                        ? "bg-cyan-500/30 text-cyan-300 font-bold border border-cyan-500/40"
                        : "text-text-secondary hover:text-text-primary"
                    }`}
                  >
                    {opt.label}
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Chart Rendering */}
          {chartMode === "candlestick" && (
            <>
              {barsLoading && (
                <Card role="status" className="h-80 animate-pulse bg-primary-50 border-cyan-500/10" />
              )}
              {barsError && (
                <Card role="alert" className="border-danger/40 bg-danger/5 text-danger">
                  Failed to load OHLCV data for {symbol}.
                </Card>
              )}
              {barsData && <OhlcvChart bars={barsData.bars} />}
            </>
          )}

          {chartMode === "line" && (
            <>
              {pricesLoading && (
                <Card role="status" className="h-60 animate-pulse bg-primary-50 border-cyan-500/10" />
              )}
              {pricesError && (
                <Card role="alert" className="border-danger/40 bg-danger/5 text-danger">
                  Failed to load historical prices for {symbol}.
                </Card>
              )}
              {pricesData && <PriceChart points={pricesData.points} />}
            </>
          )}

          {chartMode === "tradingview" && (
            <TradingViewWidget
              symbol={symbol}
              height={520}
              onFallbackToNative={() => setChartMode("candlestick")}
            />
          )}
        </div>
      )}

      {/* NEWS TAB */}
      {activeTab === "news" && (
        <div className="space-y-4">
          <StockNews symbol={symbol} limit={12} />
        </div>
      )}

      {/* SENTIMENT TAB */}
      {activeTab === "sentiment" && (
        <div className="space-y-4">
          <NewsSentimentCard symbol={symbol} />
        </div>
      )}

      {/* Corporate Actions Ledger */}
      <div className="mt-2">
        <h2 className="mb-2.5 text-sm font-bold uppercase tracking-wider text-text-primary flex items-center gap-2">
          <span>Corporate Actions</span>
          <span className="text-[10px] font-mono text-cyan-400 font-normal">
            (Splits & Dividends)
          </span>
        </h2>
        {actionsLoading && (
          <Card role="status" className="h-16 animate-pulse bg-primary-50 border-cyan-500/10" />
        )}
        {actionsError && (
          <Card role="alert" className="border-danger/40 bg-danger/5 text-danger">
            Failed to load corporate actions.
          </Card>
        )}
        {actionsData && actionsData.items.length === 0 && (
          <Card className="text-xs text-text-secondary bg-[#04101A]/60 border-cyan-500/10 p-4">
            No corporate actions recorded for this instrument.
          </Card>
        )}
        {actionsData && actionsData.items.length > 0 && (
          <Card className="overflow-x-auto p-0 rounded-xl border-cyan-500/20 bg-[#04101A]/80">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-cyan-500/15 text-left text-text-secondary bg-cyan-950/20">
                  <th className="px-4 py-3 font-medium">Ex-Date</th>
                  <th className="px-4 py-3 font-medium">Type</th>
                  <th className="px-4 py-3 font-medium">Ratio / Amount</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-cyan-500/10">
                {actionsData.items.map((action) => (
                  <tr key={action.id} className="hover:bg-cyan-500/5 transition-colors">
                    <td className="px-4 py-3 font-mono">{action.ex_date}</td>
                    <td className="px-4 py-3 font-medium text-cyan-300">
                      {TYPE_LABELS[action.action_type] ?? action.action_type}
                    </td>
                    <td className="px-4 py-3 font-mono">
                      {action.ratio ? `${action.ratio}:1` : action.cash_amount ?? "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </Card>
        )}
      </div>
    </motion.div>
  );
}
