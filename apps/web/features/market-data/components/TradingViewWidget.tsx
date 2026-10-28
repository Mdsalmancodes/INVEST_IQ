"use client";

import React, { memo, useEffect, useRef } from "react";

interface TradingViewWidgetProps {
  symbol: string;
  height?: number;
  className?: string;
}

/**
 * TradingViewWidget — embeds the full TradingView Advanced Chart widget
 * for in-depth technical analysis, indicators, and tools.
 */
function TradingViewWidgetComponent({ symbol, height = 500, className = "" }: TradingViewWidgetProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);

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
    if (!containerRef.current) return;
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
    containerRef.current.appendChild(script);

    return () => {
      if (containerRef.current) {
        containerRef.current.innerHTML = "";
      }
    };
  }, [tvSymbol, height]);

  return (
    <div className={`w-full overflow-hidden rounded-xl border border-cyan-500/25 bg-[#030C16] ${className}`}>
      <div className="tradingview-widget-container" ref={containerRef} style={{ height: `${height}px`, width: "100%" }}>
        <div className="tradingview-widget-container__widget" style={{ height: "100%", width: "100%" }} />
      </div>
    </div>
  );
}

export const TradingViewWidget = memo(TradingViewWidgetComponent);
