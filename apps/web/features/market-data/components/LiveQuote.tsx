"use client";

import { useQueryClient } from "@tanstack/react-query";
import { Card } from "@investiq/ui";
import { quoteTickSchema } from "@investiq/validation";
import { useEffect } from "react";
import { TrendingDown, TrendingUp } from "lucide-react";

import { CompanyLogo } from "../../../app/dashboard/components/CompanyLogo";
import { marketDataKeys, useCurrentPrice, useInstrumentCatalog } from "../hooks/useMarketData";
import { AnimatedNumber } from "../../realtime/components/AnimatedNumber";
import { useRealtimeConnection } from "../../realtime/hooks/useRealtimeConnection";
import type { CurrentPriceResponse } from "../../../lib/market-data-api";

export interface LiveQuoteProps {
  symbol: string;
}

import { formatCurrency, resolveCurrency } from "../../../lib/currency";

function gainColorClass(price: string, previousClose: string | null): string {
  if (previousClose === null) return "text-text-primary";
  const delta = Number.parseFloat(price) - Number.parseFloat(previousClose);
  if (delta > 0) return "text-emerald-400";
  if (delta < 0) return "text-red-400";
  return "text-text-primary";
}

/**
 * LiveQuote — real-time quote ticker with animated number updates, WebSocket subscription,
 * daily price changes, opening, high/low range, and currency-aware formatting.
 */
export function LiveQuote({ symbol }: LiveQuoteProps) {
  const { data, isLoading, isError, error } = useCurrentPrice(symbol);
  const { data: catalogData } = useInstrumentCatalog();
  const queryClient = useQueryClient();
  const { subscribe } = useRealtimeConnection();
  const catalogMatch = catalogData?.items?.find(
    (item) => item.symbol.toUpperCase() === symbol.toUpperCase()
  );

  useEffect(() => {
    return subscribe(`quote:${symbol}`, (envelope) => {
      const parsed = quoteTickSchema.safeParse(envelope.data);
      if (!parsed.success) return;
      const tick = parsed.data;

      queryClient.setQueryData<CurrentPriceResponse>(marketDataKeys.quote(symbol), (previous) => ({
        symbol: tick.symbol,
        price: tick.price,
        previous_close: tick.previous_close,
        source: previous?.source ?? "realtime",
        is_stale_fallback: tick.is_stale_fallback,
        open: previous?.open,
        high: previous?.high,
        low: previous?.low,
        volume: previous?.volume,
        daily_change: previous?.daily_change,
        daily_change_pct: previous?.daily_change_pct,
        currency: previous?.currency,
      }));
    });
  }, [symbol, subscribe, queryClient]);

  if (isLoading) {
    return (
      <Card
        role="status"
        aria-live="polite"
        className="flex h-24 items-center justify-center animate-pulse bg-primary-50 border-cyan-500/10"
      >
        <span className="sr-only">Loading quote…</span>
      </Card>
    );
  }

  if (isError) {
    return (
      <Card role="alert" className="border-danger/40 bg-danger/5 text-danger">
        Failed to load quote{error instanceof Error ? `: ${error.message}` : "."}
      </Card>
    );
  }

  if (!data) return null;

  const currency = resolveCurrency(symbol) !== "USD" ? resolveCurrency(symbol) : (data.currency || resolveCurrency(symbol));
  const priceValue = Number.parseFloat(data.price);
  const delta = data.previous_close
    ? priceValue - Number.parseFloat(data.previous_close)
    : null;
  const deltaPct = data.previous_close && Number.parseFloat(data.previous_close) > 0
    ? (delta! / Number.parseFloat(data.previous_close)) * 100
    : null;

  const quoteTimestamp = data.timestamp ?? data.quoted_at ?? null;
  const formattedQuoteTime = quoteTimestamp
    ? new Date(quoteTimestamp).toLocaleString("en-IN", {
        timeZone: "Asia/Kolkata",
        day: "2-digit",
        month: "short",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        hour12: false,
      }) + " IST"
    : null;

  return (
    <Card className="rounded-2xl border border-cyan-500/25 bg-[#030C16]/90 p-5 backdrop-blur-xl shadow-[0_8px_32px_rgba(0,0,0,0.6)]">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2.5 mb-1">
            <CompanyLogo
              symbol={data.symbol}
              name={catalogMatch?.name}
              logoUrl={catalogMatch?.logo_url}
              logoBg={catalogMatch?.logo_bg}
              logoPadding={catalogMatch?.logo_padding}
              size="md"
            />
            <p className="text-base font-bold text-text-primary tracking-wide">{data.symbol}</p>
            <span className="rounded bg-cyan-950/80 px-2 py-0.5 text-[10px] font-mono text-cyan-300 border border-cyan-500/30">
              {currency}
            </span>
            <span
              className={`rounded px-2 py-0.5 text-[10px] font-mono border ${
                data.is_stale_fallback
                  ? "bg-amber-950/50 text-amber-300 border-amber-500/30"
                  : "bg-emerald-950/50 text-emerald-300 border-emerald-500/30"
              }`}
            >
              {data.is_stale_fallback ? "Last Session Close" : "Latest Market Price"}
            </span>
          </div>

          <div className="flex items-baseline gap-3">
            <AnimatedNumber
              value={priceValue}
              format={(n) => formatCurrency(n, currency)}
              className={`text-3xl font-black font-mono tracking-tight ${gainColorClass(data.price, data.previous_close)}`}
            />

            {delta !== null && (
              <div
                className={`flex items-center gap-1 text-xs font-mono font-bold px-2 py-0.5 rounded ${
                  delta >= 0 ? "text-emerald-400 bg-emerald-950/40" : "text-red-400 bg-red-950/40"
                }`}
              >
                {delta >= 0 ? <TrendingUp className="h-3.5 w-3.5" /> : <TrendingDown className="h-3.5 w-3.5" />}
                <span>
                  {delta >= 0 ? "+" : ""}
                  {delta.toFixed(2)} ({deltaPct !== null ? `${deltaPct >= 0 ? "+" : ""}${deltaPct.toFixed(2)}%` : ""})
                </span>
              </div>
            )}
          </div>
        </div>

        <div className="text-right text-xs text-text-secondary space-y-1">
          {data.previous_close && (
            <p className="font-mono">Prev. close: {formatCurrency(data.previous_close, currency)}</p>
          )}
          <div className="flex items-center justify-end gap-3 text-[11px] font-mono text-text-secondary/70">
            {data.open && <span>Open: {formatCurrency(data.open, currency)}</span>}
            {data.high && <span>H: {formatCurrency(data.high, currency)}</span>}
            {data.low && <span>L: {formatCurrency(data.low, currency)}</span>}
          </div>
          <p className="text-[10px] font-mono text-text-secondary/60">
            Source: {data.source}
            {formattedQuoteTime ? ` · ${formattedQuoteTime}` : ""}
            {data.is_stale_fallback && " (last session close fallback)"}
          </p>
        </div>
      </div>
    </Card>
  );
}
