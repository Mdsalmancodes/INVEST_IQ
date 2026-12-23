"use client";

import React from "react";
import {
  Sparkles,
  Calendar,
  Layers,
  ArrowUpRight,
  ArrowDownRight,
  Clock,
  Radio,
  Brain,
} from "lucide-react";

import {
  useCurrentPrice,
  useInstrumentCatalog,
  useNewsSentiment,
} from "../../market-data/hooks/useMarketData";
import { useRecommendation } from "../hooks/useAi";
import { formatCurrency, resolveCurrency } from "../../../lib/currency";
import { VERIFIED_STOCKS } from "../../../app/dashboard/components/types";
import { CompanyLogo } from "../../../app/dashboard/components/CompanyLogo";

export interface StockOverviewKpisProps {
  symbol: string;
}

const VERDICT_STYLES: Record<string, { bg: string; text: string; border: string; glow: string }> = {
  buy: {
    bg: "bg-emerald-950/40",
    text: "text-[#00DFA2]",
    border: "border-emerald-500/40",
    glow: "shadow-[0_0_15px_rgba(0,223,162,0.25)]",
  },
  sell: {
    bg: "bg-rose-950/40",
    text: "text-[#FF4867]",
    border: "border-rose-500/40",
    glow: "shadow-[0_0_15px_rgba(255,72,103,0.25)]",
  },
  hold: {
    bg: "bg-amber-950/40",
    text: "text-[#FFBF47]",
    border: "border-amber-500/40",
    glow: "shadow-[0_0_15px_rgba(255,191,71,0.25)]",
  },
};

function resolveMarketFreshness(
  symbol: string,
  source?: string,
  timestamp?: string
): { label: string; style: string; dot: string } {
  const isNse = symbol.toUpperCase().endsWith(".NS") || symbol.toUpperCase().endsWith(".BO");
  const now = new Date();

  // Compute IST time (UTC+5:30) for NSE market session status
  if (isNse) {
    const utcMinutes = now.getUTCHours() * 60 + now.getUTCMinutes();
    const istMinutes = (utcMinutes + 330) % 1440;
    const istDate = new Date(now.getTime() + 330 * 60 * 1000);
    const istDay = istDate.getUTCDay(); // 0 = Sun, 6 = Sat
    const isWeekday = istDay >= 1 && istDay <= 5;
    const isSessionOpen = isWeekday && istMinutes >= 9 * 60 + 15 && istMinutes <= 15 * 60 + 30;

    if (!isSessionOpen) {
      return {
        label: "MARKET CLOSED · LAST CLOSE",
        style: "text-amber-300 bg-amber-950/40 border-amber-500/30",
        dot: "bg-amber-400",
      };
    }
  }

  if (source === "cache" || source === "cached") {
    return {
      label: "CACHED QUOTE",
      style: "text-cyan-300 bg-cyan-950/40 border-cyan-500/30",
      dot: "bg-cyan-400",
    };
  }

  if (timestamp) {
    const ageMs = Date.now() - new Date(timestamp).getTime();
    if (!Number.isNaN(ageMs) && ageMs > 15 * 60 * 1000) {
      return {
        label: "DELAYED QUOTE",
        style: "text-amber-300 bg-amber-950/40 border-amber-500/30",
        dot: "bg-amber-400",
      };
    }
  }

  return {
    label: source === "realtime" ? "LIVE FEED" : "VERIFIED DELAYED",
    style: "text-emerald-400 bg-emerald-950/40 border-emerald-500/30",
    dot: "bg-emerald-400 animate-pulse",
  };
}

export function StockOverviewKpis({ symbol }: StockOverviewKpisProps) {
  const { data: quote } = useCurrentPrice(symbol);
  const { data: rec } = useRecommendation(symbol);
  const { data: newsSentiment } = useNewsSentiment(symbol);
  const { data: catalogData } = useInstrumentCatalog();

  const cleanSym = symbol.replace(/\.(NS|BO)$/i, "").toUpperCase();
  const catalogMatch = catalogData?.items?.find(
    (s) => s.symbol.toUpperCase() === symbol.toUpperCase()
  );
  const matched = VERIFIED_STOCKS.find(
    (s) =>
      s.symbol.toUpperCase() === cleanSym ||
      s.canonicalSymbol.toUpperCase() === symbol.toUpperCase()
  );

  const companyName = catalogMatch?.name ?? matched?.name ?? `${cleanSym} Equity`;
  const exchange =
    catalogMatch?.exchange ??
    (symbol.endsWith(".NS") ? "NSE" : symbol.endsWith(".BO") ? "BSE" : "NASDAQ");
  const currency = catalogMatch?.currency ?? resolveCurrency(symbol);

  const price = quote?.price ? parseFloat(quote.price) : rec?.explainability?.base_value ?? null;
  const prevClose = quote?.previous_close ? parseFloat(quote.previous_close) : null;
  const change =
    quote?.daily_change
      ? parseFloat(quote.daily_change)
      : price !== null && prevClose !== null
      ? price - prevClose
      : null;
  const changePct =
    quote?.daily_change_pct
      ? parseFloat(quote.daily_change_pct)
      : change !== null && prevClose !== null && prevClose > 0
      ? (change / prevClose) * 100
      : null;

  const isPositive = (change ?? 0) >= 0;

  // Expected percentage moves strictly relative to model reference price (or current quote)
  const refPrice = rec?.explainability?.base_value || price || 0;
  const nextDayPct =
    rec && rec.price_forecast && refPrice > 0
      ? ((rec.price_forecast - refPrice) / refPrice) * 100
      : null;

  const sevenDayPct =
    rec && rec.price_forecast_7d && refPrice > 0
      ? ((rec.price_forecast_7d - refPrice) / refPrice) * 100
      : null;

  const thirtyDayPct =
    rec && rec.price_forecast_30d && refPrice > 0
      ? ((rec.price_forecast_30d - refPrice) / refPrice) * 100
      : null;

  const verdict = (rec?.verdict ?? "hold").toLowerCase();
  const fallbackStyle = VERDICT_STYLES.hold ?? {
    bg: "bg-amber-950/40",
    text: "text-[#FFBF47]",
    border: "border-amber-500/40",
    glow: "shadow-[0_0_15px_rgba(255,191,71,0.25)]",
  };
  const verdictStyle = VERDICT_STYLES[verdict] ?? fallbackStyle;

  const activePriceCount =
    rec?.active_price_models?.length ??
    (rec?.contributing_models ?? []).filter((m) =>
      ["xgboost", "random_forest", "lstm", "arima"].includes(m.toLowerCase())
    ).length;
  const expectedPriceCount = rec?.expected_price_models_count ?? 4;
  const ensembleLabel =
    rec?.ensemble_status === "full" || activePriceCount === expectedPriceCount
      ? `Full Ensemble (${activePriceCount}/${expectedPriceCount})`
      : `Partial Ensemble (${activePriceCount}/${expectedPriceCount})`;

  // Unified FinBERT sentiment source — identical to NewsSentimentCard
  const hasSentiment =
    newsSentiment !== undefined && newsSentiment.articles_analyzed_count > 0;
  const sentimentScore = hasSentiment ? newsSentiment.sentiment_score : null;
  const sentimentVerdict = hasSentiment
    ? newsSentiment.verdict.toUpperCase()
    : newsSentiment?.verdict?.toUpperCase() ?? "LOADING";

  const quoteTimestamp = quote?.timestamp ?? quote?.quoted_at ?? undefined;
  const effectiveSource = quote?.is_stale_fallback ? "cached" : quote?.source;
  const freshness = resolveMarketFreshness(symbol, effectiveSource, quoteTimestamp);
  const quoteTsLabel = quoteTimestamp
    ? new Date(quoteTimestamp).toLocaleString("en-IN", {
        day: "2-digit",
        month: "short",
        hour: "2-digit",
        minute: "2-digit",
      })
    : quote?.is_stale_fallback
    ? "Cached Last Close"
    : "Session Synced";

  return (
    <div className="flex flex-col gap-4">
      {/* Top Banner: Canonical Market Overview & Freshness Telemetry */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-4 sm:p-5 backdrop-blur-xl shadow-[0_4px_24px_rgba(0,0,0,0.6)]">
        <div className="flex flex-wrap items-center gap-3">
          <CompanyLogo
            symbol={symbol}
            name={companyName}
            logoUrl={catalogMatch?.logo_url}
            logoBg={catalogMatch?.logo_bg}
            logoPadding={catalogMatch?.logo_padding}
            size="md"
          />
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="font-mono text-sm font-black text-cyan-400">{symbol}</span>
              <span className="rounded bg-cyan-950/80 px-2 py-0.5 text-[10px] font-mono text-cyan-300 border border-cyan-500/30">
                {exchange} · {currency}
              </span>
              <span
                className={`flex items-center gap-1.5 text-[10px] font-mono px-2 py-0.5 rounded border ${freshness.style}`}
              >
                <span className={`h-2 w-2 rounded-full ${freshness.dot}`} />
                <span>{freshness.label}</span>
              </span>
            </div>
            <p className="text-xs text-[#91AFC0] mt-0.5">{companyName}</p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-6">
          <div>
            <span className="text-[10px] font-mono uppercase text-[#91AFC0]">Current Price</span>
            <div className="flex items-baseline gap-2">
              <span className="text-xl sm:text-2xl font-black font-mono text-[#F3F8FC]">
                {price !== null ? formatCurrency(price, currency) : "—"}
              </span>
              {change !== null && changePct !== null && (
                <span
                  className={`flex items-center text-xs font-mono font-bold ${
                    isPositive ? "text-[#00DFA2]" : "text-[#FF4867]"
                  }`}
                >
                  {isPositive ? (
                    <ArrowUpRight className="h-3 w-3" />
                  ) : (
                    <ArrowDownRight className="h-3 w-3" />
                  )}
                  <span>
                    {isPositive ? "+" : ""}
                    {change.toFixed(2)} ({isPositive ? "+" : ""}
                    {changePct.toFixed(2)}%)
                  </span>
                </span>
              )}
            </div>
          </div>

          <div className="hidden sm:block border-l border-cyan-500/15 pl-6">
            <span className="text-[10px] font-mono uppercase text-[#91AFC0]">Previous Close</span>
            <p className="text-sm font-mono font-bold text-[#F3F8FC]">
              {prevClose !== null ? formatCurrency(prevClose, currency) : "—"}
            </p>
          </div>

          <div className="hidden lg:block border-l border-cyan-500/15 pl-6 text-right">
            <span className="text-[10px] font-mono uppercase text-[#91AFC0]">
              Provider · Quote Time
            </span>
            <p className="text-xs font-mono text-cyan-300 flex items-center justify-end gap-1">
              <Radio className="h-3 w-3" />
              <span>{quote?.source ? quote.source.toUpperCase() : "YAHOO FINANCE"}</span>
            </p>
            <p className="text-[10px] font-mono text-[#91AFC0]">{quoteTsLabel}</p>
          </div>
        </div>
      </div>

      {/* 5 Primary AI KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3.5">
        {/* KPI 1: AI Recommendation */}
        <div
          className={`relative overflow-hidden rounded-2xl border p-4 backdrop-blur-xl transition-all ${verdictStyle.border} ${verdictStyle.bg} ${verdictStyle.glow}`}
        >
          <div className="flex items-center justify-between text-xs text-[#91AFC0] mb-1">
            <span className="font-mono uppercase tracking-wider text-[11px]">AI Recommendation</span>
            <Sparkles className="h-3.5 w-3.5 text-cyan-400" />
          </div>
          <div className="mt-1 flex items-baseline gap-2">
            <span className={`text-2xl font-black uppercase tracking-tight ${verdictStyle.text}`}>
              {rec ? rec.verdict : "—"}
            </span>
            <span className="text-xs font-mono font-bold text-[#F3F8FC]">
              {rec?.consensus_probability !== undefined
                ? `P(Up) ${(rec.consensus_probability * 100).toFixed(1)}%`
                : rec
                ? `${Math.round(rec.confidence * 100)}% conv.`
                : ""}
            </span>
          </div>
          <p className="mt-2 text-[10px] font-mono text-[#91AFC0] truncate">
            {rec
              ? `${ensembleLabel} · Conv. ${Math.round(rec.confidence * 100)}%`
              : "Loading ensemble..."}
          </p>
        </div>

        {/* KPI 2: Next-Day Forecast */}
        <div className="rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-4 backdrop-blur-xl shadow-[0_4px_20px_rgba(0,0,0,0.5)]">
          <div className="flex items-center justify-between text-xs text-[#91AFC0] mb-1">
            <span className="font-mono uppercase tracking-wider text-[11px]">Next-Day Forecast</span>
            <Calendar className="h-3.5 w-3.5 text-cyan-400" />
          </div>
          <div className="mt-1 flex items-baseline gap-2">
            <span className="text-xl font-black font-mono text-[#F3F8FC]">
              {rec?.price_forecast ? formatCurrency(rec.price_forecast, currency) : "—"}
            </span>
            {nextDayPct !== null && (
              <span
                className={`text-xs font-mono font-bold ${
                  nextDayPct >= 0 ? "text-[#00DFA2]" : "text-[#FF4867]"
                }`}
              >
                {nextDayPct >= 0 ? "+" : ""}
                {nextDayPct.toFixed(2)}%
              </span>
            )}
          </div>
          <p className="mt-2 text-[10px] font-mono text-[#91AFC0]">1-Day Horizon · LSTM/ARIMA</p>
        </div>

        {/* KPI 3: 7-Day Forecast */}
        <div className="rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-4 backdrop-blur-xl shadow-[0_4px_20px_rgba(0,0,0,0.5)]">
          <div className="flex items-center justify-between text-xs text-[#91AFC0] mb-1">
            <span className="font-mono uppercase tracking-wider text-[11px]">7-Day Forecast</span>
            <Layers className="h-3.5 w-3.5 text-cyan-400" />
          </div>
          <div className="mt-1 flex items-baseline gap-2">
            <span className="text-xl font-black font-mono text-[#F3F8FC]">
              {rec?.price_forecast_7d ? formatCurrency(rec.price_forecast_7d, currency) : "—"}
            </span>
            {sevenDayPct !== null && (
              <span
                className={`text-xs font-mono font-bold ${
                  sevenDayPct >= 0 ? "text-[#00DFA2]" : "text-[#FF4867]"
                }`}
              >
                {sevenDayPct >= 0 ? "+" : ""}
                {sevenDayPct.toFixed(2)}%
              </span>
            )}
          </div>
          <p className="mt-2 text-[10px] font-mono text-[#91AFC0]">Medium-term horizon projection</p>
        </div>

        {/* KPI 4: 30-Day Forecast */}
        <div className="rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-4 backdrop-blur-xl shadow-[0_4px_20px_rgba(0,0,0,0.5)]">
          <div className="flex items-center justify-between text-xs text-[#91AFC0] mb-1">
            <span className="font-mono uppercase tracking-wider text-[11px]">30-Day Forecast</span>
            <Clock className="h-3.5 w-3.5 text-cyan-400" />
          </div>
          <div className="mt-1 flex items-baseline gap-2">
            <span className="text-xl font-black font-mono text-[#F3F8FC]">
              {rec?.price_forecast_30d ? formatCurrency(rec.price_forecast_30d, currency) : "—"}
            </span>
            {thirtyDayPct !== null && (
              <span
                className={`text-xs font-mono font-bold ${
                  thirtyDayPct >= 0 ? "text-[#00DFA2]" : "text-[#FF4867]"
                }`}
              >
                {thirtyDayPct >= 0 ? "+" : ""}
                {thirtyDayPct.toFixed(2)}%
              </span>
            )}
          </div>
          <p className="mt-2 text-[10px] font-mono text-[#91AFC0]">Monthly composite projection</p>
        </div>

        {/* KPI 5: Market Sentiment (Unified FinBERT Pipeline — Matches Detailed Panel) */}
        <div className="rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-4 backdrop-blur-xl shadow-[0_4px_20px_rgba(0,0,0,0.5)]">
          <div className="flex items-center justify-between text-xs text-[#91AFC0] mb-1">
            <span className="font-mono uppercase tracking-wider text-[11px]">Market Sentiment</span>
            <Brain className="h-3.5 w-3.5 text-cyan-400" />
          </div>
          <div className="mt-1 flex items-baseline gap-2">
            <span
              className={`text-xl font-black font-mono ${
                sentimentScore === null
                  ? "text-[#91AFC0]"
                  : sentimentScore > 0.05
                  ? "text-[#00DFA2]"
                  : sentimentScore < -0.05
                  ? "text-[#FF4867]"
                  : "text-cyan-400"
              }`}
            >
              {sentimentScore === null
                ? "—"
                : sentimentScore > 0
                ? `+${sentimentScore.toFixed(2)}`
                : sentimentScore.toFixed(2)}
            </span>
            <span className="text-xs font-mono font-bold text-[#F3F8FC]">{sentimentVerdict}</span>
          </div>
          <p className="mt-2 text-[10px] font-mono text-[#91AFC0]">
            {hasSentiment
              ? `FinBERT · ${newsSentiment.articles_analyzed_count} articles · ${(
                  newsSentiment.confidence * 100
                ).toFixed(1)}% softmax`
              : "FinBERT NLP financial analysis"}
          </p>
        </div>
      </div>
    </div>
  );
}
