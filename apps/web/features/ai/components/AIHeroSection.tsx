"use client";

import { Card } from "@investiq/ui";
import { Search, Sparkles, Building2, TrendingUp } from "lucide-react";
import { useState } from "react";
import { MagneticButton } from "../../dashboard-shell/components/MagneticButton";

export const SUPPORTED_INDIAN_STOCKS = [
  { symbol: "RELIANCE.NS", name: "Reliance Industries Limited", exchange: "NSE", currency: "INR" },
  { symbol: "TCS.NS", name: "Tata Consultancy Services", exchange: "NSE", currency: "INR" },
  { symbol: "INFY.NS", name: "Infosys Limited", exchange: "NSE", currency: "INR" },
  { symbol: "HDFCBANK.NS", name: "HDFC Bank Limited", exchange: "NSE", currency: "INR" },
  { symbol: "ICICIBANK.NS", name: "ICICI Bank Limited", exchange: "NSE", currency: "INR" },
  { symbol: "AAPL", name: "Apple Inc.", exchange: "NASDAQ", currency: "USD" },
  { symbol: "NVDA", name: "NVIDIA Corporation", exchange: "NASDAQ", currency: "USD" },
  { symbol: "MSFT", name: "Microsoft Corporation", exchange: "NASDAQ", currency: "USD" },
];

export interface AIHeroSectionProps {
  activeSymbol: string;
  onSelectSymbol: (symbol: string) => void;
}

export function AIHeroSection({ activeSymbol, onSelectSymbol }: AIHeroSectionProps) {
  const [query, setQuery] = useState("");
  const [showDropdown, setShowDropdown] = useState(false);

  const filtered = query.trim()
    ? SUPPORTED_INDIAN_STOCKS.filter(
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
    <div className="flex flex-col gap-5">
      {/* Hero Header */}
      <div className="relative overflow-hidden rounded-3xl border border-primary-100/60 bg-gradient-to-br from-surface via-primary-50/30 to-purple-50/20 p-6 sm:p-8 shadow-sm">
        <div className="max-w-3xl">
          <div className="inline-flex items-center gap-2 rounded-full border border-primary-200/50 bg-primary-50/80 px-3 py-1 text-xs font-medium text-primary mb-3">
            <Sparkles className="h-3.5 w-3.5" />
            <span>Hybrid Machine Learning & Financial Sentiment Decision Support</span>
          </div>

          <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-text-primary">
            AI-Powered Stock Intelligence
          </h1>

          <p className="mt-2 text-sm sm:text-base text-text-secondary leading-relaxed">
            Analyze market trends, forecasts, financial sentiment, and risk indicators in one place.
          </p>

          {/* Search Box */}
          <div className="relative mt-6 max-w-xl">
            <form onSubmit={handleSearchSubmit} className="flex gap-2">
              <div className="relative flex-1">
                <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 h-4 w-4 text-text-tertiary" />
                <input
                  type="text"
                  aria-label="Stock symbol"
                  value={query}
                  onChange={(e) => {
                    setQuery(e.target.value);
                    setShowDropdown(true);
                  }}
                  onFocus={() => setShowDropdown(true)}
                  placeholder="Search supported stock (e.g. RELIANCE, TCS, INFY, AAPL)..."
                  className="w-full rounded-xl border border-primary-200 bg-surface pl-10 pr-4 py-2.5 text-sm text-text-primary placeholder:text-text-tertiary focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all"
                />
              </div>

              <MagneticButton type="submit">
                <span>Analyze Stock</span>
              </MagneticButton>
            </form>

            {/* Autocomplete Dropdown */}
            {showDropdown && filtered.length > 0 && (
              <div className="absolute z-20 mt-1.5 w-full rounded-xl border border-primary-100 bg-surface p-1 shadow-lg max-h-60 overflow-y-auto">
                {filtered.map((stock) => (
                  <button
                    key={stock.symbol}
                    type="button"
                    onClick={() => {
                      onSelectSymbol(stock.symbol);
                      setQuery("");
                      setShowDropdown(false);
                    }}
                    className="flex w-full items-center justify-between rounded-lg px-3 py-2 text-left text-sm hover:bg-primary-50 transition-colors"
                  >
                    <div>
                      <span className="font-bold text-text-primary">{stock.symbol}</span>
                      <span className="ml-2 text-xs text-text-secondary">{stock.name}</span>
                    </div>
                    <span className="text-[10px] font-mono rounded bg-primary-100/50 px-2 py-0.5 text-text-secondary">
                      {stock.exchange} · {stock.currency}
                    </span>
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Quick Select Buttons */}
          <div className="mt-5 flex flex-wrap items-center gap-2">
            <span className="text-xs font-medium text-text-secondary flex items-center gap-1">
              <Building2 className="h-3.5 w-3.5" />
              Indian Equities:
            </span>
            {SUPPORTED_INDIAN_STOCKS.slice(0, 5).map((stock) => {
              const isSelected = activeSymbol === stock.symbol;
              return (
                <button
                  key={stock.symbol}
                  type="button"
                  onClick={() => onSelectSymbol(stock.symbol)}
                  className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-mono font-medium transition-all ${
                    isSelected
                      ? "bg-primary text-surface font-semibold shadow-sm"
                      : "bg-surface border border-primary-100 text-text-secondary hover:text-text-primary hover:border-primary-300"
                  }`}
                >
                  <span>{stock.symbol.split(".")[0]}</span>
                  <span className={`text-[10px] ${isSelected ? "text-primary-100" : "text-text-tertiary"}`}>
                    NSE
                  </span>
                </button>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
