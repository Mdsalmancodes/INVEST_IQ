"use client";

import React, { useMemo, useState } from "react";
import {
  BarChart3,
  LineChart,
  RefreshCw,
  TrendingDown,
  TrendingUp,
} from "lucide-react";

import {
  useCurrentPrice,
  useInstrumentCatalog,
  useOhlcvBars,
} from "../../market-data/hooks/useMarketData";
import { formatCurrency, resolveCurrency } from "../../../lib/currency";
import { VERIFIED_STOCKS, type StockData } from "../../../app/dashboard/components/types";
import {
  computeTechnicalIndicators,
  formatChartDate,
  formatIndianVolume,
  getTimeframeCandles,
  type ExtendedCandleData,
  type Timeframe,
} from "../../../app/dashboard/components/chartUtils";
import type { Time } from "lightweight-charts";

export interface AiMarketTerminalChartProps {
  symbol: string;
}

const TIMEFRAMES = [
  { label: "1D", tf: "1D" as Timeframe, interval: "5min", days: 1 },
  { label: "1W", tf: "1W" as Timeframe, interval: "15min", days: 7 },
  { label: "1M", tf: "1M" as Timeframe, interval: "1h", days: 30 },
  { label: "3M", tf: "1M" as Timeframe, interval: "1d", days: 90 },
  { label: "6M", tf: "1Y" as Timeframe, interval: "1d", days: 180 },
  { label: "1Y", tf: "1Y" as Timeframe, interval: "1d", days: 365 },
] as const;

type ChartMode = "candles" | "line";

/**
 * Builds a smooth cubic Bezier spline path through an array of (x, y) coordinates.
 * Matches the CyberMarketChart flowing curve visual architecture from Screenshot 1.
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

export function AiMarketTerminalChart({ symbol }: AiMarketTerminalChartProps) {
  const [selectedLabel, setSelectedLabel] = useState<string>("1M");
  const [chartMode, setChartMode] = useState<ChartMode>("candles");
  const [showTrendLine, setShowTrendLine] = useState(true);
  const [showSma, setShowSma] = useState(true);
  const [showBollinger, setShowBollinger] = useState(false);
  const [hoverIndex, setHoverIndex] = useState<number | null>(null);

  const activeTfOption =
    TIMEFRAMES.find((t) => t.label === selectedLabel) ?? TIMEFRAMES[2];

  // Date range for API queries
  const now = useMemo(() => new Date(), []);
  const { startStr, endStr } = useMemo(() => {
    const start = new Date(now.getTime() - activeTfOption.days * 24 * 3600 * 1000);
    return {
      startStr: start.toISOString().split("T")[0],
      endStr: now.toISOString().split("T")[0],
    };
  }, [now, activeTfOption.days]);

  // Real backend market data hooks
  const { data: liveQuote } = useCurrentPrice(symbol);
  const { data: catalogData } = useInstrumentCatalog();

  const {
    data: ohlcvData,
    isLoading: isBarsLoading,
  } = useOhlcvBars(symbol, {
    interval: activeTfOption.interval,
    start: startStr,
    end: endStr,
  });

  // Stock metadata lookup from live catalog first, then verified baseline list
  const verifiedStock: StockData | undefined = useMemo(() => {
    const cleanSym = symbol.replace(/\.(NS|BO)$/i, "").toUpperCase();
    const catalogMatch = catalogData?.items?.find(
      (s) => s.symbol.toUpperCase() === symbol.toUpperCase()
    );
    const baseMatch = VERIFIED_STOCKS.find(
      (s) => s.symbol.toUpperCase() === cleanSym || s.canonicalSymbol.toUpperCase() === symbol.toUpperCase()
    );
    if (baseMatch) {
      return catalogMatch
        ? {
            ...baseMatch,
            name: catalogMatch.name || baseMatch.name,
            exchange: (catalogMatch.exchange as StockData["exchange"]) || baseMatch.exchange,
            currency: catalogMatch.currency || baseMatch.currency,
          }
        : baseMatch;
    }
    return {
        symbol: cleanSym,
        canonicalSymbol: symbol,
        name: catalogMatch?.name ?? `${cleanSym} Equity`,
        sector: "Market Equity",
        price: liveQuote?.price ? parseFloat(liveQuote.price) : 0,
        previousClose: liveQuote?.previous_close ? parseFloat(liveQuote.previous_close) : 0,
        change: liveQuote?.daily_change ? parseFloat(liveQuote.daily_change) : 0,
        changePct: liveQuote?.daily_change_pct ? parseFloat(liveQuote.daily_change_pct) : 0,
        volume: "—",
        marketCap: "—",
        peRatio: 0,
        dayHigh: 0,
        dayLow: 0,
        high52w: 0,
        low52w: 0,
        currency: catalogMatch?.currency ?? resolveCurrency(symbol),
        exchange:
          (catalogMatch?.exchange as StockData["exchange"]) ??
          (symbol.endsWith(".NS") ? "NSE" : symbol.endsWith(".BO") ? "BSE" : "NASDAQ"),
        dataSourceLabel: "Live Market Intelligence Feed",
        branding: {
          primaryColor: "#020B12",
          secondaryColor: "#00E5F0",
          monogramBg: "bg-cyan-950/60",
          monogramText: "text-cyan-400",
          accentBorder: "border-cyan-500/30",
        },
        candles: [],
        news: [],
      };
  }, [symbol, liveQuote, catalogData]);

  // Current price calculations
  const displayPrice = liveQuote?.price ? parseFloat(liveQuote.price) : verifiedStock.price;
  const displayPrevClose = liveQuote?.previous_close
    ? parseFloat(liveQuote.previous_close)
    : verifiedStock.previousClose;
  const displayChange = liveQuote?.daily_change
    ? parseFloat(liveQuote.daily_change)
    : displayPrice - displayPrevClose;
  const displayChangePct = liveQuote?.daily_change_pct
    ? parseFloat(liveQuote.daily_change_pct)
    : displayPrevClose > 0
    ? (displayChange / displayPrevClose) * 100
    : 0;

  const isPositive = displayChange >= 0;

  // Map candles: genuine API bars or deterministic timeframe candles
  const candles: ExtendedCandleData[] = useMemo(() => {
    if (ohlcvData && ohlcvData.bars && ohlcvData.bars.length > 0) {
      return ohlcvData.bars.map((b) => {
        const o = parseFloat(b.open);
        const h = parseFloat(b.high);
        const l = parseFloat(b.low);
        const c = parseFloat(b.close);
        const v = b.volume || 1000000;
        const timeVal =
          activeTfOption.label === "1D"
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

    // High quality deterministic fallback matching timeframe
    return getTimeframeCandles(verifiedStock, activeTfOption.tf);
  }, [ohlcvData, verifiedStock, activeTfOption, displayPrice]);

  // Technical Indicators (EMA-12, SMA-20, Bollinger Bands, Volume)
  const indicators = useMemo(() => {
    return computeTechnicalIndicators(candles);
  }, [candles]);

  // Chart Geometry matching the Portfolio Terminal (Screenshot 1)
  const svgWidth = 960;
  const svgHeight = 420;
  const paddingLeft = 32;
  const paddingRight = 72; // dedicated space for price scale
  const plotWidth = svgWidth - paddingLeft - paddingRight;

  const chartTop = 24;
  const chartBottom = 320;
  const chartHeight = chartBottom - chartTop;

  const volumeBottom = 390;
  const volumeHeight = 60;

  // Min/Max Price and Volume bounds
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
      maxVolume: maxVol * 1.3 || 1,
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

  // 1. Neon Cyan Glowing Spline Path (Screenshot 1)
  const { trendSplinePath, trendAreaPath } = useMemo(() => {
    if (candles.length === 0) return { trendSplinePath: "", trendAreaPath: "" };

    const points =
      chartMode === "line"
        ? candles.map((c, idx) => ({ x: getX(idx), y: getY(c.close) }))
        : indicators.ema12.map((item, idx) => ({ x: getX(idx), y: getY(item.value) }));

    const spline = buildSplinePath(points);
    const lastX = getX(candles.length - 1);
    const firstX = getX(0);
    const area = spline
      ? `${spline} L ${lastX.toFixed(1)} ${chartBottom} L ${firstX.toFixed(1)} ${chartBottom} Z`
      : "";

    return { trendSplinePath: spline, trendAreaPath: area };
  }, [candles, indicators.ema12, chartMode, minPrice, maxPrice]);

  // 2. SMA-20 Spline (Amber)
  const smaSplinePath = useMemo(() => {
    if (!showSma || candles.length === 0) return "";
    const points = indicators.sma20.map((item, idx) => ({
      x: getX(idx),
      y: getY(item.value),
    }));
    return buildSplinePath(points);
  }, [showSma, indicators.sma20, candles.length, minPrice, maxPrice]);

  // 3. Bollinger Bands Splines (Cyan dashed)
  const { bbUpperSplinePath, bbLowerSplinePath } = useMemo(() => {
    if (!showBollinger || candles.length === 0)
      return { bbUpperSplinePath: "", bbLowerSplinePath: "" };
    const upperPoints = indicators.bbUpper.map((item, idx) => ({
      x: getX(idx),
      y: getY(item.value),
    }));
    const lowerPoints = indicators.bbLower.map((item, idx) => ({
      x: getX(idx),
      y: getY(item.value),
    }));
    return {
      bbUpperSplinePath: buildSplinePath(upperPoints),
      bbLowerSplinePath: buildSplinePath(lowerPoints),
    };
  }, [showBollinger, indicators.bbUpper, indicators.bbLower, candles.length, minPrice, maxPrice]);

  // Active hover candle or latest closed candle
  const activeCandle =
    hoverIndex !== null && candles[hoverIndex]
      ? candles[hoverIndex]
      : candles[candles.length - 1] ?? {
          time: "",
          open: displayPrice,
          high: displayPrice,
          low: displayPrice,
          close: displayPrice,
          volume: 24800000,
        };

  const { dateStr: activeDateStr, timeStr: activeTimeStr } = formatChartDate(
    activeCandle.time,
    activeTfOption.label === "1D"
  );

  // Grid fraction price lines
  const gridFractions = [0.15, 0.38, 0.62, 0.85];

  // Colors matching the Portfolio design in Screenshot 1
  const bullColor = "#00DFA2"; // Emerald neon
  const bearColor = "#FF4867"; // Coral / pink neon
  const cyanStroke = "#00E5F0"; // Neon Cyan

  return (
    <div className="relative overflow-hidden rounded-2xl border border-cyan-500/25 bg-[#071824]/90 p-5 sm:p-6 backdrop-blur-xl shadow-[0_8px_32px_rgba(0,0,0,0.7)] flex flex-col justify-between">
      {/* Background ambient glow matching Portfolio Screenshot 1 */}
      <div className="pointer-events-none absolute -top-28 -right-28 h-80 w-80 rounded-full bg-cyan-500/10 blur-3xl" />
      <div className="pointer-events-none absolute -bottom-28 -left-28 h-80 w-80 rounded-full bg-emerald-500/10 blur-3xl" />

      {/* Top Header Bar: Stock Name, Price, and Controls */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 border-b border-cyan-500/15 pb-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="font-mono text-xs font-bold tracking-widest text-cyan-400 uppercase">
              {symbol}
            </span>
            <span className="h-1.5 w-1.5 rounded-full bg-cyan-400 shadow-[0_0_8px_#00E5F0]" />
            <h3 className="text-base sm:text-lg font-bold text-[#F3F8FC] tracking-tight">
              {verifiedStock.name}
            </h3>
            <span className="rounded bg-cyan-950/80 px-2 py-0.5 text-[10px] font-mono text-cyan-300 border border-cyan-500/30">
              {verifiedStock.exchange}
            </span>
          </div>

          <div className="mt-1 flex items-baseline gap-3">
            <span className="text-2xl sm:text-3xl font-black font-mono tracking-tight text-[#F3F8FC] drop-shadow-[0_0_12px_rgba(0,229,240,0.35)]">
              {formatCurrency(displayPrice, resolveCurrency(symbol))}
            </span>
            <span
              className={`flex items-center gap-1 text-xs sm:text-sm font-bold font-mono ${
                isPositive ? "text-[#00DFA2]" : "text-[#FF4867]"
              }`}
            >
              {isPositive ? <TrendingUp className="h-3.5 w-3.5" /> : <TrendingDown className="h-3.5 w-3.5" />}
              <span>
                {isPositive ? "+" : ""}
                {displayChange.toFixed(2)} ({isPositive ? "+" : ""}
                {displayChangePct.toFixed(2)}%)
              </span>
            </span>
          </div>
        </div>

        {/* Chart Controls & Timeframe Selectors */}
        <div className="flex flex-wrap items-center gap-2 sm:gap-3">
          {/* Candles / Line Toggle */}
          <div className="flex items-center rounded-xl border border-cyan-500/30 bg-[#020B12]/80 p-1">
            <button
              type="button"
              onClick={() => setChartMode("candles")}
              className={`flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-mono font-medium transition-all ${
                chartMode === "candles"
                  ? "bg-cyan-500 text-black font-bold shadow-[0_0_12px_rgba(0,229,240,0.5)]"
                  : "text-[#91AFC0] hover:text-cyan-300 hover:bg-cyan-500/10"
              }`}
            >
              <BarChart3 className="h-3.5 w-3.5" />
              <span>Candles</span>
            </button>
            <button
              type="button"
              onClick={() => setChartMode("line")}
              className={`flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-mono font-medium transition-all ${
                chartMode === "line"
                  ? "bg-cyan-500 text-black font-bold shadow-[0_0_12px_rgba(0,229,240,0.5)]"
                  : "text-[#91AFC0] hover:text-cyan-300 hover:bg-cyan-500/10"
              }`}
            >
              <LineChart className="h-3.5 w-3.5" />
              <span>Line</span>
            </button>
          </div>

          {/* Indicator Overlay Toggles */}
          <div className="hidden sm:flex items-center gap-1 rounded-xl border border-cyan-500/20 bg-[#020B12]/80 p-1 text-[11px] font-mono">
            <button
              type="button"
              onClick={() => setShowTrendLine(!showTrendLine)}
              className={`rounded px-2 py-1 transition-all ${
                showTrendLine
                  ? "bg-cyan-950 text-cyan-300 border border-cyan-500/40"
                  : "text-[#91AFC0] hover:text-cyan-400"
              }`}
              title="Toggle Glowing Cyan Trend Spline (EMA-12)"
            >
              EMA-12
            </button>
            <button
              type="button"
              onClick={() => setShowSma(!showSma)}
              className={`rounded px-2 py-1 transition-all ${
                showSma
                  ? "bg-amber-950/60 text-amber-300 border border-amber-500/40"
                  : "text-[#91AFC0] hover:text-amber-400"
              }`}
              title="Toggle SMA-20 Moving Average"
            >
              SMA-20
            </button>
            <button
              type="button"
              onClick={() => setShowBollinger(!showBollinger)}
              className={`rounded px-2 py-1 transition-all ${
                showBollinger
                  ? "bg-cyan-950/60 text-cyan-200 border border-cyan-400/40"
                  : "text-[#91AFC0] hover:text-cyan-300"
              }`}
              title="Toggle Bollinger Bands (±2σ)"
            >
              BB(20,2)
            </button>
          </div>

          {/* Timeframe Buttons: 1D, 1W, 1M, 3M, 6M, 1Y */}
          <div className="flex items-center gap-1 rounded-xl border border-cyan-500/30 bg-[#020B12]/80 p-1">
            {TIMEFRAMES.map((tf) => (
              <button
                key={tf.label}
                type="button"
                onClick={() => setSelectedLabel(tf.label)}
                className={`rounded-lg px-2.5 py-1 text-xs font-mono font-bold transition-all ${
                  selectedLabel === tf.label
                    ? "bg-cyan-500 text-black shadow-[0_0_12px_rgba(0,229,240,0.6)]"
                    : "text-[#91AFC0] hover:text-cyan-300 hover:bg-cyan-500/10"
                }`}
              >
                {tf.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* OHLCV Telemetry Readout Bar (Active Hover or Latest) */}
      <div className="mt-3 flex flex-wrap items-center gap-x-5 gap-y-1 font-mono text-xs text-[#91AFC0] border-b border-cyan-500/10 pb-2">
        <span>
          O:{" "}
          <strong className="text-[#F3F8FC]">
            {activeCandle?.open.toFixed(2)}
          </strong>
        </span>
        <span>
          H:{" "}
          <strong className="text-[#00DFA2]">
            {activeCandle?.high.toFixed(2)}
          </strong>
        </span>
        <span>
          L:{" "}
          <strong className="text-[#FF4867]">
            {activeCandle?.low.toFixed(2)}
          </strong>
        </span>
        <span>
          C:{" "}
          <strong className="text-[#F3F8FC]">
            {activeCandle?.close.toFixed(2)}
          </strong>
        </span>
        <span>
          Vol:{" "}
          <strong className="text-cyan-400">
            {formatIndianVolume(activeCandle?.volume || 0)}
          </strong>
        </span>
        <span className="text-[#91AFC0]/70 ml-auto">
          {activeDateStr} {activeTimeStr || ""}
        </span>
      </div>

      {/* Main SVG Chart Canvas */}
      <div className="relative mt-2 w-full select-none min-h-[340px]">
        {isBarsLoading && (
          <div className="absolute inset-0 z-20 flex flex-col items-center justify-center bg-[#071824]/80 backdrop-blur-sm rounded-xl">
            <RefreshCw className="h-6 w-6 animate-spin text-cyan-400 mb-2" />
            <span className="font-mono text-xs text-[#91AFC0]">
              Streaming market data for {symbol}…
            </span>
          </div>
        )}

        <svg
          viewBox={`0 0 ${svgWidth} ${svgHeight}`}
          className="w-full h-auto overflow-visible cursor-crosshair"
          onMouseLeave={() => setHoverIndex(null)}
        >
          <defs>
            {/* Emerald/Cyan Gradient Area under the spline */}
            <linearGradient id="cyberAreaGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#00E5F0" stopOpacity="0.25" />
              <stop offset="60%" stopColor="#00DFA2" stopOpacity="0.08" />
              <stop offset="100%" stopColor="#00E5F0" stopOpacity="0" />
            </linearGradient>

            {/* Glowing filter for trend line and bullish candles */}
            <filter id="neonGlow" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="3.2" result="blur" />
              <feComposite in="SourceGraphic" in2="blur" operator="over" />
            </filter>

            {/* Subtle glow filter */}
            <filter id="subtleGlow" x="-10%" y="-10%" width="120%" height="120%">
              <feGaussianBlur stdDeviation="1.5" result="blur" />
              <feComposite in="SourceGraphic" in2="blur" operator="over" />
            </filter>
          </defs>

          {/* Horizontal Grid lines with Right Price Axis */}
          {gridFractions.map((fraction, i) => {
            const y = chartTop + chartHeight * fraction;
            const price = maxPrice - fraction * (maxPrice - minPrice);
            return (
              <g key={i}>
                <line
                  x1={paddingLeft}
                  y1={y}
                  x2={svgWidth - paddingRight}
                  y2={y}
                  stroke="rgba(0, 229, 240, 0.08)"
                  strokeDasharray="4 4"
                />
                <text
                  x={svgWidth - paddingRight + 8}
                  y={y + 3.5}
                  fill="rgba(145, 175, 192, 0.65)"
                  fontSize="10"
                  fontFamily="monospace"
                  fontWeight="bold"
                >
                  {price.toFixed(price > 1000 ? 0 : 2)}
                </text>
              </g>
            );
          })}

          {/* Latest Price Right Axis Highlight Banner */}
          <g>
            <rect
              x={svgWidth - paddingRight + 4}
              y={getY(displayPrice) - 9}
              width={paddingRight - 8}
              height="18"
              rx="4"
              fill={isPositive ? "#00DFA2" : "#FF4867"}
              opacity="0.9"
            />
            <text
              x={svgWidth - paddingRight + 8}
              y={getY(displayPrice) + 3.5}
              fill="#020B12"
              fontSize="10"
              fontFamily="monospace"
              fontWeight="900"
            >
              {displayPrice.toFixed(displayPrice > 1000 ? 0 : 2)}
            </text>
          </g>

          {/* Area gradient under the price / trend spline */}
          {trendAreaPath && (
            <path d={trendAreaPath} fill="url(#cyberAreaGrad)" />
          )}

          {/* Bollinger Bands Splines */}
          {showBollinger && bbUpperSplinePath && bbLowerSplinePath && (
            <g opacity="0.6">
              <path
                d={bbUpperSplinePath}
                fill="none"
                stroke="#00E5F0"
                strokeWidth="1.2"
                strokeDasharray="3 3"
              />
              <path
                d={bbLowerSplinePath}
                fill="none"
                stroke="#00E5F0"
                strokeWidth="1.2"
                strokeDasharray="3 3"
              />
            </g>
          )}

          {/* SMA-20 Spline */}
          {showSma && smaSplinePath && (
            <path
              d={smaSplinePath}
              fill="none"
              stroke="#FFBF47"
              strokeWidth="1.6"
              opacity="0.75"
            />
          )}

          {/* Candlesticks Layer */}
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
              const height = Math.max(Math.abs(yClose - yOpen), 2.5);
              const candleWidth = Math.max(
                (plotWidth / candles.length) * 0.52,
                3.5
              );

              const volY = getVolumeY(candle.volume);
              const volHeight = Math.max(volumeBottom - volY, 2);

              return (
                <g
                  key={idx}
                  onMouseEnter={() => setHoverIndex(idx)}
                  className="transition-opacity hover:opacity-100"
                >
                  {/* Volume bar at bottom */}
                  <rect
                    x={x - candleWidth / 2}
                    y={volY}
                    width={candleWidth}
                    height={volHeight}
                    fill={color}
                    opacity={hoverIndex === idx ? 0.75 : 0.28}
                    rx="1"
                  />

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
                    opacity={hoverIndex === idx ? 1 : 0.9}
                    filter={isBull ? "url(#neonGlow)" : undefined}
                  />
                </g>
              );
            })}

          {/* Line Mode Price Stroke */}
          {chartMode === "line" && trendSplinePath && (
            <path
              d={trendSplinePath}
              fill="none"
              stroke={cyanStroke}
              strokeWidth="2.5"
              filter="url(#neonGlow)"
            />
          )}

          {/* Overlay Glowing Cyan Trend Spline (Screenshot 1) */}
          {chartMode === "candles" && showTrendLine && trendSplinePath && (
            <path
              d={trendSplinePath}
              fill="none"
              stroke={cyanStroke}
              strokeWidth="2.2"
              filter="url(#neonGlow)"
            />
          )}

          {/* Interactive Hover Crosshair */}
          {hoverIndex !== null && candles[hoverIndex] && (
            <g pointerEvents="none">
              {/* Vertical crosshair */}
              <line
                x1={getX(hoverIndex)}
                y1={chartTop}
                x2={getX(hoverIndex)}
                y2={volumeBottom}
                stroke={cyanStroke}
                strokeWidth="1"
                strokeDasharray="3 3"
                opacity="0.8"
              />
              {/* Horizontal price crosshair */}
              <line
                x1={paddingLeft}
                y1={getY(candles[hoverIndex]?.close ?? displayPrice)}
                x2={svgWidth - paddingRight}
                y2={getY(candles[hoverIndex]?.close ?? displayPrice)}
                stroke={cyanStroke}
                strokeWidth="1"
                strokeDasharray="3 3"
                opacity="0.8"
              />
              {/* Price dot on the curve */}
              <circle
                cx={getX(hoverIndex)}
                cy={getY(candles[hoverIndex]?.close ?? displayPrice)}
                r="4.5"
                fill="#00E5F0"
                stroke="#020B12"
                strokeWidth="2"
                filter="url(#neonGlow)"
              />
            </g>
          )}
        </svg>
      </div>

      {/* Bottom Footer Telemetry */}
      <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-cyan-500/10 pt-3 text-[11px] font-mono text-[#91AFC0]">
        <div className="flex items-center gap-3">
          <span className="flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-full bg-[#00E5F0] shadow-[0_0_6px_#00E5F0]" />
            Trend Spline (EMA-12)
          </span>
          <span className="flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-full bg-[#00DFA2]" />
            Bullish Candlestick
          </span>
          <span className="flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-full bg-[#FF4867]" />
            Bearish Candlestick
          </span>
        </div>
        <div className="text-right">
          <span>{verifiedStock.dataSourceLabel}</span>
        </div>
      </div>
    </div>
  );
}
