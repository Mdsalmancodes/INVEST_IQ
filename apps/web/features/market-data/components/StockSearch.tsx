"use client";

import { Card } from "@investiq/ui";
import { useEffect, useRef, useState } from "react";
import { Loader2, Search, Sparkles } from "lucide-react";

import { CompanyLogo } from "../../../app/dashboard/components/CompanyLogo";
import { useInstrumentCatalog, useInstrumentSearch } from "../hooks/useMarketData";

export interface StockSearchProps {
  onSelect: (symbolOrInstrument: string | { symbol?: string; [key: string]: unknown }) => void;
}

const FALLBACK_POPULAR_SUGGESTIONS: Array<{
  symbol: string;
  name: string;
  exchange: string;
  isAiReady: boolean;
}> = [
  { symbol: "RELIANCE.NS", name: "Reliance Industries Limited", exchange: "NSE", isAiReady: false },
  { symbol: "TCS.NS", name: "Tata Consultancy Services Limited", exchange: "NSE", isAiReady: false },
  { symbol: "HDFCBANK.NS", name: "HDFC Bank Limited", exchange: "NSE", isAiReady: false },
  { symbol: "INFY.NS", name: "Infosys Limited", exchange: "NSE", isAiReady: false },
  { symbol: "ICICIBANK.NS", name: "ICICI Bank Limited", exchange: "NSE", isAiReady: false },
  { symbol: "WIPRO.NS", name: "Wipro Limited", exchange: "NSE", isAiReady: false },
  { symbol: "SBIN.NS", name: "State Bank of India", exchange: "NSE", isAiReady: false },
  { symbol: "LT.NS", name: "Larsen & Toubro Limited", exchange: "NSE", isAiReady: false },
  { symbol: "HINDUNILVR.NS", name: "Hindustan Unilever Limited", exchange: "NSE", isAiReady: false },
];

/**
 * StockSearch — debounced scalable stock search supporting US & Indian markets,
 * provider-backed symbol discovery, popular picks, and AI capability tagging.
 */
export function StockSearch({ onSelect }: StockSearchProps) {
  const [inputValue, setInputValue] = useState("");
  const [debouncedQuery, setDebouncedQuery] = useState("");
  const [isFocused, setIsFocused] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    const timer = setTimeout(() => setDebouncedQuery(inputValue), 300);
    return () => clearTimeout(timer);
  }, [inputValue]);

  // Global Ctrl+K / Cmd+K listener
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        inputRef.current?.focus();
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, []);

  const { data, isLoading, isError } = useInstrumentSearch(debouncedQuery);
  const { data: catalogData } = useInstrumentCatalog({ exchange: "NSE" });

  const popularSuggestions =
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
      : FALLBACK_POPULAR_SUGGESTIONS.map((s) => ({
          ...s,
          currency: s.symbol.endsWith(".NS") || s.symbol.endsWith(".BO") ? "INR" : "USD",
          logoUrl: null,
          logoBg: null,
          logoPadding: null,
        }));

  const instrumentsToShow =
    debouncedQuery.length > 0
      ? (Array.isArray(data) ? data : data?.items ?? [])
      : [];

  const showDropdown = debouncedQuery.length > 0 || (isFocused && inputValue.length === 0);

  return (
    <div className="relative w-full max-w-md">
      <label htmlFor="stock-search" className="sr-only">
        Search for a stock
      </label>
      <div className="relative flex items-center">
        <input
          ref={inputRef}
          id="stock-search"
          aria-label="Search for a stock"
          type="text"
          placeholder="Search by symbol or name (e.g. RELIANCE.NS, TCS.NS, HINDUNILVR.NS)"
          value={inputValue}
          onFocus={() => setIsFocused(true)}
          onBlur={() => setTimeout(() => setIsFocused(false), 200)}
          onChange={(e) => setInputValue(e.target.value)}
          className="h-11 w-full rounded-lg border border-cyan-500/30 bg-[#061521] px-4 pr-16 text-sm text-text-primary placeholder:text-text-secondary/60 focus:border-cyan-400 focus:outline-none focus:ring-1 focus:ring-cyan-400 transition-all shadow-[0_0_15px_rgba(0,240,255,0.06)]"
        />
        <div className="absolute right-3 flex items-center gap-1.5 pointer-events-none text-text-secondary/50">
          {isLoading ? (
            <Loader2 className="h-4 w-4 animate-spin text-cyan-400" />
          ) : (
            <kbd className="hidden sm:inline-flex items-center gap-0.5 rounded border border-cyan-500/20 bg-cyan-950/40 px-1.5 py-0.5 text-[10px] font-mono text-cyan-300">
              Ctrl+K
            </kbd>
          )}
        </div>
      </div>

      {showDropdown && (
        <Card className="absolute z-20 mt-1.5 w-full overflow-hidden rounded-xl border border-cyan-500/30 bg-[#04101A]/95 p-0 backdrop-blur-xl shadow-[0_12px_32px_rgba(0,0,0,0.8)]">
          {debouncedQuery.length > 0 ? (
            <>
              {isLoading && (
                <div className="flex items-center gap-2 p-3.5 text-xs text-text-secondary">
                  <Loader2 className="h-4 w-4 animate-spin text-cyan-400" />
                  <span>Searching global markets…</span>
                </div>
              )}

              {isError && (
                <p role="alert" className="p-3.5 text-xs text-red-400">Search failed. Check network connection.</p>
              )}

              {!isLoading && instrumentsToShow.length === 0 && (
                <div className="p-4 text-center">
                  <p className="text-xs text-text-secondary">No matching instruments found.</p>
                  <p className="mt-1 text-[11px] text-text-secondary/60">
                    Try entering symbols like MSFT, NVDA, TSLA or RELIANCE.NS
                  </p>
                </div>
              )}

              {instrumentsToShow.length > 0 && (
                <div>
                  <div className="border-b border-cyan-500/10 px-3 py-1.5 text-[10px] font-mono uppercase tracking-wider text-text-secondary/70">
                    Search Results ({instrumentsToShow.length})
                  </div>
                  <ul className="max-h-64 overflow-y-auto divide-y divide-cyan-500/10">
                    {instrumentsToShow.map((instrument) => (
                      <li key={instrument.symbol}>
                        <button
                          type="button"
                          onClick={() => {
                            onSelect(instrument.symbol);
                            setInputValue("");
                            setDebouncedQuery("");
                            setIsFocused(false);
                          }}
                          className="flex w-full items-center justify-between px-3.5 py-2.5 hover:bg-cyan-500/10 transition-colors text-left group"
                        >
                          <div className="flex items-center gap-2.5 min-w-0">
                            <CompanyLogo
                              symbol={instrument.symbol}
                              name={instrument.name}
                              logoUrl={instrument.logo_url}
                              logoBg={instrument.logo_bg}
                              logoPadding={instrument.logo_padding}
                              size="sm"
                            />
                            <div className="truncate">
                              <div className="flex items-center gap-1.5">
                                <span className="font-semibold text-cyan-300 group-hover:text-cyan-200">
                                  {instrument.symbol}
                                </span>
                                <span className="rounded bg-cyan-950/60 px-1.5 py-0.2 text-[9px] font-mono text-cyan-400 border border-cyan-500/20">
                                  {instrument.exchange}
                                </span>
                                {instrument.is_ai_ready === true && (
                                  <span className="rounded bg-emerald-950/60 px-1 py-0.2 text-[8px] font-mono text-emerald-400 border border-emerald-500/30">
                                    AI READY
                                  </span>
                                )}
                              </div>
                              <span className="text-[11px] text-text-secondary truncate block">
                                {instrument.name}
                              </span>
                            </div>
                          </div>
                          <span className="text-[10px] font-mono text-text-secondary/60 flex-shrink-0 ml-2">
                            {instrument.currency || "USD"}
                          </span>
                        </button>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </>
          ) : (
            <div>
              <div className="flex items-center justify-between border-b border-cyan-500/10 px-3 py-1.5 text-[10px] font-mono uppercase tracking-wider text-text-secondary/70">
                <span className="flex items-center gap-1">
                  <Sparkles className="h-3 w-3 text-cyan-400" /> Popular Stocks
                </span>
                <span>NSE Equities</span>
              </div>
              <ul className="max-h-64 overflow-y-auto divide-y divide-cyan-500/10">
                {popularSuggestions.map((stock) => (
                  <li key={stock.symbol}>
                    <button
                      type="button"
                      onMouseDown={(e) => {
                        // onMouseDown fires before onBlur
                        e.preventDefault();
                        onSelect(stock.symbol);
                        setInputValue("");
                        setDebouncedQuery("");
                        setIsFocused(false);
                      }}
                      className="flex w-full items-center justify-between px-3.5 py-2 hover:bg-cyan-500/10 transition-colors text-left group"
                    >
                      <div className="flex items-center gap-2 min-w-0">
                        <CompanyLogo
                          symbol={stock.symbol}
                          name={stock.name}
                          logoUrl={stock.logoUrl}
                          logoBg={stock.logoBg}
                          logoPadding={stock.logoPadding}
                          size="sm"
                        />
                        <span className="font-medium text-xs text-cyan-300 group-hover:text-cyan-200">
                          {stock.symbol}
                        </span>
                        <span className="text-[10px] text-text-secondary truncate max-w-[150px]">
                          {stock.name}
                        </span>
                      </div>
                      <div className="flex items-center gap-1.5">
                        {stock.isAiReady && (
                          <span className="rounded bg-emerald-950/60 px-1 py-0.2 text-[8px] font-mono text-emerald-400 border border-emerald-500/30">
                            AI READY
                          </span>
                        )}
                        <span className="rounded bg-cyan-950/60 px-1.5 py-0.2 text-[9px] font-mono text-cyan-400 border border-cyan-500/20">
                          {stock.exchange} · {stock.currency}
                        </span>
                      </div>
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </Card>
      )}
    </div>
  );
}