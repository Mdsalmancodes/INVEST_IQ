"use client";

import React, { useMemo, useState } from "react";
import Link from "next/link";
import {
  Radio,
  TrendingDown,
  TrendingUp,
} from "lucide-react";

import { type StockData, VERIFIED_STOCKS } from "./types";
import { CompanyLogo } from "./CompanyLogo";
import {
  computeTechnicalIndicators,
  type ExtendedCandleData,
  formatChartDate,
  formatIndianVolume,
  getTimeframeCandles,
  type Timeframe,
} from "./chartUtils";
import type { Time } from "lightweight-charts";
import { useCurrentPrice, useOhlcvBars } from "../../../features/market-data/hooks/useMarketData";
import { useTheme } from "../../../features/theme";

export interface InteractiveTerminalChartProps {
  activeStock: StockData;
  stocks?: StockData[];
  onSelectStock: (stock: StockData) => void;
}

const TIMEFRAMES: readonly Timeframe[] = ["1D", "1W", "1M", "1Y", "ALL"] as const;
type ChartMode = "candles" | "line";

/**
 * Builds a smooth cubic Bezier spline path through an array of (x, y) coordinates.
 * Matches the CyberMarketChart flowing curve visual architecture.
 */
function buildSplinePath(points: { x: number; y: number }[]): string {
  if (points.length === 0 || !points[0]) return "";
  let d = `M ${points[0].x.toFixed(1)} ${points[0].y.toFixed(1)}`;
  for (let i = 1; i < points.length; i++) {
    const p0 = points[i - 1];
    const p1 = points[i];
    if (!p0 || !p1) continue;
    const mx = (p0.x + p1.x) / 2;
    d += ` C ${mx.toFixed(1)} ${p0.y.toFixed(1)}, ${mx.toFixed(1)} ${p1.y.toFixed(1)}, ${p1.x.toFixed(1)} ${p1.y.toFixed(1)}`;
  }
  return d;
}

export function InteractiveTerminalChart({
  activeStock,
  stocks,
  onSelectStock,
}: InteractiveTerminalChartProps) {
  const stockList = stocks && stocks.length > 0 ? stocks : VERIFIED_STOCKS;
  const { isDark } = useTheme();
  const [timeframe, setTimeframe] = useState<Timeframe>("1D");
  const [chartMode, setChartMode] = useState<ChartMode>("candles");
  const [showSma, setShowSma] = useState(true);
  const [showEma, setShowEma] = useState(true);
  const [showBollinger, setShowBollinger] = useState(false);
  const [showVolume, setShowVolume] = useState(true);

  // Crosshair hover index on the candles array
  const [hoverIndex, setHoverIndex] = useState<number | null>(null);

  // Live market quote hook for the canonical symbol
  const canonicalSymbol = activeStock.canonicalSymbol || `${activeStock.symbol}.NS`;
  const { data: liveQuote } = useCurrentPrice(canonicalSymbol);
  const { startStr, endStr } = useMemo(() => {
    const end = new Date();
    const daysByTimeframe: Record<Timeframe, number> = {
      "1D": 3,
      "1W": 10,
      "1M": 35,
      "1Y": 365,
      ALL: 1825,
    };
    const start = new Date(end.getTime() - daysByTimeframe[timeframe] * 24 * 3600 * 1000);
    return {
      startStr: start.toISOString().slice(0, 10),
      endStr: end.toISOString().slice(0, 10),
    };
  }, [timeframe]);
  const { data: ohlcvData } = useOhlcvBars(canonicalSymbol, {
    interval: timeframe === "1D" ? "15min" : "1d",
    start: startStr,
    end: endStr,
  });

  // Calculate live or baseline price & change
  const isLive = Boolean(liveQuote && liveQuote.price);
  const isStaleFallback = Boolean(isLive && liveQuote?.is_stale_fallback === true);
  const quoteTimestamp = liveQuote?.timestamp ?? liveQuote?.quoted_at ?? null;
  const quoteTimestampLabel = quoteTimestamp
    ? new Date(quoteTimestamp).toLocaleString("en-IN", {
        timeZone: "Asia/Kolkata",
        day: "2-digit",
        month: "short",
        hour: "2-digit",
        minute: "2-digit",
        hour12: false,
      }) + " IST"
    : null;
  const displayPrice = isLive && liveQuote?.price ? parseFloat(liveQuote.price) : activeStock.price;
  const displayPreviousClose = isLive && liveQuote?.previous_close
    ? parseFloat(liveQuote.previous_close)
    : activeStock.previousClose;

  const displayChange = isLive && liveQuote?.daily_change
    ? parseFloat(liveQuote.daily_change)
    : displayPrice - displayPreviousClose;

  const displayChangePct = isLive && liveQuote?.daily_change_pct
    ? parseFloat(liveQuote.daily_change_pct)
    : (displayChange / (displayPreviousClose || 1)) * 100;

  const isPositive = displayChange >= 0;

  const hasLiveBars = Boolean(ohlcvData && ohlcvData.bars && ohlcvData.bars.length > 0);

  // Retrieve candle dataset for the active stock and timeframe
  const candles: ExtendedCandleData[] = useMemo(() => {
    if (ohlcvData && ohlcvData.bars && ohlcvData.bars.length > 0) {
      let sourceBars = ohlcvData.bars;
      if (timeframe === "1D") {
        // Keep only the latest trading session date when multi-day window is returned
        const latestDay = sourceBars[sourceBars.length - 1]?.bar_time.slice(0, 10);
        if (latestDay) {
          const sameDay = sourceBars.filter((b) => b.bar_time.slice(0, 10) === latestDay);
          if (sameDay.length > 0) {
            sourceBars = sameDay;
          }
        }
      }
      return sourceBars.map((b) => {
        const o = parseFloat(b.open);
        const h = parseFloat(b.high);
        const l = parseFloat(b.low);
        const c = parseFloat(b.close);
        const v = b.volume || 0;
        const timeVal = timeframe === "1D"
          ? Math.floor(new Date(b.bar_time).getTime() / 1000)
          : b.bar_time.slice(0, 10);
        return {
          time: timeVal as Time,
          open: isNaN(o) ? displayPrice : o,
          high: isNaN(h) ? displayPrice : h,
          low: isNaN(l) ? displayPrice : l,
          close: isNaN(c) ? displayPrice : c,
          volume: v,
        };
      });
    }

    return getTimeframeCandles(activeStock, timeframe);
  }, [activeStock, timeframe, ohlcvData, displayPrice]);

  // Compute technical indicators deterministically from genuine candle observations
  const indicators = useMemo(() => {
    return computeTechnicalIndicators(candles);
  }, [candles]);

  // SVG Chart Geometry & ViewBox Dimensions
  const svgWidth = 850;
  const svgHeight = 350;
  const paddingLeft = 25;
  const paddingRight = 65; // dedicated space for clear right price axis labels
  const plotWidth = svgWidth - paddingLeft - paddingRight;

  const chartTop = 18;
  const chartBottom = 265;
  const chartHeight = chartBottom - chartTop;

  const volumeBottom = 320;
  const volumeHeight = 50;
  const timeAxisY = 338;

  // Compute price and volume bounds
  const { minPrice, maxPrice, maxVolume } = useMemo(() => {
    if (candles.length === 0) {
      return { minPrice: 0, maxPrice: 100, maxVolume: 100 };
    }
    let min = Infinity;
    let max = -Infinity;
    let maxVol = 0;
    for (const c of candles) {
      if (c.low < min) min = c.low;
      if (c.high > max) max = c.high;
      if (c.volume > maxVol) maxVol = c.volume;
    }
    if (showBollinger) {
      for (const b of indicators.bbLower) {
        if (b.value < min) min = b.value;
      }
      for (const b of indicators.bbUpper) {
        if (b.value > max) max = b.value;
      }
    }
    const padding = (max - min) * 0.08 || 1;
    return {
      minPrice: min - padding,
      maxPrice: max + padding,
      maxVolume: maxVol * 1.25 || 1,
    };
  }, [candles, indicators.bbLower, indicators.bbUpper, showBollinger]);

  const getX = (index: number) => {
    if (candles.length <= 1) return paddingLeft + plotWidth / 2;
    return paddingLeft + (index / (candles.length - 1)) * plotWidth;
  };

  const getY = (price: number) => {
    if (maxPrice === minPrice) return chartTop + chartHeight / 2;
    return chartBottom - ((price - minPrice) / (maxPrice - minPrice)) * chartHeight;
  };

  const getVolumeY = (vol: number) => {
    if (maxVolume <= 0) return volumeBottom;
    return volumeBottom - (vol / maxVolume) * volumeHeight;
  };

  // Build Splines matching Portfolio CyberMarketChart
  // 1. Cyan Trend Spline (EMA-12 in candle mode, Close price in line mode)
  const { trendSplinePath, trendAreaPath } = useMemo(() => {
    if (candles.length === 0) return { trendSplinePath: "", trendAreaPath: "" };

    const points = chartMode === "line"
      ? candles.map((c, idx) => ({ x: getX(idx), y: getY(c.close) }))
      : indicators.ema12.map((item, idx) => ({ x: getX(idx), y: getY(item.value) }));

    const spline = buildSplinePath(points);
    const lastX = getX(candles.length - 1);
    const firstX = getX(0);
    const area = spline ? `${spline} L ${lastX.toFixed(1)} ${chartBottom} L ${firstX.toFixed(1)} ${chartBottom} Z` : "";

    return { trendSplinePath: spline, trendAreaPath: area };
  }, [candles, indicators.ema12, chartMode, minPrice, maxPrice]);

  // 2. SMA-20 Spline (Amber)
  const smaSplinePath = useMemo(() => {
    if (!showSma || candles.length === 0) return "";
    const points = indicators.sma20.map((item, idx) => ({ x: getX(idx), y: getY(item.value) }));
    return buildSplinePath(points);
  }, [showSma, indicators.sma20, candles.length, minPrice, maxPrice]);

  // 3. Bollinger Bands Splines (Cyan dashed)
  const { bbUpperSplinePath, bbLowerSplinePath } = useMemo(() => {
    if (!showBollinger || candles.length === 0) return { bbUpperSplinePath: "", bbLowerSplinePath: "" };
    const upperPoints = indicators.bbUpper.map((item, idx) => ({ x: getX(idx), y: getY(item.value) }));
    const lowerPoints = indicators.bbLower.map((item, idx) => ({ x: getX(idx), y: getY(item.value) }));
    return {
      bbUpperSplinePath: buildSplinePath(upperPoints),
      bbLowerSplinePath: buildSplinePath(lowerPoints),
    };
  }, [showBollinger, indicators.bbUpper, indicators.bbLower, candles.length, minPrice, maxPrice]);

  // Active metrics: hover observation if crosshair is active, else latest closed candle
  const activeCandle = hoverIndex !== null && candles[hoverIndex]
    ? candles[hoverIndex]
    : candles[candles.length - 1] ?? {
        time: "",
        open: displayPrice,
        high: displayPrice,
        low: displayPrice,
        close: displayPrice,
        volume: 24800000,
      };

  const activeCandleChange = activeCandle.close - activeCandle.open;
  const activeCandleChangePct = activeCandle.open
    ? (activeCandleChange / activeCandle.open) * 100
    : 0;

  const { dateStr: activeDateStr, timeStr: activeTimeStr } = activeCandle.time
    ? formatChartDate(activeCandle.time, timeframe === "1D")
    : { dateStr: "—", timeStr: null };

  // Time Ticks along the bottom axis
  const timeTicks = useMemo(() => {
    if (candles.length === 0) return [];
    const step = Math.max(1, Math.floor(candles.length / 5));
    const ticks: { x: number; label: string }[] = [];
    for (let i = 0; i < candles.length; i += step) {
      const c = candles[i];
      if (!c) continue;
      const { dateStr, timeStr } = formatChartDate(c.time, timeframe === "1D");
      const label = timeframe === "1D" && timeStr ? timeStr.replace(" IST", "") : dateStr;
      ticks.push({ x: getX(i), label });
    }
    const lastIdx = candles.length - 1;
    const lastC = candles[lastIdx];
    const lastTick = ticks[ticks.length - 1];
    if (lastC && (!lastTick || lastTick.x < getX(lastIdx) - 50)) {
      const { dateStr, timeStr } = formatChartDate(lastC.time, timeframe === "1D");
      const label = timeframe === "1D" && timeStr ? timeStr.replace(" IST", "") : dateStr;
      ticks.push({ x: getX(lastIdx), label });
    }
    return ticks;
  }, [candles, timeframe]);

  // Interactive mouse move calculation on SVG canvas
  const handleMouseMove = (e: React.MouseEvent<SVGSVGElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const mouseX = e.clientX - rect.left;
    const svgScale = svgWidth / rect.width;
    const currentSvgX = mouseX * svgScale;

    const clampedX = Math.max(paddingLeft, Math.min(svgWidth - paddingRight, currentSvgX));
    const rawIdx = ((clampedX - paddingLeft) / plotWidth) * (candles.length - 1);
    const closestIdx = Math.round(rawIdx);
    const safeIdx = Math.max(0, Math.min(candles.length - 1, closestIdx));
    setHoverIndex(safeIdx);
  };

  const candleWidth = Math.max(3, Math.min(18, (plotWidth / (candles.length || 1)) * 0.52));

  // Color tokens mapped per theme
  const bullColor = isDark ? "#00FFC2" : "#059669";
  const bearColor = isDark ? "#FF3366" : "#DC2626";
  const splineStroke = isDark ? "#00F0FF" : "#0891B2";
  const smaStroke = isDark ? "#F59E0B" : "#D97706";
  const gridStroke = isDark ? "rgba(0, 240, 255, 0.08)" : "rgba(226, 232, 240, 0.9)";
  const axisTextFill = isDark ? "rgba(126, 162, 182, 0.85)" : "#64748B";
  const axisLineStroke = isDark ? "rgba(0, 240, 255, 0.15)" : "#E2E8F0";
  const crosshairStroke = isDark ? "#00F0FF" : "#0891B2";

  return (
    <div
      data-testid="interactive-terminal-chart"
      className={`relative overflow-hidden rounded-2xl border p-5 backdrop-blur-2xl transition-all ${
        isDark
          ? "border-cyan-500/20 bg-gradient-to-b from-[#020912]/95 via-[#030e1a]/90 to-[#02070d]/95 text-text-primary shadow-[0_8px_32px_rgba(0,0,0,0.7),0_0_24px_rgba(0,240,255,0.06)]"
          : "border-slate-200 bg-white text-slate-900 shadow-[0_4px_20px_-2px_rgba(15,23,42,0.06),0_1px_3px_rgba(15,23,42,0.04)]"
      }`}
    >
      {/* Background ambient cyber glow matching Portfolio CyberMarketChart */}
      <div className={`pointer-events-none absolute -top-24 -right-24 h-72 w-72 rounded-full blur-3xl ${isDark ? "bg-cyan-500/10" : "bg-cyan-500/05"}`} />
      <div className={`pointer-events-none absolute -bottom-24 -left-24 h-72 w-72 rounded-full blur-3xl ${isDark ? "bg-emerald-500/10" : "bg-emerald-500/05"}`} />

      {/* Top Header: Stock Selector Pills with Genuine Company Logos */}
      <div className={`flex flex-col gap-4 border-b pb-5 ${isDark ? "border-cyan-500/15" : "border-slate-100"}`}>
        <div className="flex flex-wrap items-center justify-between gap-3">
          {/* Dynamic AI-Ready Equities Strip */}
          <div className="flex flex-wrap items-center gap-2">
            {stockList.map((stock) => {
              const isSelected = activeStock.symbol === stock.symbol;
              const isStockPos = stock.change >= 0;
              return (
                <button
                  key={stock.canonicalSymbol || stock.symbol}
                  type="button"
                  onClick={() => {
                    setHoverIndex(null);
                    onSelectStock(stock);
                  }}
                  className={`flex items-center gap-2 rounded-xl px-3 py-1.5 text-xs font-mono font-medium transition-all ${
                    isSelected
                      ? isDark
                        ? "border border-cyan-400/60 bg-cyan-500/15 text-cyan-300 shadow-[0_0_16px_rgba(0,240,255,0.25)] ring-1 ring-cyan-400/40"
                        : "border border-cyan-600 bg-cyan-50 text-cyan-800 shadow-sm ring-1 ring-cyan-600/30"
                      : isDark
                        ? "border border-cyan-500/15 bg-[#041422]/60 text-text-secondary hover:border-cyan-500/40 hover:text-text-primary hover:bg-[#061d33]/60"
                        : "border border-slate-200 bg-slate-50 text-slate-600 hover:border-slate-300 hover:text-slate-900 hover:bg-slate-100"
                  }`}
                  aria-label={`Select ${stock.name}`}
                >
                  <CompanyLogo
                    symbol={stock.symbol}
                    name={stock.name}
                    branding={stock.branding}
                    logoUrl={stock.logoUrl}
                    logoBg={stock.logoBg}
                    logoPadding={stock.logoPadding}
                    size="sm"
                  />
                  <span className="font-bold">{stock.symbol}</span>
                  {stock.isAiReady === true ? (
                    <span className="rounded bg-emerald-50 dark:bg-emerald-950/60 px-1 py-0.2 text-[9px] font-bold text-emerald-700 dark:text-emerald-400 border border-emerald-200 dark:border-emerald-500/30">
                      AI
                    </span>
                  ) : stock.volume === "—" && stock.changePct === 0 ? (
                    <span
                      className={`text-[10px] font-bold ${
                        isDark ? "text-cyan-400/80" : "text-cyan-700"
                      }`}
                    >
                      {stock.exchange}
                    </span>
                  ) : (
                    <span
                      className={`text-[10px] font-bold ${
                        isStockPos
                          ? isDark ? "text-emerald-400" : "text-emerald-600"
                          : isDark ? "text-rose-400" : "text-rose-600"
                      }`}
                    >
                      {isStockPos ? "+" : ""}
                      {stock.changePct.toFixed(1)}%
                    </span>
                  )}
                </button>
              );
            })}
          </div>

          {/* Timeframe Controls (1D, 1W, 1M, 1Y, ALL) */}
          <div
            className={`flex items-center gap-1 rounded-xl border p-1 text-xs font-mono ${
              isDark ? "border-cyan-500/20 bg-[#03111e]/80" : "border-slate-200 bg-slate-100"
            }`}
          >
            {TIMEFRAMES.map((tf) => (
              <button
                key={tf}
                type="button"
                onClick={() => {
                  setHoverIndex(null);
                  setTimeframe(tf);
                }}
                className={`rounded-lg px-2.5 py-1 transition-all ${
                  timeframe === tf
                    ? isDark
                      ? "bg-cyan-500/20 text-cyan-300 font-bold border border-cyan-500/30 shadow-sm"
                      : "bg-white text-cyan-800 font-bold border border-slate-200 shadow-sm"
                    : isDark
                      ? "text-text-secondary hover:text-text-primary"
                      : "text-slate-600 hover:text-slate-900"
                }`}
              >
                {tf}
              </button>
            ))}
          </div>
        </div>

        {/* Selected Instrument Detail Bar & Live Metrics */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pt-2">
          <div className="flex items-center gap-3.5">
            <CompanyLogo
              symbol={activeStock.symbol}
              name={activeStock.name}
              branding={activeStock.branding}
              logoUrl={activeStock.logoUrl}
              logoBg={activeStock.logoBg}
              logoPadding={activeStock.logoPadding}
              size="lg"
            />
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <h2 className="text-xl font-black tracking-tight text-slate-900 dark:text-white sm:text-2xl">
                  {activeStock.name}
                </h2>
                <span
                  className={`rounded px-2 py-0.5 text-xs font-mono font-bold border ${
                    isDark
                      ? "bg-cyan-950/80 text-cyan-300 border-cyan-500/30"
                      : "bg-cyan-50 text-cyan-800 border-cyan-200"
                  }`}
                >
                  {activeStock.exchange}: {activeStock.symbol} · {activeStock.currency}
                </span>
                <span className="text-[11px] font-mono text-slate-500 dark:text-text-secondary/70">
                  (Provider: {canonicalSymbol})
                </span>
                <Link
                  href={`/markets/${canonicalSymbol}`}
                  className={`rounded px-2 py-0.5 text-[11px] font-mono font-semibold border transition-colors ${
                    isDark
                      ? "border-cyan-500/30 bg-cyan-950/40 text-cyan-300 hover:bg-cyan-500/20"
                      : "border-cyan-200 bg-cyan-50 text-cyan-800 hover:bg-cyan-100"
                  }`}
                >
                  Full Analysis →
                </Link>
              </div>

              <div className="flex flex-wrap items-center gap-3 text-xs text-slate-600 dark:text-text-secondary mt-1">
                <span className={`flex items-center gap-1 font-semibold ${isLive && !isStaleFallback ? (isDark ? "text-cyan-400" : "text-cyan-700") : "text-amber-600 dark:text-amber-400"}`}>
                  <Radio className={`h-3 w-3 ${isLive && !isStaleFallback ? "animate-pulse" : ""}`} />
                  {isStaleFallback
                    ? "Last Session Close"
                    : isLive
                    ? "Latest Market Price"
                    : "Offline Reference Snapshot"}
                  {quoteTimestampLabel ? ` (${quoteTimestampLabel})` : ""}
                </span>
                {isLive && liveQuote?.source && (
                  <>
                    <span>•</span>
                    <span>Feed: {liveQuote.source}</span>
                  </>
                )}
                <span>•</span>
                <span>Market Cap: {activeStock.marketCap}</span>
                <span>•</span>
                <span>P/E: {activeStock.peRatio > 0 ? activeStock.peRatio : "—"}</span>
                <span>•</span>
                <span>Vol: {activeStock.volume}</span>
              </div>
            </div>
          </div>

          {/* Active Price Box */}
          <div className="flex flex-col sm:items-end">
            <div
              className={`font-mono text-2xl font-black tracking-tight text-slate-900 dark:text-white sm:text-3xl ${
                isDark ? "drop-shadow-[0_0_12px_rgba(0,240,255,0.4)]" : ""
              }`}
            >
              {displayPrice > 0
                ? `₹${displayPrice.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
                : "—"}
            </div>
            <div
              className={`flex items-center gap-1.5 font-mono text-xs font-bold mt-0.5 ${
                isPositive
                  ? isDark ? "text-[#00FFC2]" : "text-emerald-600"
                  : isDark ? "text-[#FF3366]" : "text-rose-600"
              }`}
            >
              {displayPrice > 0 ? (
                <>
                  {isPositive ? <TrendingUp className="h-3.5 w-3.5" /> : <TrendingDown className="h-3.5 w-3.5" />}
                  <span>
                    {isPositive ? "+" : ""}
                    {displayChange.toFixed(2)} ({isPositive ? "+" : ""}
                    {displayChangePct.toFixed(2)}%)
                  </span>
                  <span className="text-slate-500 dark:text-text-secondary/80 font-normal ml-1">Today</span>
                </>
              ) : (
                <span className="text-slate-500 dark:text-text-secondary/80 font-normal">
                  Awaiting live quote
                </span>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Fixed Crosshair Information Strip: Updates immediately on candle hover, displays latest closed candle on leave */}
      <div
        className={`my-3 flex flex-wrap items-center justify-between gap-3 rounded-xl border px-4 py-2.5 text-xs font-mono backdrop-blur-md transition-colors ${
          isDark
            ? "border-cyan-500/15 bg-[#031424]/90 text-text-secondary"
            : "border-slate-200 bg-slate-50 text-slate-600"
        }`}
      >
        <div className="flex flex-wrap items-center gap-x-2.5 gap-y-1">
          <span className={`flex items-center gap-1.5 font-medium ${isDark ? "text-white" : "text-slate-900"}`}>
            <span className={`h-1.5 w-1.5 rounded-full animate-pulse ${isDark ? "bg-cyan-400" : "bg-cyan-600"}`} />
            <span>{activeDateStr}</span>
          </span>
          {activeTimeStr && (
            <>
              <span className={isDark ? "text-cyan-500/40 select-none" : "text-slate-300 select-none"}>|</span>
              <span className={`font-semibold ${isDark ? "text-cyan-300" : "text-cyan-800"}`}>{activeTimeStr}</span>
            </>
          )}
          {!hasLiveBars && (
            <span className="rounded bg-amber-500/15 border border-amber-500/30 px-1.5 py-0.5 text-[10px] font-semibold text-amber-700 dark:text-amber-300">
              Reference Snapshot
            </span>
          )}
          <span className={isDark ? "text-cyan-500/40 select-none" : "text-slate-300 select-none"}>|</span>
          <span>O <strong className={`font-bold ${isDark ? "text-white" : "text-slate-900"}`}>₹{activeCandle.open.toFixed(2)}</strong></span>
          <span className={isDark ? "text-cyan-500/40 select-none" : "text-slate-300 select-none"}>|</span>
          <span>H <strong className={`font-bold ${isDark ? "text-[#00FFC2]" : "text-emerald-600"}`}>₹{activeCandle.high.toFixed(2)}</strong></span>
          <span className={isDark ? "text-cyan-500/40 select-none" : "text-slate-300 select-none"}>|</span>
          <span>L <strong className={`font-bold ${isDark ? "text-[#FF3366]" : "text-rose-600"}`}>₹{activeCandle.low.toFixed(2)}</strong></span>
          <span className={isDark ? "text-cyan-500/40 select-none" : "text-slate-300 select-none"}>|</span>
          <span>C <strong className={`font-bold ${isDark ? "text-white" : "text-slate-900"}`}>₹{activeCandle.close.toFixed(2)}</strong></span>
          <span className={isDark ? "text-cyan-500/40 select-none" : "text-slate-300 select-none"}>|</span>
          <span>Vol <strong className={`font-bold ${isDark ? "text-cyan-300" : "text-cyan-700"}`}>{formatIndianVolume(activeCandle.volume)}</strong></span>
          <span className={isDark ? "text-cyan-500/40 select-none" : "text-slate-300 select-none"}>|</span>
          <span
            className={`font-bold ${
              activeCandleChange >= 0
                ? isDark ? "text-[#00FFC2]" : "text-emerald-600"
                : isDark ? "text-[#FF3366]" : "text-rose-600"
            }`}
          >
            {activeCandleChange >= 0 ? "+" : ""}
            {activeCandleChange.toFixed(2)} ({activeCandleChange >= 0 ? "+" : ""}
            {activeCandleChangePct.toFixed(2)}%)
          </span>
        </div>

        {/* Chart View & Indicator Overlays Controls */}
        <div className="flex items-center gap-2">
          {/* Candle / Line toggle */}
          <div
            className={`flex items-center rounded-lg border p-0.5 text-[11px] ${
              isDark ? "border-cyan-500/20 bg-[#020b14]" : "border-slate-200 bg-white shadow-sm"
            }`}
          >
            <button
              type="button"
              onClick={() => setChartMode("candles")}
              className={`rounded px-2 py-0.5 transition-all ${
                chartMode === "candles"
                  ? isDark
                    ? "bg-cyan-500/25 text-cyan-300 font-bold shadow-sm"
                    : "bg-cyan-100 text-cyan-800 font-bold shadow-sm"
                  : isDark
                    ? "text-text-secondary hover:text-text-primary"
                    : "text-slate-600 hover:text-slate-900"
              }`}
            >
              Candles
            </button>
            <button
              type="button"
              onClick={() => setChartMode("line")}
              className={`rounded px-2 py-0.5 transition-all ${
                chartMode === "line"
                  ? isDark
                    ? "bg-cyan-500/25 text-cyan-300 font-bold shadow-sm"
                    : "bg-cyan-100 text-cyan-800 font-bold shadow-sm"
                  : isDark
                    ? "text-text-secondary hover:text-text-primary"
                    : "text-slate-600 hover:text-slate-900"
              }`}
            >
              Line
            </button>
          </div>

          {/* Volume toggle */}
          <button
            type="button"
            onClick={() => setShowVolume(!showVolume)}
            className={`rounded px-2 py-0.5 text-[10px] font-mono border transition-all ${
              showVolume
                ? isDark
                  ? "border-cyan-500/50 bg-cyan-500/20 text-cyan-300 font-bold"
                  : "border-cyan-600/40 bg-cyan-50 text-cyan-800 font-bold shadow-sm"
                : isDark
                  ? "border-border/30 bg-muted/20 text-text-secondary/60"
                  : "border-slate-200 bg-white text-slate-500 hover:text-slate-800"
            }`}
          >
            VOL
          </button>

          {/* SMA-20 toggle */}
          <button
            type="button"
            onClick={() => setShowSma(!showSma)}
            className={`rounded px-2 py-0.5 text-[10px] font-mono border transition-all ${
              showSma
                ? isDark
                  ? "border-amber-500/50 bg-amber-500/20 text-amber-300 font-bold"
                  : "border-amber-500/40 bg-amber-50 text-amber-700 font-bold shadow-sm"
                : isDark
                  ? "border-border/30 bg-muted/20 text-text-secondary/60"
                  : "border-slate-200 bg-white text-slate-500 hover:text-slate-800"
            }`}
          >
            SMA-20
          </button>

          {/* EMA-12 / Cyan Trend toggle */}
          <button
            type="button"
            onClick={() => setShowEma(!showEma)}
            className={`rounded px-2 py-0.5 text-[10px] font-mono border transition-all ${
              showEma
                ? isDark
                  ? "border-cyan-400/50 bg-cyan-500/20 text-cyan-300 font-bold shadow-[0_0_10px_rgba(0,240,255,0.25)]"
                  : "border-cyan-600/40 bg-cyan-50 text-cyan-800 font-bold shadow-sm"
                : isDark
                  ? "border-border/30 bg-muted/20 text-text-secondary/60"
                  : "border-slate-200 bg-white text-slate-500 hover:text-slate-800"
            }`}
          >
            EMA-12
          </button>

          {/* Bollinger Bands toggle */}
          <button
            type="button"
            onClick={() => setShowBollinger(!showBollinger)}
            className={`rounded px-2 py-0.5 text-[10px] font-mono border transition-all ${
              showBollinger
                ? isDark
                  ? "border-cyan-400/50 bg-cyan-500/20 text-cyan-300 font-bold"
                  : "border-cyan-600/40 bg-cyan-50 text-cyan-800 font-bold shadow-sm"
                : isDark
                  ? "border-border/30 bg-muted/20 text-text-secondary/60"
                  : "border-slate-200 bg-white text-slate-500 hover:text-slate-800"
            }`}
          >
            BB (±2σ)
          </button>
        </div>
      </div>

      {/* Main Chart Canvas Container - SVG Cyber Architecture identical to Portfolio CyberMarketChart */}
      <div
        className={`relative w-full overflow-hidden rounded-xl border p-2 select-none transition-colors ${
          isDark ? "border-cyan-500/15 bg-[#020712]" : "border-slate-200 bg-[#FCFDFE]"
        }`}
      >
        <svg
          viewBox={`0 0 ${svgWidth} ${svgHeight}`}
          className="w-full h-auto overflow-visible cursor-crosshair"
          onMouseMove={handleMouseMove}
          onMouseLeave={() => setHoverIndex(null)}
        >
          <defs>
            {/* Area gradient under the flowing cyan spline */}
            <linearGradient id="cyberAreaGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={isDark ? "#00F0FF" : "#0891B2"} stopOpacity={isDark ? "0.28" : "0.14"} />
              <stop offset="60%" stopColor={isDark ? "#00FFC2" : "#059669"} stopOpacity={isDark ? "0.08" : "0.04"} />
              <stop offset="100%" stopColor={isDark ? "#00F0FF" : "#0891B2"} stopOpacity="0" />
            </linearGradient>

            {/* Signature Cyber Neon Gaussian Blur Glow Filter */}
            <filter id="neonGlow" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="3" result="blur" />
              <feComposite in="SourceGraphic" in2="blur" operator="over" />
            </filter>
          </defs>

          {/* Horizontal Grid lines with readable Right Price Scale */}
          {[0.12, 0.32, 0.52, 0.72, 0.92].map((fraction, i) => {
            const y = chartTop + chartHeight * fraction;
            const price = maxPrice - fraction * (maxPrice - minPrice);
            return (
              <g key={i}>
                <line
                  x1={paddingLeft}
                  y1={y}
                  x2={svgWidth - paddingRight}
                  y2={y}
                  stroke={gridStroke}
                  strokeDasharray="4 4"
                />
                <text
                  x={svgWidth - 8}
                  y={y + 4}
                  textAnchor="end"
                  fill={axisTextFill}
                  fontSize="11"
                  fontFamily="var(--font-mono), monospace"
                  fontWeight="600"
                >
                  ₹{price.toFixed(price >= 1000 ? 0 : 1)}
                </text>
              </g>
            );
          })}

          {/* Translucent Cyan Area Gradient under spline */}
          {showEma && trendAreaPath && (
            <path d={trendAreaPath} fill="url(#cyberAreaGrad)" />
          )}

          {/* Candlestick Bars */}
          {chartMode === "candles" &&
            candles.map((candle, idx) => {
              const x = getX(idx);
              const yOpen = getY(candle.open);
              const yClose = getY(candle.close);
              const yHigh = getY(candle.high);
              const yLow = getY(candle.low);
              const isBull = candle.close >= candle.open;
              const color = isBull ? bullColor : bearColor;

              const top = Math.min(yOpen, yClose);
              const height = Math.max(Math.abs(yClose - yOpen), 2);
              const volY = getVolumeY(candle.volume);
              const volHeight = Math.max(2, volumeBottom - volY);

              return (
                <g key={idx} className="transition-opacity">
                  {/* Bottom Volume Histogram Bar */}
                  {showVolume && (
                    <rect
                      x={x - candleWidth / 2}
                      y={volY}
                      width={candleWidth}
                      height={volHeight}
                      fill={color}
                      opacity={hoverIndex === idx ? (isDark ? 0.7 : 0.8) : (isDark ? 0.25 : 0.35)}
                      rx="1"
                    />
                  )}

                  {/* Candlestick Wick */}
                  <line
                    x1={x}
                    y1={yHigh}
                    x2={x}
                    y2={yLow}
                    stroke={color}
                    strokeWidth="1.2"
                    opacity={0.85}
                  />

                  {/* Candlestick Body */}
                  <rect
                    x={x - candleWidth / 2}
                    y={top}
                    width={candleWidth}
                    height={height}
                    fill={color}
                    rx="1.5"
                    opacity={hoverIndex === idx ? 1 : 0.88}
                    filter={isDark && isBull ? "url(#neonGlow)" : undefined}
                  />
                </g>
              );
            })}

          {/* SMA-20 Overlay Spline (Amber) */}
          {showSma && smaSplinePath && (
            <path
              d={smaSplinePath}
              fill="none"
              stroke={smaStroke}
              strokeWidth="1.5"
              strokeOpacity="0.85"
            />
          )}

          {/* Bollinger Bands Upper & Lower Splines */}
          {showBollinger && bbUpperSplinePath && bbLowerSplinePath && (
            <>
              <path
                d={bbUpperSplinePath}
                fill="none"
                stroke={splineStroke}
                strokeWidth="1.2"
                strokeDasharray="4 4"
                strokeOpacity={isDark ? "0.6" : "0.5"}
              />
              <path
                d={bbLowerSplinePath}
                fill="none"
                stroke={splineStroke}
                strokeWidth="1.2"
                strokeDasharray="4 4"
                strokeOpacity={isDark ? "0.6" : "0.5"}
              />
            </>
          )}

          {/* Flowing Cyan Spline Path with Neon Glow (EMA-12 Trend Flow / Close Price) */}
          {showEma && trendSplinePath && (
            <path
              d={trendSplinePath}
              fill="none"
              stroke={splineStroke}
              strokeWidth={isDark ? "2.5" : "2"}
              filter={isDark ? "url(#neonGlow)" : undefined}
            />
          )}

          {/* Bottom Time Axis line and readable date/time labels */}
          <line
            x1={paddingLeft}
            y1={volumeBottom}
            x2={svgWidth - paddingRight}
            y2={volumeBottom}
            stroke={axisLineStroke}
          />
          {timeTicks.map((tick, i) => (
            <text
              key={i}
              x={tick.x}
              y={timeAxisY}
              textAnchor="middle"
              fill={axisTextFill}
              fontSize="10"
              fontFamily="var(--font-mono), monospace"
            >
              {tick.label}
            </text>
          ))}

          {/* Interactive Hover Crosshair & Glowing Observation Marker */}
          {hoverIndex !== null && candles[hoverIndex] && (
            <g pointerEvents="none">
              {/* Vertical crosshair line */}
              <line
                x1={getX(hoverIndex)}
                y1={chartTop}
                x2={getX(hoverIndex)}
                y2={volumeBottom}
                stroke={crosshairStroke}
                strokeWidth="1"
                strokeDasharray="3 3"
                opacity={isDark ? "0.85" : "0.6"}
              />
              {/* Horizontal crosshair line */}
              <line
                x1={paddingLeft}
                y1={getY(candles[hoverIndex].close)}
                x2={svgWidth - paddingRight}
                y2={getY(candles[hoverIndex].close)}
                stroke={crosshairStroke}
                strokeWidth="1"
                strokeDasharray="3 3"
                opacity={isDark ? "0.85" : "0.6"}
              />
              {/* Glowing circular point on curve matching Portfolio CyberMarketChart */}
              <circle
                cx={getX(hoverIndex)}
                cy={getY(candles[hoverIndex].close)}
                r="5"
                fill={splineStroke}
                stroke="#ffffff"
                strokeWidth="2"
                filter={isDark ? "url(#neonGlow)" : undefined}
              />
            </g>
          )}
        </svg>
      </div>

      {/* Footer Meta & Telemetry */}
      <div className="mt-3 flex flex-wrap items-center justify-between gap-3 text-[11px] font-mono text-slate-500 dark:text-text-secondary/80">
        <div className="flex items-center gap-3">
          <span className="flex items-center gap-1.5">
            <span
              className="h-2 w-2 rounded-sm"
              style={{ backgroundColor: bullColor }}
            />
            Bullish Candlestick
          </span>
          <span className="flex items-center gap-1.5">
            <span
              className="h-2 w-2 rounded-sm"
              style={{ backgroundColor: bearColor }}
            />
            Bearish Candlestick
          </span>
          <span className="flex items-center gap-1.5">
            <span
              className="h-0.5 w-3"
              style={{ backgroundColor: splineStroke }}
            />
            Neural Trend Flow (EMA-12)
          </span>
        </div>
        <div className="flex items-center gap-3">
          <span>Scale: Linear</span>
          <span>•</span>
          <span>Timezone: Asia/Kolkata (IST)</span>
          <span>•</span>
          <span className={`font-semibold ${isDark ? "text-cyan-400" : "text-cyan-700"}`}>
            ENGINE: SVG NEURAL VISUALIZER
          </span>
        </div>
      </div>
    </div>
  );
}
