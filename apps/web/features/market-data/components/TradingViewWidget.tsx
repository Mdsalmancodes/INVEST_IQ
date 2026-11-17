"use client";

import React, { memo, useEffect, useRef, useState } from "react";
import { AlertTriangle, BarChart2 } from "lucide-react";

export interface TradingViewWidgetProps {
  symbol: string;
  height?: number;
  className?: string;
  onFallbackToNative?: () => void;
}

/**
 * TradingViewWidget — embeds the full TradingView Advanced Chart widget
 * for in-depth technical analysis, indicators, and tools.
 *
 * Includes an automated fallback to the native high-precision chart
 * if the external TradingView CDN script fails to load, is blocked by CSP,
 * or the client is operating offline.
 */
function TradingViewWidgetComponent({
  symbol,
  height = 500,
  className = "",
  onFallbackToNative,
}: TradingViewWidgetProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const [loadError, setLoadError] = useState(false);

  // Normalize symbol for TradingView:
  // E.g., AAPL -> NASDAQ:AAPL, RELIANCE.NS -> NSE:RELIANCE
  const cleanSymbol = symbol.trim().toUpperCase();
  let tvSymbol = cleanSymbol;
  if (cleanSymbol.endsWith(".NS")) {
    tvSymbol = `NSE:${cleanSymbol.replace(".NS", "")}`;
  } else if (cleanSymbol.endsWith(".BO")) {
    tvSymbol = `BSE:${cleanSymbol.replace(".BO", "")}`;
  } else if (!cleanSymbol.includes(":")) {
    tvSymbol = `NASDAQ:${cleanSymbol}`;
  }

  useEffect(() => {
    setLoadError(false);
    if (!containerRef.current) return;

    // Reset container contents
    containerRef.current.innerHTML = `<div class="tradingview-widget-container__widget" style="width: 100%; height: ${height}px;"></div>`;

    const script = document.createElement("script");
    script.src = "https://s3.tradingview.com/external-embedding/embed-widget-advanced-chart.js";
    script.type = "text/javascript";
    script.async = true;

    const config = {
      autosize: true,
      symbol: tvSymbol,
      interval: "D",
      timezone: "Etc/UTC",
      theme: "dark",
      style: "1",
      locale: "en",
      backgroundColor: "#030C16",
      gridColor: "rgba(0, 240, 255, 0.05)",
      enable_publishing: false,
      allow_symbol_change: false,
      calendar: false,
      hide_top_toolbar: false,
      hide_legend: false,
      save_image: false,
      support_host: "https://www.tradingview.com",
    };

    script.innerHTML = JSON.stringify(config);

    script.onerror = () => {
      setLoadError(true);
    };

    containerRef.current.appendChild(script);

    return () => {
      if (script.parentNode) {
        script.parentNode.removeChild(script);
      }
    };
  }, [tvSymbol, height]);

  return (
    <div
      data-testid="tradingview-widget-wrapper"
      className={`w-full overflow-hidden rounded-xl border border-cyan-500/25 bg-[#030C16] ${className}`}
    >
      {loadError ? (
        <div
          data-testid="tradingview-fallback"
          className="flex flex-col items-center justify-center p-8 text-center"
          style={{ minHeight: `${height}px` }}
        >
          <div className="flex h-12 w-12 items-center justify-center rounded-full bg-amber-500/10 text-amber-400 mb-3 border border-amber-500/20">
            <AlertTriangle className="h-6 w-6" />
          </div>
          <h4 className="text-sm font-semibold text-text-primary">
            TradingView CDN Unavailable or Blocked
          </h4>
          <p className="mt-1 text-xs text-text-secondary max-w-md">
            External TradingView script could not be loaded. You can switch to our native
            zero-dependency high-precision charts to continue your analysis uninterrupted.
          </p>
          {onFallbackToNative && (
            <button
              type="button"
              onClick={onFallbackToNative}
              className="mt-4 flex items-center gap-2 rounded-lg border border-cyan-500/40 bg-cyan-950/60 px-4 py-2 text-xs font-medium text-cyan-300 hover:bg-cyan-900/50 transition-colors shadow-[0_0_12px_rgba(0,240,255,0.15)]"
            >
              <BarChart2 className="h-4 w-4" />
              <span>Switch to Native Candlestick Chart</span>
            </button>
          )}
        </div>
      ) : (
        <div
          className="tradingview-widget-container"
          ref={containerRef}
          style={{ height: `${height}px`, width: "100%" }}
        >
          <div
            className="tradingview-widget-container__widget"
            style={{ height: "100%", width: "100%" }}
          />
        </div>
      )}
    </div>
  );
}

export const TradingViewWidget = memo(TradingViewWidgetComponent);
