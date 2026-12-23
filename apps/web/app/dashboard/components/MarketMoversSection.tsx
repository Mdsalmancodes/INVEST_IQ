"use client";

import React, { useState } from "react";
import {
  TrendingUp,
  TrendingDown,
  Flame,
  BarChart2,
} from "lucide-react";
import type { StockData } from "./types";
import { VERIFIED_STOCKS } from "./types";
import { CompanyLogo } from "./CompanyLogo";

interface MarketMoverItem {
  symbol: string;
  name: string;
  price: number;
  change: number;
  changePct: number;
  volume: string;
  sector: string;
  branding?: StockData["branding"];
}

const GAINERS: MarketMoverItem[] = [
  {
    symbol: "HDFCBANK",
    name: "HDFC Bank Ltd",
    price: 788.25,
    change: 18.4,
    changePct: 2.39,
    volume: "18.2M",
    sector: "Banking",
    branding: VERIFIED_STOCKS.find((s) => s.symbol === "HDFCBANK")?.branding,
  },
  {
    symbol: "INFY",
    name: "Infosys Ltd",
    price: 1181.4,
    change: 14.0,
    changePct: 1.2,
    volume: "14.2M",
    sector: "IT Services",
    branding: VERIFIED_STOCKS.find((s) => s.symbol === "INFY")?.branding,
  },
  {
    symbol: "ICICIBANK",
    name: "ICICI Bank Ltd",
    price: 1571.0,
    change: 12.4,
    changePct: 0.8,
    volume: "16.5M",
    sector: "Banking",
    branding: VERIFIED_STOCKS.find((s) => s.symbol === "ICICIBANK")?.branding,
  },
  {
    symbol: "HINDUNILVR",
    name: "Hindustan Unilever Ltd",
    price: 1998.4,
    change: 16.4,
    changePct: 0.83,
    volume: "8.2M",
    sector: "FMCG",
    branding: VERIFIED_STOCKS.find((s) => s.symbol === "HINDUNILVR")?.branding,
  },
  {
    symbol: "RELIANCE",
    name: "Reliance Industries",
    price: 1320.0,
    change: 6.6,
    changePct: 0.5,
    volume: "24.8M",
    sector: "Conglomerate",
    branding: VERIFIED_STOCKS.find((s) => s.symbol === "RELIANCE")?.branding,
  },
];

const LOSERS: MarketMoverItem[] = [
  {
    symbol: "WIPRO",
    name: "Wipro Limited",
    price: 542.1,
    change: -11.9,
    changePct: -2.15,
    volume: "14.1M",
    sector: "Information Tech",
    branding: VERIFIED_STOCKS.find((s) => s.symbol === "WIPRO")?.branding,
  },
  {
    symbol: "TATAMOTORS",
    name: "Tata Motors Ltd",
    price: 815.0,
    change: -15.1,
    changePct: -1.82,
    volume: "22.4M",
    sector: "Automotive",
  },
  {
    symbol: "TCS",
    name: "Tata Consultancy Services",
    price: 2498.5,
    change: -4.5,
    changePct: -0.18,
    volume: "5.1M",
    sector: "Information Tech",
    branding: VERIFIED_STOCKS.find((s) => s.symbol === "TCS")?.branding,
  },
  {
    symbol: "ASIANPAINT",
    name: "Asian Paints Ltd",
    price: 2840.0,
    change: -28.0,
    changePct: -0.98,
    volume: "3.2M",
    sector: "Consumer Paints",
  },
  {
    symbol: "MARUTI",
    name: "Maruti Suzuki India",
    price: 11450.0,
    change: -85.0,
    changePct: -0.74,
    volume: "1.8M",
    sector: "Automotive",
  },
];

const MOST_ACTIVE: MarketMoverItem[] = [
  {
    symbol: "RELIANCE",
    name: "Reliance Industries",
    price: 1320.0,
    change: 6.6,
    changePct: 0.5,
    volume: "24.8M",
    sector: "Conglomerate",
    branding: VERIFIED_STOCKS.find((s) => s.symbol === "RELIANCE")?.branding,
  },
  {
    symbol: "HDFCBANK",
    name: "HDFC Bank Ltd",
    price: 788.25,
    change: 18.4,
    changePct: 2.39,
    volume: "18.2M",
    sector: "Banking",
    branding: VERIFIED_STOCKS.find((s) => s.symbol === "HDFCBANK")?.branding,
  },
  {
    symbol: "ICICIBANK",
    name: "ICICI Bank Ltd",
    price: 1571.0,
    change: 12.4,
    changePct: 0.8,
    volume: "16.5M",
    sector: "Banking",
    branding: VERIFIED_STOCKS.find((s) => s.symbol === "ICICIBANK")?.branding,
  },
  {
    symbol: "INFY",
    name: "Infosys Ltd",
    price: 1181.4,
    change: 14.0,
    changePct: 1.2,
    volume: "14.2M",
    sector: "IT Services",
    branding: VERIFIED_STOCKS.find((s) => s.symbol === "INFY")?.branding,
  },
  {
    symbol: "SBIN",
    name: "State Bank of India",
    price: 812.5,
    change: 3.6,
    changePct: 0.45,
    volume: "28.7M",
    sector: "Banking",
  },
];

interface MarketMoversSectionProps {
  stocks?: StockData[];
  onSelectStock?: (stock: StockData) => void;
}

export const MarketMoversSection: React.FC<MarketMoversSectionProps> = ({ stocks, onSelectStock }) => {
  const [tab, setTab] = useState<"gainers" | "losers" | "active">("gainers");
  const catalogStocks = stocks && stocks.length > 0 ? stocks : VERIFIED_STOCKS;

  const currentList = tab === "gainers" ? GAINERS : tab === "losers" ? LOSERS : MOST_ACTIVE;

  const handleClickItem = (item: MarketMoverItem) => {
    if (!onSelectStock) return;
    const matched = catalogStocks.find((s) => s.symbol === item.symbol);
    if (matched) {
      onSelectStock(matched);
    }
  };

  return (
    <div
      className="relative rounded-2xl border border-slate-200 dark:border-cyan-500/20 bg-white dark:bg-gradient-to-b dark:from-[#03111e]/90 dark:via-[#020b14]/95 dark:to-[#01080e]/95 p-6 backdrop-blur-2xl shadow-[0_4px_20px_-2px_rgba(15,23,42,0.06),0_1px_3px_rgba(15,23,42,0.04)] dark:shadow-[0_8px_32px_rgba(0,0,0,0.6),0_0_24px_rgba(0,240,255,0.06)] transition-all"
      data-testid="market-movers-section"
    >
      {/* Header and Tab Pills */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-100 dark:border-cyan-500/15">
        <div className="flex items-center gap-3">
          <div className="h-10 w-10 rounded-xl bg-cyan-50 dark:bg-cyan-500/10 border border-cyan-200 dark:border-cyan-500/30 flex items-center justify-center text-cyan-600 dark:text-cyan-400 shadow-sm dark:shadow-[0_0_15px_rgba(0,240,255,0.2)]">
            <Flame className="h-5 w-5" />
          </div>
          <div>
            <h3 className="text-base font-semibold tracking-tight text-slate-900 dark:text-white">
              Market Movers &amp; Momentum
            </h3>
            <p className="text-xs text-slate-500 dark:text-text-secondary mt-0.5">
              NSE reference snapshot — breadth, liquidity leaders &amp; momentum shifts
            </p>
          </div>
        </div>

        {/* Tab Controls */}
        <div className="flex items-center p-1 rounded-xl bg-slate-100 dark:bg-[#03121f]/90 border border-slate-200 dark:border-cyan-500/20 text-xs">
          <button
            type="button"
            onClick={() => setTab("gainers")}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg font-medium transition-all ${
              tab === "gainers"
                ? "bg-emerald-50 dark:bg-emerald-500/15 text-emerald-700 dark:text-emerald-400 border border-emerald-200 dark:border-emerald-500/30 shadow-sm"
                : "text-slate-600 dark:text-text-secondary hover:text-slate-900 dark:hover:text-white"
            }`}
          >
            <TrendingUp className="h-3.5 w-3.5" />
            <span>Gainers</span>
          </button>

          <button
            type="button"
            onClick={() => setTab("losers")}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg font-medium transition-all ${
              tab === "losers"
                ? "bg-rose-50 dark:bg-rose-500/15 text-rose-700 dark:text-rose-400 border border-rose-200 dark:border-rose-500/30 shadow-sm"
                : "text-slate-600 dark:text-text-secondary hover:text-slate-900 dark:hover:text-white"
            }`}
          >
            <TrendingDown className="h-3.5 w-3.5" />
            <span>Losers</span>
          </button>

          <button
            type="button"
            onClick={() => setTab("active")}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg font-medium transition-all ${
              tab === "active"
                ? "bg-cyan-50 dark:bg-cyan-500/15 text-cyan-800 dark:text-cyan-300 border border-cyan-200 dark:border-cyan-500/30 shadow-sm"
                : "text-slate-600 dark:text-text-secondary hover:text-slate-900 dark:hover:text-white"
            }`}
          >
            <BarChart2 className="h-3.5 w-3.5" />
            <span>Most Active</span>
          </button>
        </div>
      </div>

      {/* Table / List */}
      <div className="mt-4 space-y-2">
        {currentList.map((item, idx) => {
          const isPositive = item.change >= 0;
          return (
            <button
              key={item.symbol}
              type="button"
              onClick={() => handleClickItem(item)}
              className="w-full text-left flex items-center justify-between p-3 rounded-xl bg-slate-50 dark:bg-[#041422]/50 border border-slate-200 dark:border-cyan-500/10 hover:bg-slate-100 dark:hover:bg-[#051c30]/70 hover:border-slate-300 dark:hover:border-cyan-500/30 transition-all cursor-pointer"
            >
              <div className="flex items-center gap-3">
                <span className="font-mono text-xs text-slate-400 dark:text-text-secondary/60 w-4 text-center">
                  #{idx + 1}
                </span>
                <CompanyLogo
                  symbol={item.symbol}
                  name={item.name}
                  branding={item.branding}
                  logoUrl={catalogStocks.find((s) => s.symbol === item.symbol)?.logoUrl}
                  logoBg={catalogStocks.find((s) => s.symbol === item.symbol)?.logoBg}
                  logoPadding={catalogStocks.find((s) => s.symbol === item.symbol)?.logoPadding}
                  size="sm"
                />
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-bold text-xs text-slate-900 dark:text-white">{item.symbol}</span>
                    <span className="px-1.5 py-0.5 rounded text-[10px] font-mono bg-cyan-50 dark:bg-cyan-950/60 border border-cyan-200 dark:border-cyan-500/20 text-cyan-800 dark:text-cyan-300">
                      {item.sector}
                    </span>
                  </div>
                  <div className="text-[11px] text-slate-500 dark:text-text-secondary truncate max-w-[140px] sm:max-w-[200px]">
                    {item.name}
                  </div>
                </div>
              </div>

              <div className="flex items-center gap-4">
                <div className="text-right hidden sm:block">
                  <div className="text-[10px] font-mono uppercase text-slate-500 dark:text-text-secondary">Volume</div>
                  <div className="text-xs font-mono font-medium text-slate-800 dark:text-text-primary">{item.volume}</div>
                </div>

                <div className="text-right font-mono min-w-[85px]">
                  <div className="font-bold text-xs text-slate-900 dark:text-white">
                    ₹{item.price.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                  </div>
                  <div
                    className={`text-[11px] font-semibold flex items-center justify-end gap-0.5 ${
                      isPositive ? "text-emerald-600 dark:text-emerald-400" : "text-rose-600 dark:text-rose-400"
                    }`}
                  >
                    <span>{isPositive ? "▲ +" : "▼ "}</span>
                    <span>{item.changePct.toFixed(2)}%</span>
                  </div>
                </div>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
};
