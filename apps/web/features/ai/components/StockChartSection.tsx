"use client";

import { Card } from "@investiq/ui";
import { useState } from "react";
import { BarChart3, LineChart, RefreshCw } from "lucide-react";
import { useHistoricalPrices, useOhlcvBars } from "../../market-data/hooks/useMarketData";
import { OhlcvChart } from "../../market-data/components/OhlcvChart";
import { PriceChart } from "../../market-data/components/PriceChart";

export interface StockChartSectionProps {
  symbol: string;
}

const TIMEFRAMES = [
  { label: "1D", interval: "5min", days: 1 },
  { label: "1W", interval: "15min", days: 7 },
  { label: "1M", interval: "1h", days: 30 },
  { label: "3M", interval: "1d", days: 90 },
  { label: "6M", interval: "1d", days: 180 },
  { label: "1Y", interval: "1d", days: 365 },
] as const;

export function StockChartSection({ symbol }: StockChartSectionProps) {
  const [chartType, setChartType] = useState<"candlestick" | "line">("candlestick");
  const [selectedLabel, setSelectedLabel] = useState<string>("3M");

  const activeOption = TIMEFRAMES.find((t) => t.label === selectedLabel) ?? TIMEFRAMES[3];

  const now = new Date();
  const startDate = new Date();
  startDate.setDate(now.getDate() - activeOption.days);
  const startStr = startDate.toISOString().split("T")[0];
  const endStr = now.toISOString().split("T")[0];

  const {
    data: barsData,
    isLoading: barsLoading,
    isError: barsError,
    refetch: refetchBars,
  } = useOhlcvBars(symbol, {
    interval: activeOption.interval,
    start: startStr,
    end: endStr,
  });

  const {
    data: pricesData,
    isLoading: pricesLoading,
    isError: pricesError,
    refetch: refetchPrices,
  } = useHistoricalPrices(symbol, {
    interval: activeOption.interval,
    start: startStr,
    end: endStr,
  });

  return (
    <Card className="rounded-2xl border border-primary-100/60 bg-surface p-5 shadow-sm">
      {/* Header with Chart Controls */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between border-b border-primary-100/60 pb-3 mb-4 gap-3">
        <div>
          <h3 className="text-base font-semibold text-text-primary">
            Historical Market Price & OHLCV Analysis
          </h3>
          <p className="text-xs text-text-secondary">
            Real market observations for {symbol} · Timeframe: {activeOption.label}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {/* Chart Type Toggle */}
          <div className="flex items-center rounded-lg border border-primary-200 bg-surface-elevated p-0.5 text-xs">
            <button
              type="button"
              onClick={() => setChartType("candlestick")}
              className={`flex items-center gap-1 rounded-md px-2.5 py-1 font-medium transition-colors ${
                chartType === "candlestick"
                  ? "bg-surface text-primary shadow-xs font-semibold"
                  : "text-text-secondary hover:text-text-primary"
              }`}
            >
              <BarChart3 className="h-3.5 w-3.5" />
              <span>Candles</span>
            </button>
            <button
              type="button"
              onClick={() => setChartType("line")}
              className={`flex items-center gap-1 rounded-md px-2.5 py-1 font-medium transition-colors ${
                chartType === "line"
                  ? "bg-surface text-primary shadow-xs font-semibold"
                  : "text-text-secondary hover:text-text-primary"
              }`}
            >
              <LineChart className="h-3.5 w-3.5" />
              <span>Line</span>
            </button>
          </div>

          {/* Timeframe Interval Buttons */}
          <div className="flex items-center rounded-lg border border-primary-200 bg-surface-elevated p-0.5 text-xs">
            {TIMEFRAMES.map((tf) => (
              <button
                key={tf.label}
                type="button"
                onClick={() => setSelectedLabel(tf.label)}
                className={`rounded-md px-2.5 py-1 text-[11px] font-mono transition-colors ${
                  selectedLabel === tf.label
                    ? "bg-primary text-surface font-semibold shadow-xs"
                    : "text-text-secondary hover:text-text-primary"
                }`}
              >
                {tf.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Chart Canvas */}
      {chartType === "candlestick" ? (
        barsLoading ? (
          <div className="flex h-80 items-center justify-center animate-pulse rounded-xl bg-primary-50">
            <span className="text-xs text-text-secondary">Loading market bars…</span>
          </div>
        ) : barsError ? (
          <div className="flex h-80 flex-col items-center justify-center rounded-xl border border-danger/20 bg-danger/5 p-4 text-center">
            <p className="text-sm font-medium text-danger">Unable to load candlestick bars.</p>
            <button
              type="button"
              onClick={() => refetchBars()}
              className="mt-2 inline-flex items-center gap-1 text-xs text-primary hover:underline"
            >
              <RefreshCw className="h-3.5 w-3.5" />
              <span>Retry</span>
            </button>
          </div>
        ) : (
          <OhlcvChart bars={barsData?.bars ?? []} />
        )
      ) : pricesLoading ? (
        <div className="flex h-80 items-center justify-center animate-pulse rounded-xl bg-primary-50">
          <span className="text-xs text-text-secondary">Loading historical prices…</span>
        </div>
      ) : pricesError ? (
        <div className="flex h-80 flex-col items-center justify-center rounded-xl border border-danger/20 bg-danger/5 p-4 text-center">
          <p className="text-sm font-medium text-danger">Unable to load price series.</p>
          <button
            type="button"
            onClick={() => refetchPrices()}
            className="mt-2 inline-flex items-center gap-1 text-xs text-primary hover:underline"
          >
            <RefreshCw className="h-3.5 w-3.5" />
            <span>Retry</span>
          </button>
        </div>
      ) : (
        <PriceChart points={pricesData?.points ?? []} />
      )}
    </Card>
  );
}
