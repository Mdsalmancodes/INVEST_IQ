"use client";

import { Search, Sparkles, Building2 } from "lucide-react";
import { useState } from "react";

import { CompanyLogo } from "../../../app/dashboard/components/CompanyLogo";
import { useInstrumentCatalog } from "../../market-data/hooks/useMarketData";

export const SUPPORTED_INDIAN_STOCKS = [
  { symbol: "RELIANCE.NS", name: "Reliance Industries Limited", exchange: "NSE", currency: "INR" },
  { symbol: "TCS.NS", name: "Tata Consultancy Services", exchange: "NSE", currency: "INR" },
  { symbol: "INFY.NS", name: "Infosys Limited", exchange: "NSE", currency: "INR" },
  { symbol: "HDFCBANK.NS", name: "HDFC Bank Limited", exchange: "NSE", currency: "INR" },
  { symbol: "ICICIBANK.NS", name: "ICICI Bank Limited", exchange: "NSE", currency: "INR" },
  { symbol: "WIPRO.NS", name: "Wipro Limited", exchange: "NSE", currency: "INR" },
];

export interface AIHeroSectionProps {
  activeSymbol: string;
  onSelectSymbol: (symbol: string) => void;
}

export function AIHeroSection({ activeSymbol, onSelectSymbol }: AIHeroSectionProps) {
  const [query, setQuery] = useState("");
  const [showDropdown, setShowDropdown] = useState(false);
  const { data: catalogData } = useInstrumentCatalog({ exchange: "NSE" });

  const allOptions =
    catalogData?.items && catalogData.items.length > 0
      ? catalogData.items.map((item) => ({
          symbol: item.symbol,
          name: item.name,
          exchange: item.exchange,
          currency: item.currency,
          isAiReady: item.is_ai_ready === true,
          logoUrl: item.logo_url ?? null,
          logoBg: item.logo_bg ?? null,
          logoPadding: item.logo_padding ?? null,
        }))
      : SUPPORTED_INDIAN_STOCKS.map((s) => ({
          ...s,
          isAiReady: false,
          logoUrl: null as string | null,
          logoBg: null as string | null,
          logoPadding: null as string | null,
        }));

  const chipEquities =
    catalogData?.items && catalogData.items.length > 0
      ? allOptions.filter((s) => s.isAiReady)
      : allOptions;

  const filtered = query.trim()
    ? allOptions.filter(
        (s) =>
          s.symbol.toLowerCase().includes(query.toLowerCase()) ||
          s.name.toLowerCase().includes(query.toLowerCase())
      )
    : [];

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const clean = query.trim().toUpperCase();
    if (clean) {
      onSelectSymbol(clean);
      setShowDropdown(false);
    }
  };

  return (
    <div className="relative overflow-hidden rounded-3xl border border-cyan-500/25 bg-gradient-to-br from-[#020B12] via-[#071824] to-[#0B2230] p-6 sm:p-8 backdrop-blur-2xl shadow-[0_12px_40px_rgba(0,0,0,0.8)]">
      {/* Subtle atmospheric cyan and emerald glow background */}
      <div className="pointer-events-none absolute -top-32 -right-32 h-96 w-96 rounded-full bg-cyan-500/15 blur-3xl" />
      <div className="pointer-events-none absolute -bottom-32 -left-32 h-96 w-96 rounded-full bg-emerald-500/10 blur-3xl" />

      <div className="relative z-10 max-w-4xl">
        {/* Top Badge */}
        <div className="inline-flex items-center gap-2 rounded-full border border-cyan-500/30 bg-cyan-950/50 px-3.5 py-1 text-xs font-mono font-bold text-[#00E5F0] mb-3 shadow-[0_0_12px_rgba(0,229,240,0.25)]">
          <Sparkles className="h-3.5 w-3.5 text-[#00E5F0]" />
          <span>AI-POWERED FINANCIAL INTELLIGENCE</span>
        </div>

        {/* Main Heading */}
        <h1 className="text-3xl sm:text-4xl lg:text-5xl font-black tracking-tight text-[#F3F8FC] drop-shadow-[0_2px_12px_rgba(0,0,0,0.6)]">
          AI-Powered Stock Intelligence
        </h1>

        {/* Subtitle */}
        <p className="mt-2.5 text-sm sm:text-base text-[#91AFC0] leading-relaxed max-w-3xl">
          Analyze market trends, forecasts, financial sentiment, and risk indicators in one place — explore machine learning forecasts, understand financial sentiment, and evaluate risk through one intelligent research platform.
        </p>

        {/* Stock Search Box */}
        <div className="relative mt-6 max-w-2xl">
          <form onSubmit={handleSearchSubmit} className="flex flex-col sm:flex-row gap-2.5">
            <div className="relative flex-1">
              <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 h-4 w-4 text-cyan-400" />
              <input
                type="text"
                aria-label="Stock symbol"
                value={query}
                onChange={(e) => {
                  setQuery(e.target.value);
                  setShowDropdown(true);
                }}
                onFocus={() => setShowDropdown(true)}
                placeholder="Search stocks — RELIANCE, TCS, INFY, HDFCBANK..."
                className="w-full rounded-xl border border-cyan-500/30 bg-[#020B12]/90 pl-10 pr-4 py-3 text-sm font-mono text-[#F3F8FC] placeholder:text-[#91AFC0]/60 focus:border-[#00E5F0] focus:outline-none focus:ring-2 focus:ring-[#00E5F0]/25 transition-all shadow-inner"
              />
            </div>

            <button
              type="submit"
              className="rounded-xl bg-[#00E5F0] px-6 py-3 text-sm font-mono font-bold text-black hover:bg-[#00DFA2] focus:outline-none focus:ring-2 focus:ring-[#00E5F0]/50 shadow-[0_0_20px_rgba(0,229,240,0.4)] transition-all flex items-center justify-center gap-1.5 shrink-0"
            >
              <span>Analyze Stock</span>
            </button>
          </form>

          {/* Autocomplete Dropdown */}
          {showDropdown && filtered.length > 0 && (
            <div className="absolute z-30 mt-2 w-full rounded-xl border border-cyan-500/30 bg-[#071824] p-1.5 shadow-[0_12px_32px_rgba(0,0,0,0.9)] max-h-64 overflow-y-auto">
              {filtered.map((stock) => (
                <button
                  key={stock.symbol}
                  type="button"
                  onClick={() => {
                    onSelectSymbol(stock.symbol);
                    setQuery("");
                    setShowDropdown(false);
                  }}
                  className="flex w-full items-center justify-between rounded-lg px-3.5 py-2.5 text-left text-sm hover:bg-cyan-950/60 transition-colors"
                >
                  <div className="flex items-center gap-2.5 min-w-0">
                    <CompanyLogo
                      symbol={stock.symbol}
                      name={stock.name}
                      logoUrl={stock.logoUrl}
                      logoBg={stock.logoBg}
                      logoPadding={stock.logoPadding}
                      size="sm"
                    />
                    <div className="truncate">
                      <span className="font-mono font-bold text-cyan-300">{stock.symbol}</span>
                      <span className="ml-2.5 text-xs text-[#91AFC0]">{stock.name}</span>
                    </div>
                  </div>
                  <div className="flex items-center gap-1.5">
                    {stock.isAiReady && (
                      <span className="text-[9px] font-mono rounded bg-emerald-950/60 px-1.5 py-0.5 text-emerald-400 border border-emerald-500/30">
                        AI READY
                      </span>
                    )}
                    <span className="text-[10px] font-mono rounded bg-[#020B12] px-2 py-0.5 text-cyan-400 border border-cyan-500/20">
                      {stock.exchange} · {stock.currency}
                    </span>
                  </div>
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Attractive Supported Stock Selector Chips */}
        <div className="mt-5 flex flex-wrap items-center gap-2">
          <span className="text-xs font-mono font-semibold text-[#91AFC0] flex items-center gap-1.5 mr-1">
            <Building2 className="h-3.5 w-3.5 text-cyan-400" />
            Supported Equities:
          </span>
          {chipEquities.map((stock) => {
            const isSelected = activeSymbol === stock.symbol;
            return (
              <button
                key={stock.symbol}
                type="button"
                onClick={() => onSelectSymbol(stock.symbol)}
                className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-mono font-medium transition-all ${
                  isSelected
                    ? "bg-cyan-500/20 text-[#00E5F0] font-bold border border-cyan-500/50 shadow-[0_0_12px_rgba(0,229,240,0.3)]"
                    : "bg-[#071824]/80 border border-cyan-500/20 text-[#91AFC0] hover:text-[#F3F8FC] hover:border-cyan-500/40 hover:bg-cyan-950/30"
                }`}
              >
                <CompanyLogo
                  symbol={stock.symbol}
                  name={stock.name}
                  logoUrl={stock.logoUrl}
                  logoBg={stock.logoBg}
                  logoPadding={stock.logoPadding}
                  size="sm"
                  className="!h-5 !w-5 !rounded-md"
                />
                <span>{stock.symbol.split(".")[0]}</span>
                <span
                  className={`text-[10px] ${
                    isSelected ? "text-cyan-300" : "text-[#91AFC0]/60"
                  }`}
                >
                  {stock.exchange}
                </span>
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
}
