"use client";

import { Card } from "@investiq/ui";
import { useQueryClient } from "@tanstack/react-query";
import { motion } from "motion/react";
import { useEffect } from "react";

import type { PortfolioSummaryResponse } from "../../../lib/portfolio-api";
import { AnimatedNumber } from "../../realtime/components/AnimatedNumber";
import { useRealtimeConnection } from "../../realtime/hooks/useRealtimeConnection";
import { summaryKeys, usePortfolioSummary } from "../hooks/useTransactions";

export interface PortfolioSummaryCardsProps {
  portfolioId: string;
  currency?: string;
}

function formatMoney(value: string, currency: string = "USD"): string {
  const amount = Number.parseFloat(value);

  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: currency || "USD",
  }).format(amount);
}

function formatPercent(value: string): string {
  const pct = Number.parseFloat(value);
  const sign = pct > 0 ? "+" : "";

  return `${sign}${pct.toFixed(2)}%`;
}

function gainColorClass(value: string): string {
  const num = Number.parseFloat(value);

  if (num > 0) return "text-success";
  if (num < 0) return "text-danger";

  return "text-text-secondary";
}

/**
 * PortfolioSummaryCards — the dashboard's headline numbers:
 * Total Investment, Current Value, Profit/Loss, Realized Gain,
 * Unrealized Gain, Dividend Income, and Daily Gain/Loss.
 *
 * The currency is taken from the portfolio's base_currency rather
 * than being hard-coded to USD.
 *
 * The component also listens for real-time portfolio updates through
 * the shared WebSocket connection and updates the TanStack Query cache.
 */
export function PortfolioSummaryCards({
  portfolioId,
  currency = "USD",
}: PortfolioSummaryCardsProps) {
  const {
    data: summary,
    isLoading,
    isError,
    error,
  } = usePortfolioSummary(portfolioId);

  const queryClient = useQueryClient();
  const { subscribe } = useRealtimeConnection();

  useEffect(() => {
    return subscribe(`portfolio:${portfolioId}`, (envelope) => {
      const tick = envelope.data as
        | (Omit<
            PortfolioSummaryResponse,
            "holdings" | "holdings_missing_price" | "sector_allocation"
          > & {
            sector_allocation: Array<{
              sector: string;
              market_value: string;
              allocation_pct: string;
            }>;
          })
        | undefined;

      if (!tick || tick.portfolio_id !== portfolioId) return;

      queryClient.setQueryData<PortfolioSummaryResponse>(
        summaryKeys.detail(portfolioId),
        (previous) => ({
          ...tick,
          holdings: previous?.holdings ?? [],
          holdings_missing_price:
            previous?.holdings_missing_price ?? [],
        }),
      );
    });
  }, [portfolioId, subscribe, queryClient]);

  if (isLoading) {
    return (
      <div
        role="status"
        aria-live="polite"
        className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4"
      >
        {Array.from({ length: 4 }).map((_, i) => (
          <div
            key={i}
            className="h-28 rounded-xl border border-cyan-500/10 bg-[#061521]/60 animate-pulse"
            aria-hidden="true"
          />
        ))}

        <span className="sr-only">Loading portfolio summary…</span>
      </div>
    );
  }

  if (isError) {
    return (
      <div
        role="alert"
        className="rounded-xl border border-red-500/30 bg-red-950/20 p-4 text-red-400"
      >
        Failed to load portfolio summary
        {error instanceof Error ? `: ${error.message}` : "."}
      </div>
    );
  }

  if (!summary) {
    return null;
  }

  const cards = [
    ...(summary.total_portfolio_value !== undefined && summary.total_portfolio_value !== null
      ? [
          {
            label: "Total Portfolio Value",
            value: Number.parseFloat(summary.total_portfolio_value),
            colorClass: "text-cyan-300",
          },
        ]
      : []),
    {
      label: "Total Investment",
      value: Number.parseFloat(summary.total_investment),
    },
    {
      label: "Current Value",
      value: Number.parseFloat(summary.current_value),
    },
    ...(summary.cash_balance !== undefined && summary.cash_balance !== null
      ? [
          {
            label: "Cash Balance",
            value: Number.parseFloat(summary.cash_balance),
            colorClass: "text-[#00FFC2]",
          },
        ]
      : []),
    {
      label: "Profit / Loss",
      value: Number.parseFloat(summary.profit_loss),
      sub: formatPercent(summary.profit_loss_pct),
      colorClass: gainColorClass(summary.profit_loss),
    },
    {
      label: "Realized Gain",
      value: Number.parseFloat(summary.realized_gain),
      colorClass: gainColorClass(summary.realized_gain),
    },
    {
      label: "Unrealized Gain",
      value: Number.parseFloat(summary.unrealized_gain),
      colorClass: gainColorClass(summary.unrealized_gain),
    },
    {
      label: "Dividend Income",
      value: Number.parseFloat(summary.dividend_income),
    },
    {
      label: "Daily Gain/Loss",
      value: Number.parseFloat(summary.daily_gain),
      colorClass: gainColorClass(summary.daily_gain),
    },
  ];

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {cards.map((card, index) => (
        <motion.div
          key={card.label}
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{
            duration: 0.25,
            delay: index * 0.03,
          }}
        >
          <div className="relative overflow-hidden rounded-xl border border-cyan-500/20 bg-[#061521]/75 backdrop-blur-xl p-5 shadow-lg transition-all duration-300 hover:border-cyan-400/50 hover:shadow-[0_0_20px_rgba(0,240,255,0.15)] group">
            {/* Top highlight glow */}
            <div className="absolute top-0 left-0 right-0 h-[2px] bg-gradient-to-r from-transparent via-cyan-400 to-transparent opacity-50 group-hover:opacity-100 transition-opacity" />

            <p className="text-xs font-mono uppercase tracking-wider text-text-secondary">
              {card.label}
            </p>

            <AnimatedNumber
              value={card.value}
              format={(n) => formatMoney(n.toString(), currency)}
              className={`mt-2 block font-mono text-2xl font-bold tracking-tight ${
                card.colorClass ?? "text-text-primary"
              }`}
            />

            {card.sub && (
              <p
                className={`mt-1 font-mono text-xs font-semibold ${
                  card.colorClass ?? ""
                }`}
              >
                {card.sub}
              </p>
            )}
          </div>
        </motion.div>
      ))}

      {summary.holdings_missing_price.length > 0 && (
        <div
          role="status"
          className="col-span-full rounded-xl border border-amber-500/30 bg-amber-950/20 p-4 text-xs font-mono text-amber-300"
        >
          ⚠ {summary.holdings_missing_price.length} holding(s) are missing current
          price data and are excluded from calculations.
        </div>
      )}

      {summary.sector_allocation && summary.sector_allocation.length > 0 && (
        <div className="col-span-full rounded-xl border border-cyan-500/20 bg-[#061521]/75 backdrop-blur-xl p-5 shadow-lg">
          <div className="flex items-center justify-between border-b border-cyan-500/15 pb-3">
            <h4 className="text-xs font-mono uppercase tracking-widest text-cyan-400">
              Sector Allocation Telemetry
            </h4>
            <span className="text-[11px] font-mono text-text-secondary">
              {summary.sector_allocation.length} Active Sectors
            </span>
          </div>

          <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {summary.sector_allocation.map((entry) => {
              const pct = Number.parseFloat(entry.allocation_pct);
              return (
                <div
                  key={entry.sector}
                  className="rounded-lg border border-cyan-500/10 bg-[#030e18]/60 p-3"
                >
                  <div className="flex items-center justify-between text-xs font-mono">
                    <span className="font-semibold text-text-primary">
                      {entry.sector}
                    </span>
                    <span className="text-cyan-300">{pct.toFixed(1)}%</span>
                  </div>

                  {/* Neon progress bar */}
                  <div className="mt-2 h-1.5 w-full rounded-full bg-cyan-950/40 overflow-hidden">
                    <div
                      className="h-full rounded-full bg-gradient-to-r from-cyan-500 to-[#00FFC2] shadow-[0_0_8px_rgba(0,240,255,0.6)]"
                      style={{ width: `${Math.min(pct, 100)}%` }}
                    />
                  </div>

                  <p className="mt-1.5 text-right font-mono text-[10px] text-text-secondary">
                    {formatMoney(entry.market_value, currency)}
                  </p>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}