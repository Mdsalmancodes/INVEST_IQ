"use client";

import React, { useState, useCallback, useMemo } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { useInstrumentCatalog } from "../../features/market-data/hooks/useMarketData";
import {
  DashboardHeader,
  MarketOverviewBar,
  InteractiveTerminalChart,
  AiIntelligenceSnapshot,
  PortfolioIntelligenceSnapshot,
  WatchlistPreviewSection,
  MarketMoversSection,
  AlertsAndActivitySection,
  FinancialIntelligenceFooter,
  VERIFIED_STOCKS,
  mergeCatalogStocks,
  type StockData,
} from "./components";

export default function DashboardPage() {
  const queryClient = useQueryClient();
  const { data: catalogData } = useInstrumentCatalog({
    ai_ready_only: true,
    exchange: "NSE",
  });
  const availableStocks = useMemo(
    () => mergeCatalogStocks(catalogData?.items),
    [catalogData?.items]
  );
  const [activeStock, setActiveStock] = useState<StockData>(
    () => VERIFIED_STOCKS[0] as StockData
  );
  const resolvedActiveStock = useMemo(() => {
    const matched = availableStocks.find(
      (s) =>
        s.canonicalSymbol.toUpperCase() === activeStock.canonicalSymbol.toUpperCase() ||
        s.symbol.toUpperCase() === activeStock.symbol.toUpperCase()
    );
    return matched ?? activeStock;
  }, [availableStocks, activeStock]);
  const [isRefreshing, setIsRefreshing] = useState(false);

  const handleRefreshAll = useCallback(async () => {
    setIsRefreshing(true);
    try {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["market-data"] }),
        queryClient.invalidateQueries({ queryKey: ["portfolios"] }),
        queryClient.invalidateQueries({ queryKey: ["watchlists"] }),
        queryClient.invalidateQueries({ queryKey: ["alerts"] }),
        queryClient.invalidateQueries({ queryKey: ["notifications"] }),
        queryClient.invalidateQueries({ queryKey: ["ai"] }),
      ]);
    } finally {
      setTimeout(() => {
        setIsRefreshing(false);
      }, 600);
    }
  }, [queryClient]);

  const handleSelectStock = useCallback((stock: StockData) => {
    setActiveStock(stock);
  }, []);

  return (
    <div
      className="relative min-h-screen bg-slate-50 dark:bg-[#02070D] text-slate-900 dark:text-text-primary selection:bg-cyan-500/30 selection:text-cyan-800 dark:selection:text-cyan-200 overflow-x-hidden transition-colors"
      data-testid="invest-iq-dashboard"
    >
      {/* --- FINANCIAL INTELLIGENCE ATMOSPHERE --- */}
      {/* 1. Layered Ambient Mesh Orbs */}
      <div className="pointer-events-none fixed inset-0 z-0 overflow-hidden">
        {/* Top-Left Ambient Cyan Bloom */}
        <div className="absolute -top-32 -left-32 h-[550px] w-[550px] rounded-full bg-cyan-500/10 blur-[140px] opacity-30 dark:opacity-70" />
        {/* Top-Right Emerald Session Glow */}
        <div className="absolute top-10 -right-24 h-[500px] w-[500px] rounded-full bg-emerald-500/08 blur-[130px] opacity-25 dark:opacity-60" />
        {/* Center Ultramarine Depth Layer */}
        <div className="absolute top-1/3 left-1/4 h-[650px] w-[650px] rounded-full bg-cyan-600/05 dark:bg-[#004C8F]/08 blur-[160px] opacity-20 dark:opacity-50" />
        {/* Bottom Subtle Indigo Accent */}
        <div className="absolute bottom-10 right-1/4 h-[500px] w-[500px] rounded-full bg-indigo-500/06 blur-[140px] opacity-15 dark:opacity-40" />

        {/* 2. Micro Financial Horizon Grid Texture */}
        <div
          className="absolute inset-0 opacity-[0.025] dark:opacity-[0.035]"
          style={{
            backgroundImage: `linear-gradient(to right, rgba(0, 240, 255, 0.4) 1px, transparent 1px),
                              linear-gradient(to bottom, rgba(0, 240, 255, 0.4) 1px, transparent 1px)`,
            backgroundSize: "48px 48px",
          }}
        />

        {/* 3. Subtle Vignette Depth Gradient */}
        <div className="absolute inset-0 bg-gradient-to-b from-transparent via-slate-100/30 dark:via-[#02070D]/40 to-slate-50/90 dark:to-[#02070D]/95" />
      </div>

      {/* --- DASHBOARD CONTENT HIERARCHY --- */}
      <div className="relative z-10 mx-auto max-w-7xl px-4 sm:px-6 py-6 space-y-7">
        {/* 1. Header Bar: Identity, Telemetry, Dual Clock & Quick Links */}
        <section aria-label="Financial Intelligence Header">
          <DashboardHeader onRefreshAll={handleRefreshAll} isRefreshing={isRefreshing} />
        </section>

        {/* 2. Market Pulse: 4 Benchmark Indices with Sparklines & Ranges */}
        <section aria-label="Market Pulse Overview">
          <MarketOverviewBar />
        </section>

        {/* 3. Primary Market Intelligence Workspace: Chart + AI Intelligence Card */}
        <section
          aria-label="Market Intelligence Workspace"
          className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-start"
        >
          {/* Left Column (8 cols): Centerpiece Interactive Terminal Chart */}
          <div className="xl:col-span-8 w-full">
            <InteractiveTerminalChart
              activeStock={resolvedActiveStock}
              stocks={availableStocks}
              onSelectStock={handleSelectStock}
            />
          </div>

          {/* Right Column (4 cols): AI Decision Engine Snapshot */}
          <div className="xl:col-span-4 w-full">
            <AiIntelligenceSnapshot activeStock={resolvedActiveStock} />
          </div>
        </section>

        {/* 4. Portfolio Allocation & Multi-Asset Wealth Analytics */}
        <section aria-label="Portfolio Intelligence Snapshot">
          <PortfolioIntelligenceSnapshot stocks={availableStocks} />
        </section>

        {/* 5. Institutional Watchlist & Real-Time Market Movers Grid */}
        <section
          aria-label="Watchlist and Market Breadth Workspace"
          className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start"
        >
          {/* Left: Custom Institutional Watchlist (5 cols) */}
          <div className="lg:col-span-5 w-full">
            <WatchlistPreviewSection
              activeSymbol={resolvedActiveStock.symbol}
              stocks={availableStocks}
              onSelectStock={handleSelectStock}
            />
          </div>

          {/* Right: NSE Market Movers, Gainers & Volume Leaders (7 cols) */}
          <div className="lg:col-span-7 w-full">
            <MarketMoversSection
              stocks={availableStocks}
              onSelectStock={handleSelectStock}
            />
          </div>
        </section>

        {/* 6. Active Execution Alerts & Notification Stream */}
        <section aria-label="Alerts and Telemetry Stream">
          <AlertsAndActivitySection stocks={availableStocks} />
        </section>

        {/* 7. Quantitative Disclaimers & Institutional System Footer */}
        <FinancialIntelligenceFooter />
      </div>
    </div>
  );
}
