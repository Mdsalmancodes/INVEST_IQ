"use client";

import Image from "next/image";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  TrendingUp,
  TrendingDown,
  Activity,
  ArrowRight,
  Radio,
  Flame,
} from "lucide-react";

import { StockSearch } from "../../features/market-data/components/StockSearch";
import {
  useCurrentPrice,
  useInstrumentCatalog,
  useMarketStatus,
} from "../../features/market-data/hooks/useMarketData";
import { ThemeToggle } from "../../features/theme";
import { APP_TERMINAL_LABEL } from "../../lib/app-version";
import { formatCurrency } from "../../lib/currency";
import {
  VERIFIED_INDICES,
  mergeCatalogStocks,
  type StockData,
} from "../dashboard/components/types";
import { CompanyLogo } from "../dashboard/components/CompanyLogo";

function MarketStockCard({
  stock,
  onClick,
}: {
  stock: StockData;
  onClick: () => void;
}) {
  const canonical = stock.canonicalSymbol || `${stock.symbol}.NS`;
  const { data: live } = useCurrentPrice(canonical);
  const livePrice = live?.price ? parseFloat(live.price) : NaN;
  const hasLive = Number.isFinite(livePrice) && livePrice > 0;
  const isStaleFallback = hasLive && live?.is_stale_fallback === true;
  const price = hasLive ? livePrice : stock.price;
  const hasDisplayPrice = hasLive || stock.price > 0;
  const change = hasLive && live?.daily_change ? parseFloat(live.daily_change) : stock.change;
  const changePct =
    hasLive && live?.daily_change_pct ? parseFloat(live.daily_change_pct) : stock.changePct;
  const hasDelta = hasLive || stock.change !== 0 || stock.volume !== "—";
  const isPos = change >= 0;
  const quoteDateLabel = live?.timestamp
    ? new Date(live.timestamp).toLocaleDateString("en-IN", {
        day: "2-digit",
        month: "short",
      })
    : null;

  return (
    <button
      type="button"
      onClick={onClick}
      className="group rounded-2xl border border-slate-200/90 dark:border-cyan-500/20 bg-white dark:bg-[#071824]/90 p-4 text-left shadow-sm backdrop-blur-xl transition-all hover:border-cyan-500/50 hover:shadow-md cursor-pointer"
    >
      <div className="flex items-center justify-between mb-2">
        <CompanyLogo
          symbol={stock.symbol}
          name={stock.name}
          branding={stock.branding}
          logoUrl={stock.logoUrl}
          logoBg={stock.logoBg}
          logoPadding={stock.logoPadding}
          size="sm"
        />
        <div className="flex items-center gap-1.5">
          {stock.isAiReady === true && (
            <span className="rounded bg-emerald-50 dark:bg-emerald-950/60 px-1.5 py-0.5 text-[9px] font-mono font-bold text-emerald-700 dark:text-emerald-400 border border-emerald-200 dark:border-emerald-500/30">
              AI READY
            </span>
          )}
          <span className="rounded px-1.5 py-0.5 text-[10px] font-mono bg-cyan-50 dark:bg-cyan-950/60 border border-cyan-200 dark:border-cyan-500/20 text-cyan-800 dark:text-cyan-300">
            {stock.exchange} · {stock.currency}
          </span>
        </div>
      </div>
      <div className="font-bold text-sm text-text-primary group-hover:text-primary transition-colors">
        {stock.symbol}
      </div>
      <div className="text-[11px] text-text-secondary truncate mt-0.5">{stock.name}</div>
      <div className="mt-3 text-lg font-black font-mono text-text-primary">
        {hasDisplayPrice ? formatCurrency(price, stock.currency || stock.canonicalSymbol) : "—"}
      </div>
      <div
        className={`flex items-center text-xs font-mono font-bold mt-0.5 ${
          !hasDelta
            ? "text-text-secondary"
            : isPos
            ? "text-emerald-600 dark:text-emerald-400"
            : "text-rose-600 dark:text-rose-400"
        }`}
      >
        <span>
          {!hasDelta
            ? "Awaiting live quote"
            : `${isPos ? "+" : ""}${change.toFixed(2)} (${isPos ? "+" : ""}${changePct.toFixed(2)}%)`}
        </span>
      </div>
      <div className="mt-2 flex items-center justify-between text-[10px] font-mono text-text-secondary">
        <span>
          {isStaleFallback
            ? `Last Close${quoteDateLabel ? ` · ${quoteDateLabel}` : ""}`
            : hasLive
            ? `Latest Price${quoteDateLabel ? ` · ${quoteDateLabel}` : ""}`
            : "Reference Snapshot"}
        </span>
        <span className="inline-flex items-center gap-1 text-cyan-600 dark:text-cyan-400 font-semibold group-hover:underline">
          <span>Inspect</span>
          <ArrowRight className="h-3 w-3 transition-transform group-hover:translate-x-1" />
        </span>
      </div>
    </button>
  );
}

export default function MarketsPage() {
  const router = useRouter();
  const { data: marketStatus } = useMarketStatus();
  const { data: catalogData } = useInstrumentCatalog({
    ai_ready_only: true,
    exchange: "NSE",
  });
  const displayStocks = mergeCatalogStocks(catalogData?.items);

  return (
    <div className="min-h-screen bg-background cyber-grid">
      {/* Navigation Header */}
      <header className="sticky top-0 z-40 backdrop-blur-2xl bg-white/85 dark:bg-[#02070D]/85 border-b border-slate-200/80 dark:border-cyan-500/20 shadow-sm transition-colors">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 sm:px-6 py-3">
          <Link href="/dashboard" className="flex items-center gap-3 group">
            <div className="relative h-10 w-10 rounded-xl overflow-hidden border border-slate-200 dark:border-cyan-500/30 bg-slate-50 dark:bg-[#061521]/90 p-1 shadow-sm transition-all">
              <Image
                src="/invest-iq-logo.png"
                alt="INVEST IQ"
                width={36}
                height={36}
                className="object-contain"
                priority
              />
            </div>
            <div className="flex flex-col">
              <span className="text-base font-bold tracking-wider text-text-primary">
                INVEST <span className="text-primary font-black">IQ</span>
              </span>
              <span className="text-[10px] font-mono tracking-widest text-text-secondary/70 uppercase">
                {APP_TERMINAL_LABEL}
              </span>
            </div>
          </Link>

          <nav className="flex items-center gap-2 sm:gap-4">
            <Link
              href="/dashboard"
              className="text-xs font-medium text-slate-600 dark:text-text-secondary hover:text-cyan-500 transition-colors"
            >
              Dashboard
            </Link>
            <Link
              href="/markets"
              className="text-xs font-semibold text-cyan-600 dark:text-cyan-400 border-b border-cyan-500 pb-0.5"
            >
              Markets
            </Link>
            <Link
              href="/dashboard/ai"
              className="text-xs font-medium text-slate-600 dark:text-text-secondary hover:text-cyan-500 transition-colors"
            >
              AI Insights
            </Link>
            <ThemeToggle size="sm" />
            <Link
              href="/dashboard"
              className="ml-2 rounded-lg border border-cyan-500/40 bg-cyan-500/10 px-3 py-1.5 text-xs font-semibold text-cyan-700 dark:text-cyan-300 hover:bg-cyan-500/20 transition-all"
            >
              Open Terminal
            </Link>
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="mx-auto max-w-7xl px-4 sm:px-6 py-8 space-y-8">
        {/* Hero Section */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200/80 dark:border-cyan-500/15 pb-6">
          <div>
            <div className="flex items-center gap-2">
              <span className="font-mono text-xs font-semibold uppercase tracking-widest text-cyan-600 dark:text-cyan-400">
                EXCHANGE INTELLIGENCE
              </span>
              <span className="flex items-center gap-1 text-[11px] font-mono px-2 py-0.5 rounded-full border border-emerald-500/30 bg-emerald-950/20 text-emerald-600 dark:text-emerald-400">
                <Radio className="h-2.5 w-2.5 animate-pulse" />
                <span>{marketStatus?.is_open ? "NSE OPEN" : "NSE CLOSED"}</span>
              </span>
            </div>
            <h1 className="mt-1 text-2xl sm:text-3xl font-black text-text-primary tracking-tight">
              Equity Markets &amp; Indices
            </h1>
            <p className="mt-1 text-xs sm:text-sm text-text-secondary">
              Delayed/quoted market benchmarks, interactive OHLCV charts, and FinBERT company news analysis for NSE-listed Indian equities.
            </p>
          </div>

          <div className="w-full md:w-96">
            <StockSearch onSelect={(symbol) => router.push(`/markets/${symbol}`)} />
          </div>
        </div>

        {/* Benchmark Indices Grid */}
        <section aria-label="Major Indices">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-mono uppercase tracking-wider text-slate-700 dark:text-slate-300 font-bold flex items-center gap-2">
              <Activity className="h-4 w-4 text-cyan-500" />
              Major Market Indices
            </h2>
            <span className="text-[11px] font-mono text-text-secondary">Official Benchmarks</span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {VERIFIED_INDICES.map((idx) => {
              const isPos = idx.change >= 0;
              return (
                <div
                  key={idx.symbol}
                  className="rounded-2xl border border-slate-200/90 dark:border-cyan-500/20 bg-white dark:bg-[#071824]/90 p-4 shadow-sm backdrop-blur-xl transition-all"
                >
                  <div className="flex items-center justify-between text-xs mb-1">
                    <span className="font-bold text-text-primary">{idx.symbol}</span>
                    <span className="text-[10px] font-mono text-text-secondary">
                      {idx.isResearchIndex ? "ILLUSTRATIVE" : idx.exchange}
                    </span>
                  </div>
                  <div className="text-xl font-black font-mono text-text-primary mt-1">
                    {idx.price.toLocaleString("en-IN", { minimumFractionDigits: 2 })}
                    {idx.isResearchIndex ? <span className="ml-1 text-xs font-normal text-purple-300">pts</span> : null}
                  </div>
                  <div
                    className={`flex items-center text-xs font-mono font-bold mt-1 ${
                      isPos ? "text-emerald-600 dark:text-emerald-400" : "text-rose-600 dark:text-rose-400"
                    }`}
                  >
                    {isPos ? <TrendingUp className="h-3 w-3 mr-1" /> : <TrendingDown className="h-3 w-3 mr-1" />}
                    <span>
                      {isPos ? "+" : ""}
                      {idx.change.toFixed(2)} ({isPos ? "+" : ""}
                      {idx.changePct.toFixed(2)}%)
                    </span>
                  </div>
                  <div className="mt-2 pt-2 border-t border-slate-100 dark:border-cyan-500/10 flex justify-between text-[10px] font-mono text-text-secondary">
                    <span>H: {idx.isResearchIndex ? "" : "₹"}{idx.dayHigh.toLocaleString("en-IN")}</span>
                    <span>L: {idx.isResearchIndex ? "" : "₹"}{idx.dayLow.toLocaleString("en-IN")}</span>
                  </div>
                </div>
              );
            })}
          </div>
        </section>

        {/* Featured Equities Deep-Dive Grid */}
        <section aria-label="Tracked Indian Equities">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-mono uppercase tracking-wider text-slate-700 dark:text-slate-300 font-bold flex items-center gap-2">
              <Flame className="h-4 w-4 text-cyan-500" />
              Verified Blue-Chip Equities
            </h2>
            <span className="text-[11px] font-mono text-text-secondary">Click any stock to inspect details</span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            {displayStocks.map((stock) => (
              <MarketStockCard
                key={stock.canonicalSymbol || stock.symbol}
                stock={stock}
                onClick={() => router.push(`/markets/${stock.canonicalSymbol || stock.symbol}`)}
              />
            ))}
          </div>
        </section>
      </main>
    </div>
  );
}
