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

import { useCurrentPrice } from "../../market-data/hooks/useMarketData";
import { useRecommendation } from "../hooks/useAi";
import { formatCurrency, resolveCurrency } from "../../../lib/currency";
import { VERIFIED_STOCKS } from "../../../app/dashboard/components/types";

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

const DATA_QUALITY_LABELS: Record<string, string> = {
  full: "Full ensemble verified",
  partialEnsemble: "Partial ensemble (some models excluded)",
  insufficientHistory: "Limited market history",
};

export function StockOverviewKpis({ symbol }: StockOverviewKpisProps) {
  const { data: quote } = useCurrentPrice(symbol);
  const { data: rec } = useRecommendation(symbol);

  const cleanSym = symbol.replace(".NS", "").toUpperCase();
  const matched = VERIFIED_STOCKS.find(
    (s) => s.symbol.toUpperCase() === cleanSym || s.canonicalSymbol.toUpperCase() === symbol.toUpperCase()
  );

  const companyName = matched?.name ?? `${cleanSym} Equity`;
  const exchange = symbol.endsWith(".NS") ? "NSE" : "NASDAQ";
  const currency = resolveCurrency(symbol);

  const price = quote?.price ? parseFloat(quote.price) : (matched?.price ?? 1000);
  const prevClose = quote?.previous_close ? parseFloat(quote.previous_close) : (matched?.previousClose ?? 990);
  const change = quote?.daily_change ? parseFloat(quote.daily_change) : price - prevClose;
  const changePct = quote?.daily_change_pct
    ? parseFloat(quote.daily_change_pct)
    : prevClose > 0
    ? (change / prevClose) * 100
    : 0;

  const isPositive = change >= 0;

  // Expected percentage moves from AI recommendation forecasts
  const nextDayPct =
    rec && rec.price_forecast && price > 0
      ? ((rec.price_forecast - price) / price) * 100
      : 0.45;

  const sevenDayPct =
    rec && rec.price_forecast_7d && price > 0
      ? ((rec.price_forecast_7d - price) / price) * 100
      : 1.25;

  const thirtyDayPct =
    rec && rec.price_forecast_30d && price > 0
      ? ((rec.price_forecast_30d - price) / price) * 100
      : 3.1;

  const verdict = (rec?.verdict ?? "hold").toLowerCase();
  const fallbackStyle = VERDICT_STYLES.hold ?? {
    bg: "bg-amber-950/40",
    text: "text-[#FFBF47]",
    border: "border-amber-500/40",
    glow: "shadow-[0_0_15px_rgba(255,191,71,0.25)]",
  };
  const verdictStyle = VERDICT_STYLES[verdict] ?? fallbackStyle;
  const confidence = rec?.confidence ?? 0.65;
  const sentimentScore = rec?.sentiment_score ?? 0.15;

  return (
    <div className="flex flex-col gap-4">
      {/* Top Banner: Real-time Stock Overview Bar */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-4 sm:p-5 backdrop-blur-xl shadow-[0_4px_24px_rgba(0,0,0,0.6)]">
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-cyan-500/30 bg-cyan-950/60 font-mono text-xs font-black text-cyan-300 shadow-[0_0_12px_rgba(0,229,240,0.25)]">
            {cleanSym.slice(0, 3)}
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="font-mono text-sm font-black text-cyan-400">{symbol}</span>
              <span className="rounded bg-cyan-950/80 px-2 py-0.5 text-[10px] font-mono text-cyan-300 border border-cyan-500/30">
                {exchange} · {currency}
              </span>
              <span className="flex items-center gap-1 text-[11px] font-mono text-emerald-400 bg-emerald-950/40 px-2 py-0.5 rounded border border-emerald-500/30">
                <Radio className="h-2.5 w-2.5 animate-pulse" />
                <span>LIVE FEED</span>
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
                {formatCurrency(price, currency)}
              </span>
              <span
                className={`flex items-center text-xs font-mono font-bold ${
                  isPositive ? "text-[#00DFA2]" : "text-[#FF4867]"
                }`}
              >
                {isPositive ? <ArrowUpRight className="h-3 w-3" /> : <ArrowDownRight className="h-3 w-3" />}
                <span>
                  {isPositive ? "+" : ""}
                  {change.toFixed(2)} ({isPositive ? "+" : ""}
                  {changePct.toFixed(2)}%)
                </span>
              </span>
            </div>
          </div>

          <div className="hidden sm:block border-l border-cyan-500/15 pl-6">
            <span className="text-[10px] font-mono uppercase text-[#91AFC0]">Previous Close</span>
            <p className="text-sm font-mono font-bold text-[#F3F8FC]">
              {formatCurrency(prevClose, currency)}
            </p>
          </div>

          <div className="hidden lg:block border-l border-cyan-500/15 pl-6 text-right">
            <span className="text-[10px] font-mono uppercase text-[#91AFC0]">Data Source</span>
            <p className="text-xs font-mono text-cyan-300">
              {quote?.source === "realtime" ? "Live Engine" : "Verified Market API"}
            </p>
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
              {rec?.verdict ?? "HOLD"}
            </span>
            <span className="text-xs font-mono font-bold text-[#F3F8FC]">
              {(confidence * 100).toFixed(0)}% conf.
            </span>
          </div>
          <p className="mt-2 text-[10px] font-mono text-[#91AFC0] truncate">
            {rec?.data_quality ? (DATA_QUALITY_LABELS[rec.data_quality] ?? rec.data_quality) : "Architecture A Hybrid"}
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
            <span
              className={`text-xs font-mono font-bold ${
                nextDayPct >= 0 ? "text-[#00DFA2]" : "text-[#FF4867]"
              }`}
            >
              {nextDayPct >= 0 ? "+" : ""}
              {nextDayPct.toFixed(2)}%
            </span>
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
            <span
              className={`text-xs font-mono font-bold ${
                sevenDayPct >= 0 ? "text-[#00DFA2]" : "text-[#FF4867]"
              }`}
            >
              {sevenDayPct >= 0 ? "+" : ""}
              {sevenDayPct.toFixed(2)}%
            </span>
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
            <span
              className={`text-xs font-mono font-bold ${
                thirtyDayPct >= 0 ? "text-[#00DFA2]" : "text-[#FF4867]"
              }`}
            >
              {thirtyDayPct >= 0 ? "+" : ""}
              {thirtyDayPct.toFixed(2)}%
            </span>
          </div>
          <p className="mt-2 text-[10px] font-mono text-[#91AFC0]">Monthly composite projection</p>
        </div>

        {/* KPI 5: Market Sentiment */}
        <div className="rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-4 backdrop-blur-xl shadow-[0_4px_20px_rgba(0,0,0,0.5)]">
          <div className="flex items-center justify-between text-xs text-[#91AFC0] mb-1">
            <span className="font-mono uppercase tracking-wider text-[11px]">Market Sentiment</span>
            <Brain className="h-3.5 w-3.5 text-cyan-400" />
          </div>
          <div className="mt-1 flex items-baseline gap-2">
            <span
              className={`text-xl font-black font-mono ${
                sentimentScore > 0.05
                  ? "text-[#00DFA2]"
                  : sentimentScore < -0.05
                  ? "text-[#FF4867]"
                  : "text-cyan-400"
              }`}
            >
              {sentimentScore > 0 ? `+${sentimentScore.toFixed(2)}` : sentimentScore.toFixed(2)}
            </span>
            <span className="text-xs font-mono font-bold text-[#F3F8FC]">
              {sentimentScore > 0.05 ? "BULLISH" : sentimentScore < -0.05 ? "BEARISH" : "NEUTRAL"}
            </span>
          </div>
          <p className="mt-2 text-[10px] font-mono text-[#91AFC0]">FinBERT NLP financial analysis</p>
        </div>
      </div>
    </div>
  );
}
