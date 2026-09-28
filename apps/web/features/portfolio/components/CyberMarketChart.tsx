"use client";

import { useMemo, useState } from "react";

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

// Generate realistic financial candle data matching the cyber aesthetic
function generateMockCandles(count: number, basePrice: number, volatility: number): CandleData[] {
  const candles: CandleData[] = [];
  let current = basePrice;
  const now = new Date();

  for (let i = count - 1; i >= 0; i--) {
    const time = new Date(now.getTime() - i * 3600 * 1000 * 4).toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      hour: "2-digit",
    });

    const delta = (Math.random() - 0.46) * volatility;
    const open = current;
    const close = Math.max(open + delta, basePrice * 0.5);
    const high = Math.max(open, close) + Math.random() * (volatility * 0.6);
    const low = Math.min(open, close) - Math.random() * (volatility * 0.6);
    const volume = Math.floor(Math.random() * 50000 + 15000);

    candles.push({ time, open, high, low, close, volume });
    current = close;
  }

  return candles;
}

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
  const [timeframe, setTimeframe] = useState<Timeframe>("1M");
  const [hoverIndex, setHoverIndex] = useState<number | null>(null);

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
    return generateMockCandles(candleCount, basePrice, basePrice * 0.035);
  }, [candleCount, basePrice]);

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

  return (
    <div className="cyber-panel rounded-2xl p-5 sm:p-7 shadow-2xl relative overflow-hidden">
      {/* Background ambient glow matching the image */}
      <div className="pointer-events-none absolute -top-24 -right-24 h-72 w-72 rounded-full bg-cyan-500/10 blur-3xl" />
      <div className="pointer-events-none absolute -bottom-24 -left-24 h-72 w-72 rounded-full bg-emerald-500/10 blur-3xl" />

      {/* Header telemetry and price HUD */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-cyan-500/15 pb-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="font-mono text-xs font-semibold uppercase tracking-widest text-cyan-400">
              {symbol}
            </span>
            <span className="h-1.5 w-1.5 rounded-full bg-cyan-400" />
            <h3 className="text-lg font-bold text-text-primary tracking-tight">
              {title}
            </h3>
          </div>

          <div className="mt-1 flex items-baseline gap-3">
            <span className="text-3xl font-black font-mono tracking-tight text-white drop-shadow-[0_0_12px_rgba(0,240,255,0.4)]">
              {currency === "INR" ? "₹" : "$"}
              {lastPrice.toLocaleString(undefined, {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2,
              })}
            </span>
            <span
              className={`flex items-center gap-1 text-sm font-semibold font-mono ${
                isPositive ? "text-[#00FFC2] glow-text-teal" : "text-[#FF3366]"
              }`}
            >
              {isPositive ? "▲ +" : "▼ "}
              {pctChange}%
            </span>
          </div>
        </div>

        {/* Timeframe switchers */}
        <div className="flex items-center gap-1 rounded-xl border border-cyan-500/25 bg-[#030e18]/80 p-1">
          {TIMEFRAMES.map((tf) => (
            <button
              key={tf}
              type="button"
              onClick={() => setTimeframe(tf)}
              className={`rounded-lg px-3 py-1 text-xs font-mono font-medium transition-all ${
                timeframe === tf
                  ? "bg-cyan-500 text-black font-bold shadow-[0_0_12px_rgba(0,240,255,0.6)]"
                  : "text-text-secondary hover:text-cyan-300 hover:bg-cyan-500/10"
              }`}
            >
              {tf}
            </button>
          ))}
        </div>
      </div>

      {/* OHLC readout bar */}
      <div className="mt-3 flex flex-wrap items-center gap-x-6 gap-y-1 font-mono text-xs text-text-secondary">
        <span>
          O:{" "}
          <strong className="text-text-primary">
            {activeCandle?.open.toFixed(2)}
          </strong>
        </span>
        <span>
          H:{" "}
          <strong className="text-[#00FFC2]">
            {activeCandle?.high.toFixed(2)}
          </strong>
        </span>
        <span>
          L:{" "}
          <strong className="text-[#FF3366]">
            {activeCandle?.low.toFixed(2)}
          </strong>
        </span>
        <span>
          C:{" "}
          <strong className="text-text-primary">
            {activeCandle?.close.toFixed(2)}
          </strong>
        </span>
        <span>
          Vol:{" "}
          <strong className="text-cyan-400">
            {activeCandle?.volume.toLocaleString()}
          </strong>
        </span>
        <span className="text-text-secondary/60">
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
              <stop offset="0%" stopColor="#00F0FF" stopOpacity="0.28" />
              <stop offset="60%" stopColor="#00FFC2" stopOpacity="0.08" />
              <stop offset="100%" stopColor="#00F0FF" stopOpacity="0" />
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
                  stroke="rgba(0, 240, 255, 0.07)"
                  strokeDasharray="4 4"
                />
                <text
                  x={svgWidth - 25}
                  y={y + 3}
                  fill="rgba(126, 162, 182, 0.5)"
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
            stroke="#00F0FF"
            strokeWidth="2.5"
            filter="url(#neonGlow)"
          />

          {/* Candlestick bars matching the image's background candles */}
          {candles.map((candle, idx) => {
            const x = getX(idx);
            const yOpen = getY(candle.open);
            const yClose = getY(candle.close);
            const yHigh = getY(candle.high);
            const yLow = getY(candle.low);
            const isBull = candle.close >= candle.open;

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
                  fill={isBull ? "#00FFC2" : "#FF3366"}
                  opacity={hoverIndex === idx ? 0.65 : 0.25}
                  rx="1"
                />

                {/* Candlestick Wick */}
                <line
                  x1={x}
                  y1={yHigh}
                  x2={x}
                  y2={yLow}
                  stroke={isBull ? "#00FFC2" : "#FF3366"}
                  strokeWidth="1.2"
                  opacity={0.8}
                />

                {/* Candlestick Body */}
                <rect
                  x={x - candleWidth / 2}
                  y={top}
                  width={candleWidth}
                  height={height}
                  fill={isBull ? "#00FFC2" : "#FF3366"}
                  rx="1.5"
                  opacity={hoverIndex === idx ? 1 : 0.85}
                  filter={isBull ? "url(#neonGlow)" : undefined}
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
                stroke="#00F0FF"
                strokeWidth="1"
                strokeDasharray="3 3"
                opacity="0.8"
              />
              {/* Horizontal crosshair line */}
              <line
                x1={30}
                y1={getY(candles[hoverIndex].close)}
                x2={svgWidth - 30}
                y2={getY(candles[hoverIndex].close)}
                stroke="#00F0FF"
                strokeWidth="1"
                strokeDasharray="3 3"
                opacity="0.8"
              />
              {/* Glowing point on curve */}
              <circle
                cx={getX(hoverIndex)}
                cy={getY(candles[hoverIndex].close)}
                r="5"
                fill="#00F0FF"
                stroke="#ffffff"
                strokeWidth="2"
                filter="url(#neonGlow)"
              />
            </g>
          )}
        </svg>
      </div>

      {/* Footer indicators */}
      <div className="mt-3 flex items-center justify-between border-t border-cyan-500/15 pt-3 font-mono text-xs text-text-secondary">
        <div className="flex items-center gap-3">
          <span className="flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-sm bg-[#00FFC2]" />
            Bullish Candlestick
          </span>
          <span className="flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-sm bg-[#FF3366]" />
            Bearish Candlestick
          </span>
          <span className="hidden sm:flex items-center gap-1.5">
            <span className="h-0.5 w-3 bg-[#00F0FF]" />
            Neural Trend Line
          </span>
        </div>
        <div className="text-cyan-400 font-semibold">
          AI LATENCY: 14ms
        </div>
      </div>
    </div>
  );
}
