"use client";

import { useMemo } from "react";

/**
 * AmbientCandlesticks — creates the deep cybernetic market trading atmosphere
 * from the reference design. Renders soft-focus, glowing candlestick chart
 * silhouettes and ambient light blooms behind the features grid.
 */
export function AmbientCandlesticks() {
  // Pre-calculate deterministic candlesticks for performance and zero layout shift
  const leftCandles = useMemo(
    () => [
      { height: 72, wickTop: 24, wickBottom: 16, type: "bull", y: 15, x: 2 },
      { height: 110, wickTop: 35, wickBottom: 20, type: "bull", y: 35, x: 5 },
      { height: 55, wickTop: 18, wickBottom: 25, type: "bear", y: 22, x: 8 },
      { height: 140, wickTop: 40, wickBottom: 30, type: "bull", y: 55, x: 4 },
      { height: 85, wickTop: 20, wickBottom: 22, type: "bull", y: 70, x: 7 },
      { height: 60, wickTop: 15, wickBottom: 18, type: "bear", y: 40, x: 10 },
      { height: 125, wickTop: 32, wickBottom: 28, type: "bull", y: 82, x: 3 },
    ],
    []
  );

  const rightCandles = useMemo(
    () => [
      { height: 95, wickTop: 28, wickBottom: 22, type: "bull", y: 18, x: 97 },
      { height: 65, wickTop: 16, wickBottom: 30, type: "bear", y: 32, x: 94 },
      { height: 130, wickTop: 42, wickBottom: 25, type: "bull", y: 50, x: 96 },
      { height: 75, wickTop: 20, wickBottom: 18, type: "bear", y: 68, x: 92 },
      { height: 115, wickTop: 36, wickBottom: 34, type: "bull", y: 75, x: 98 },
      { height: 80, wickTop: 25, wickBottom: 20, type: "bull", y: 42, x: 90 },
      { height: 100, wickTop: 30, wickBottom: 26, type: "bear", y: 88, x: 95 },
    ],
    []
  );

  return (
    <div
      aria-hidden="true"
      className="pointer-events-none absolute inset-0 -z-10 overflow-hidden select-none"
    >
      {/* Top and Center Ambient Radial Glows */}
      <div className="absolute -top-32 left-1/2 -translate-x-1/2 w-[700px] h-[350px] bg-gradient-to-b from-[#00F0FF]/15 via-[#00FFC2]/8 to-transparent blur-[100px] rounded-full" />
      <div className="absolute top-1/2 -left-48 -translate-y-1/2 w-[500px] h-[500px] bg-[#00F0FF]/10 blur-[120px] rounded-full" />
      <div className="absolute top-1/2 -right-48 -translate-y-1/2 w-[500px] h-[500px] bg-[#00FFC2]/8 blur-[120px] rounded-full" />

      {/* Left Candlesticks Cluster */}
      <div className="absolute inset-y-0 left-0 w-1/4 max-w-[280px] hidden md:block opacity-30 animate-candle-glow">
        <svg
          className="h-full w-full filter blur-[3px]"
          viewBox="0 0 100 800"
          preserveAspectRatio="none"
        >
          <defs>
            <linearGradient id="candle-cyan" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#00F0FF" stopOpacity="0.9" />
              <stop offset="100%" stopColor="#00A8B5" stopOpacity="0.4" />
            </linearGradient>
            <linearGradient id="candle-red" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#FF3366" stopOpacity="0.8" />
              <stop offset="100%" stopColor="#8A1535" stopOpacity="0.3" />
            </linearGradient>
          </defs>
          {leftCandles.map((c, i) => {
            const centerY = (c.y / 100) * 800;
            const top = centerY - c.height / 2;
            const wickTopY = top - c.wickTop;
            const wickBottomY = top + c.height + c.wickBottom;
            const isBull = c.type === "bull";

            return (
              <g key={i}>
                {/* Wick */}
                <line
                  x1={c.x * 3.5}
                  y1={wickTopY}
                  x2={c.x * 3.5}
                  y2={wickBottomY}
                  stroke={isBull ? "#00F0FF" : "#FF3366"}
                  strokeWidth="1.5"
                  strokeOpacity="0.7"
                />
                {/* Body */}
                <rect
                  x={c.x * 3.5 - 6}
                  y={top}
                  width="12"
                  height={c.height}
                  rx="2"
                  fill={isBull ? "url(#candle-cyan)" : "url(#candle-red)"}
                />
              </g>
            );
          })}
        </svg>
      </div>

      {/* Right Candlesticks Cluster */}
      <div className="absolute inset-y-0 right-0 w-1/4 max-w-[280px] hidden md:block opacity-30 animate-candle-glow" style={{ animationDelay: "-4s" }}>
        <svg
          className="h-full w-full filter blur-[3px]"
          viewBox="0 0 100 800"
          preserveAspectRatio="none"
        >
          {rightCandles.map((c, i) => {
            const centerY = (c.y / 100) * 800;
            const top = centerY - c.height / 2;
            const wickTopY = top - c.wickTop;
            const wickBottomY = top + c.height + c.wickBottom;
            const isBull = c.type === "bull";
            const xPos = 100 - (100 - c.x) * 3.5;

            return (
              <g key={i}>
                {/* Wick */}
                <line
                  x1={xPos}
                  y1={wickTopY}
                  x2={xPos}
                  y2={wickBottomY}
                  stroke={isBull ? "#00F0FF" : "#FF3366"}
                  strokeWidth="1.5"
                  strokeOpacity="0.7"
                />
                {/* Body */}
                <rect
                  x={xPos - 6}
                  y={top}
                  width="12"
                  height={c.height}
                  rx="2"
                  fill={isBull ? "url(#candle-cyan)" : "url(#candle-red)"}
                />
              </g>
            );
          })}
        </svg>
      </div>

      {/* Floating Micro-Particles */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-[20%] left-[18%] w-1.5 h-1.5 rounded-full bg-[#00F0FF] shadow-[0_0_8px_#00F0FF] animate-pulse" />
        <div className="absolute top-[45%] left-[12%] w-1 h-1 rounded-full bg-[#00FFC2] shadow-[0_0_6px_#00FFC2] animate-pulse" style={{ animationDelay: "1.5s" }} />
        <div className="absolute top-[75%] left-[22%] w-1.5 h-1.5 rounded-full bg-[#00F0FF] shadow-[0_0_8px_#00F0FF] animate-pulse" style={{ animationDelay: "3s" }} />
        <div className="absolute top-[25%] right-[16%] w-1 h-1 rounded-full bg-[#00FFC2] shadow-[0_0_6px_#00FFC2] animate-pulse" style={{ animationDelay: "0.8s" }} />
        <div className="absolute top-[60%] right-[14%] w-1.5 h-1.5 rounded-full bg-[#00F0FF] shadow-[0_0_8px_#00F0FF] animate-pulse" style={{ animationDelay: "2.2s" }} />
        <div className="absolute top-[80%] right-[20%] w-1 h-1 rounded-full bg-[#00FFC2] shadow-[0_0_6px_#00FFC2] animate-pulse" style={{ animationDelay: "3.7s" }} />
      </div>

      {/* Dotted Wave Ground Horizon Line */}
      <div className="absolute bottom-0 inset-x-0 h-40 bg-gradient-to-t from-[#02070D] via-[#02070D]/70 to-transparent" />
    </div>
  );
}
