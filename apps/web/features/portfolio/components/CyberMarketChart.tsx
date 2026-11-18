"use client";

import { useMemo, useState } from "react";
import { useTheme } from "../../theme";

interface CandleData {
  time: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

const TIMEFRAMES = ["1D", "1W", "1M", "1Y", "ALL"] as const;
type Timeframe = (typeof TIMEFRAMES)[number];

// Deterministic seeded PRNG (Mulberry32) so illustrative preview candles match identically
// across SSR and client hydration (zero React hydration mismatch #418).
function createSeededRandom(seed: number): () => number {
  let state = Math.floor(seed * 1000) >>> 0;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let t = Math.imul(state ^ (state >>> 15), 1 | state);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Generate deterministic illustrative candle data matching the cyber aesthetic
function generateMockCandles(count: number, basePrice: number, volatility: number): CandleData[] {
  const candles: CandleData[] = [];
  let current = basePrice;
  const rand = createSeededRandom(basePrice + count * 17 + volatility * 13);

  for (let i = count - 1; i >= 0; i--) {
    const barIdx = count - i;
    const time = `S${String(barIdx).padStart(2, "0")}`;

    const delta = (rand() - 0.46) * volatility;
    const open = current;
    const close = Math.max(open + delta, basePrice * 0.5);
    const high = Math.max(open, close) + rand() * (volatility * 0.6);
    const low = Math.min(open, close) - rand() * (volatility * 0.6);
    const volume = Math.floor(rand() * 50000 + 15000);

    candles.push({ time, open, high, low, close, volume });
    current = close;
  }

  return candles;
}

export const REAL_STOCKS_PRESET = [
  { symbol: "RELIANCE", name: "Reliance Industries Ltd", basePrice: 1158.0, currency: "INR" },
  { symbol: "TCS", name: "Tata Consultancy Services Ltd", basePrice: 2460.0, currency: "INR" },
  { symbol: "HDFCBANK", name: "HDFC Bank Ltd", basePrice: 685.3, currency: "INR" },
  { symbol: "HINDUNILVR", name: "Hindustan Unilever Ltd", basePrice: 1815.8, currency: "INR" },
  { symbol: "INFY", name: "Infosys Ltd", basePrice: 1123.15, currency: "INR" },
  { symbol: "IIQ-AI", name: "INVEST IQ Neural Market Index", basePrice: 3686.49, currency: "USD" },
] as const;

export function CyberMarketChart({
  title = "INVEST IQ Neural Market Index",
  symbol = "IIQ-AI",
  currency = "USD",
  basePrice = 3450.25,
}: {
  title?: string;
  symbol?: string;
  currency?: string;
  basePrice?: number;
}) {
  const { isDark } = useTheme();
  const [selectedStock, setSelectedStock] = useState<string>(symbol);
  const [timeframe, setTimeframe] = useState<Timeframe>("1M");
  const [hoverIndex, setHoverIndex] = useState<number | null>(null);

  const activePreset = useMemo(() => {
    const found = REAL_STOCKS_PRESET.find((p) => p.symbol === selectedStock);
    if (found) return found;
    return {
      symbol,
      name: title,
      basePrice,
      currency,
    };
  }, [selectedStock, symbol, title, basePrice, currency]);

  const candleCount = useMemo(() => {
    switch (timeframe) {
      case "1D":
        return 24;
      case "1W":
        return 28;
      case "1M":
        return 32;
      case "1Y":
        return 40;
      case "ALL":
        return 48;
    }
  }, [timeframe]);

  const candles = useMemo(() => {
    return generateMockCandles(candleCount, activePreset.basePrice, activePreset.basePrice * 0.025);
  }, [candleCount, activePreset.basePrice]);

  const { minPrice, maxPrice, maxVolume } = useMemo(() => {
    let min = Infinity;
    let max = -Infinity;
    let maxVol = 0;
    for (const c of candles) {
      if (c.low < min) min = c.low;
      if (c.high > max) max = c.high;
      if (c.volume > maxVol) maxVol = c.volume;
    }
    const padding = (max - min) * 0.12 || 1;
    return {
      minPrice: min - padding,
      maxPrice: max + padding,
      maxVolume: maxVol * 1.3,
    };
  }, [candles]);

  const activeCandle = hoverIndex !== null ? candles[hoverIndex] : candles[candles.length - 1];
  const firstPrice = candles[0]?.open || 1;
  const lastPrice = activeCandle?.close || 1;
  const priceChange = lastPrice - firstPrice;
  const pctChange = ((priceChange / firstPrice) * 100).toFixed(2);
  const isPositive = priceChange >= 0;

  // Chart dimensions in SVG viewBox
  const svgWidth = 800;
  const svgHeight = 320;
  const chartHeight = 220;
  const volumeHeight = 60;
  const chartBottom = chartHeight;

  const getX = (index: number) => {
    return 30 + (index / (candles.length - 1)) * (svgWidth - 60);
  };

  const getY = (price: number) => {
    return chartBottom - ((price - minPrice) / (maxPrice - minPrice)) * (chartHeight - 30);
  };

  const getVolumeY = (vol: number) => {
    return svgHeight - (vol / maxVolume) * volumeHeight;
  };

  // Build smooth spline path for close prices
  const splinePath = useMemo(() => {
    if (candles.length === 0 || !candles[0]) return "";
    let d = `M ${getX(0)} ${getY(candles[0].close)}`;
    for (let i = 1; i < candles.length; i++) {
      const prev = candles[i - 1];
      const curr = candles[i];
      if (!prev || !curr) continue;
      const x0 = getX(i - 1);
      const y0 = getY(prev.close);
      const x1 = getX(i);
      const y1 = getY(curr.close);
      const mx = (x0 + x1) / 2;
      d += ` C ${mx} ${y0}, ${mx} ${y1}, ${x1} ${y1}`;
    }
    return d;
  }, [candles, minPrice, maxPrice]);

  const areaPath = useMemo(() => {
    if (!splinePath) return "";
    const lastX = getX(candles.length - 1);
    const firstX = getX(0);
    return `${splinePath} L ${lastX} ${chartBottom} L ${firstX} ${chartBottom} Z`;
  }, [splinePath, candles.length]);

  const bullColor = isDark ? "#00FFC2" : "#059669";
  const bearColor = isDark ? "#FF3366" : "#DC2626";
  const splineStroke = isDark ? "#00F0FF" : "#0891B2";
  const gridStroke = isDark ? "rgba(0, 240, 255, 0.07)" : "rgba(226, 232, 240, 0.9)";
  const gridTextFill = isDark ? "rgba(126, 162, 182, 0.5)" : "#64748B";

  return (
    <div className="cyber-panel rounded-2xl p-5 sm:p-7 shadow-2xl relative overflow-hidden">
      {/* Background ambient glow matching the image */}
      <div className={`pointer-events-none absolute -top-24 -right-24 h-72 w-72 rounded-full blur-3xl ${isDark ? "bg-cyan-500/10" : "bg-cyan-500/05"}`} />
      <div className={`pointer-events-none absolute -bottom-24 -left-24 h-72 w-72 rounded-full blur-3xl ${isDark ? "bg-emerald-500/10" : "bg-emerald-500/05"}`} />

      {/* Header telemetry and price HUD */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-100 dark:border-cyan-500/15 pb-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="font-mono text-xs font-semibold uppercase tracking-widest text-cyan-600 dark:text-cyan-400">
              {activePreset.symbol}
            </span>
            <span className="h-1.5 w-1.5 rounded-full bg-cyan-500 dark:bg-cyan-400" />
            <h3 className="text-lg font-bold text-slate-900 dark:text-text-primary tracking-tight">
              {activePreset.name}
            </h3>
          </div>

          <div className="mt-1 flex items-baseline gap-3">
            <span className="text-3xl font-black font-mono tracking-tight text-slate-900 dark:text-white dark:drop-shadow-[0_0_12px_rgba(0,240,255,0.4)]">
              {activePreset.currency === "INR" ? "₹" : "$"}
              {lastPrice.toLocaleString(undefined, {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2,
              })}
            </span>
            <span
              className={`flex items-center gap-1 text-sm font-semibold font-mono ${
                isPositive
                  ? isDark ? "text-[#00FFC2] glow-text-teal" : "text-emerald-600"
                  : isDark ? "text-[#FF3366]" : "text-rose-600"
              }`}
            >
              {isPositive ? "▲ +" : "▼ "}
              {pctChange}%
            </span>
          </div>
        </div>

        {/* Real Stock selector + Timeframe switchers */}
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex flex-wrap items-center gap-1 rounded-xl border border-slate-200 dark:border-cyan-500/20 bg-slate-100 dark:bg-[#030e18]/80 p-1">
            {REAL_STOCKS_PRESET.map((p) => (
              <button
                key={p.symbol}
                type="button"
                onClick={() => setSelectedStock(p.symbol)}
                className={`rounded-lg px-2.5 py-1 text-xs font-mono font-bold transition-all ${
                  activePreset.symbol === p.symbol
                    ? "bg-cyan-500 text-black shadow-[0_0_12px_rgba(0,240,255,0.6)]"
                    : "text-slate-600 dark:text-text-secondary hover:text-cyan-700 dark:hover:text-cyan-300 hover:bg-cyan-50 dark:hover:bg-cyan-500/10"
                }`}
              >
                {p.symbol}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-1 rounded-xl border border-slate-200 dark:border-cyan-500/25 bg-slate-100 dark:bg-[#030e18]/80 p-1">
            {TIMEFRAMES.map((tf) => (
              <button
                key={tf}
                type="button"
                onClick={() => setTimeframe(tf)}
                className={`rounded-lg px-3 py-1 text-xs font-mono font-medium transition-all ${
                  timeframe === tf
                    ? "bg-cyan-500 text-black font-bold shadow-[0_0_12px_rgba(0,240,255,0.6)]"
                    : "text-slate-600 dark:text-text-secondary hover:text-cyan-700 dark:hover:text-cyan-300 hover:bg-cyan-50 dark:hover:bg-cyan-500/10"
                }`}
              >
                {tf}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* OHLC readout bar */}
      <div className="mt-3 flex flex-wrap items-center gap-x-6 gap-y-1 font-mono text-xs text-slate-500 dark:text-text-secondary">
        <span>
          O:{" "}
          <strong className="text-slate-900 dark:text-text-primary">
            {activeCandle?.open.toFixed(2)}
          </strong>
        </span>
        <span>
          H:{" "}
          <strong className={isDark ? "text-[#00FFC2]" : "text-emerald-600"}>
            {activeCandle?.high.toFixed(2)}
          </strong>
        </span>
        <span>
          L:{" "}
          <strong className={isDark ? "text-[#FF3366]" : "text-rose-600"}>
            {activeCandle?.low.toFixed(2)}
          </strong>
        </span>
        <span>
          C:{" "}
          <strong className="text-slate-900 dark:text-text-primary">
            {activeCandle?.close.toFixed(2)}
          </strong>
        </span>
        <span>
          Vol:{" "}
          <strong className="text-cyan-600 dark:text-cyan-400">
            {activeCandle?.volume.toLocaleString()}
          </strong>
        </span>
        <span className="text-slate-400 dark:text-text-secondary/60">
          {activeCandle?.time}
        </span>
      </div>

      {/* SVG Canvas Chart */}
      <div className="relative mt-4 w-full select-none">
        <svg
          viewBox={`0 0 ${svgWidth} ${svgHeight}`}
          className="w-full h-auto overflow-visible cursor-crosshair"
          onMouseLeave={() => setHoverIndex(null)}
        >
          <defs>
            <linearGradient id="cyberAreaGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={isDark ? "#00F0FF" : "#0891B2"} stopOpacity={isDark ? "0.28" : "0.14"} />
              <stop offset="60%" stopColor={isDark ? "#00FFC2" : "#059669"} stopOpacity={isDark ? "0.08" : "0.04"} />
              <stop offset="100%" stopColor={isDark ? "#00F0FF" : "#0891B2"} stopOpacity="0" />
            </linearGradient>

            <filter id="neonGlow" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="3" result="blur" />
              <feComposite in="SourceGraphic" in2="blur" operator="over" />
            </filter>
          </defs>

          {/* Horizontal Grid lines */}
          {[0.2, 0.4, 0.6, 0.8].map((fraction, i) => {
            const y = chartBottom * fraction;
            const price = maxPrice - fraction * (maxPrice - minPrice);
            return (
              <g key={i}>
                <line
                  x1="30"
                  y1={y}
                  x2={svgWidth - 30}
                  y2={y}
                  stroke={gridStroke}
                  strokeDasharray="4 4"
                />
                <text
                  x={svgWidth - 25}
                  y={y + 3}
                  fill={gridTextFill}
                  fontSize="10"
                  fontFamily="monospace"
                >
                  {price.toFixed(0)}
                </text>
              </g>
            );
          })}

          {/* Area gradient under the price spline */}
          <path d={areaPath} fill="url(#cyberAreaGrad)" />

          {/* Price spline line with neon cyan glow */}
          <path
            d={splinePath}
            fill="none"
            stroke={splineStroke}
            strokeWidth={isDark ? "2.5" : "2"}
            filter={isDark ? "url(#neonGlow)" : undefined}
          />

          {/* Candlestick bars matching the image's background candles */}
          {candles.map((candle, idx) => {
            const x = getX(idx);
            const yOpen = getY(candle.open);
            const yClose = getY(candle.close);
            const yHigh = getY(candle.high);
            const yLow = getY(candle.low);
            const isBull = candle.close >= candle.open;
            const color = isBull ? bullColor : bearColor;

            const top = Math.min(yOpen, yClose);
            const height = Math.max(Math.abs(yClose - yOpen), 2);
            const candleWidth = Math.max(
              (svgWidth / candles.length) * 0.45,
              4
            );

            const volY = getVolumeY(candle.volume);
            const volHeight = svgHeight - volY;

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
                  opacity={hoverIndex === idx ? (isDark ? 0.65 : 0.75) : (isDark ? 0.25 : 0.3)}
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
                  opacity={0.8}
                />

                {/* Candlestick Body */}
                <rect
                  x={x - candleWidth / 2}
                  y={top}
                  width={candleWidth}
                  height={height}
                  fill={color}
                  rx="1.5"
                  opacity={hoverIndex === idx ? 1 : 0.85}
                  filter={isDark && isBull ? "url(#neonGlow)" : undefined}
                />
              </g>
            );
          })}

          {/* Interactive Hover Crosshair */}
          {hoverIndex !== null && candles[hoverIndex] && (
            <g pointerEvents="none">
              {/* Vertical crosshair line */}
              <line
                x1={getX(hoverIndex)}
                y1={10}
                x2={getX(hoverIndex)}
                y2={svgHeight}
                stroke={splineStroke}
                strokeWidth="1"
                strokeDasharray="3 3"
                opacity={isDark ? "0.85" : "0.6"}
              />
              {/* Horizontal crosshair line */}
              <line
                x1={30}
                y1={getY(candles[hoverIndex].close)}
                x2={svgWidth - 30}
                y2={getY(candles[hoverIndex].close)}
                stroke={splineStroke}
                strokeWidth="1"
                strokeDasharray="3 3"
                opacity={isDark ? "0.85" : "0.6"}
              />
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

      {/* Footer indicators */}
      <div className="mt-3 flex items-center justify-between border-t border-slate-100 dark:border-cyan-500/15 pt-3 font-mono text-xs text-slate-500 dark:text-text-secondary">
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
          <span className="hidden sm:flex items-center gap-1.5">
            <span
              className="h-0.5 w-3"
              style={{ backgroundColor: splineStroke }}
            />
            Neural Trend Line
          </span>
        </div>
        <div className={`font-semibold ${isDark ? "text-cyan-400" : "text-cyan-700"}`}>
          STATUS: SYNCHRONIZED
        </div>
      </div>
    </div>
  );
}
