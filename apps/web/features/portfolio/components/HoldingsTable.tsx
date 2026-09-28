"use client";

import { Card } from "@investiq/ui";

import { usePortfolioSummary } from "../hooks/useTransactions";

export interface HoldingsTableProps {
  portfolioId: string;
  currency: string;
}

function formatMoney(value: string | null, currency: string): string {
  if (value === null) return "—";

  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
  }).format(Number.parseFloat(value));
}

function formatPercent(value: string | null): string {
  if (value === null) return "—";

  return `${Number.parseFloat(value).toFixed(2)}%`;
}

function gainColorClass(value: string | null): string {
  if (value === null) return "text-text-secondary";

  const num = Number.parseFloat(value);

  if (num > 0) return "text-success";
  if (num < 0) return "text-danger";

  return "text-text-secondary";
}

/**
 * HoldingsTable — per-instrument breakdown:
 * quantity, average buy price, current price, market value,
 * unrealized gain, allocation %, and daily gain/loss.
 *
 * Uses the summary endpoint because the table needs calculated
 * market values and gain/loss information.
 *
 * Currency is taken from the parent portfolio instead of being
 * hard-coded to USD.
 */
export function HoldingsTable({
  portfolioId,
  currency,
}: HoldingsTableProps) {
  const {
    data: summary,
    isLoading,
    isError,
    error,
  } = usePortfolioSummary(portfolioId);

  if (isLoading) {
    return (
      <div
        role="status"
        aria-live="polite"
        className="h-64 rounded-xl border border-cyan-500/10 bg-[#061521]/50 animate-pulse"
      >
        <span className="sr-only">Loading holdings…</span>
      </div>
    );
  }

  if (isError) {
    return (
      <div
        role="alert"
        className="rounded-xl border border-red-500/30 bg-red-950/20 p-4 text-xs font-mono text-red-400"
      >
        Failed to load holdings{error instanceof Error ? `: ${error.message}` : "."}
      </div>
    );
  }

  if (!summary || summary.holdings.length === 0) {
    return (
      <div className="flex flex-col items-center gap-2 py-12 text-center">
        <p className="text-base font-semibold text-text-primary">
          No holdings recorded
        </p>
        <p className="text-xs font-mono text-text-secondary">
          Click "+ Record Transaction" above to log asset acquisitions into this portfolio.
        </p>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left">
        <thead>
          <tr className="border-b border-cyan-500/15 text-xs font-mono uppercase tracking-wider text-cyan-400">
            <th className="px-4 py-3 font-semibold">Instrument</th>
            <th className="px-4 py-3 font-semibold">Quantity</th>
            <th className="px-4 py-3 font-semibold">Avg. Buy</th>
            <th className="px-4 py-3 font-semibold">Current Price</th>
            <th className="px-4 py-3 font-semibold">Market Value</th>
            <th className="px-4 py-3 font-semibold">Unrealized Gain</th>
            <th className="px-4 py-3 font-semibold">Allocation</th>
            <th className="px-4 py-3 font-semibold">Daily Gain</th>
          </tr>
        </thead>

        <tbody className="divide-y divide-cyan-500/10 font-mono text-xs">
          {summary.holdings.map((holding) => (
            <tr
              key={holding.instrument_id}
              className="hover:bg-cyan-500/5 transition-colors"
            >
              <td className="px-4 py-3">
                <div className="flex flex-col">
                  <span className="font-bold text-cyan-300">
                    {holding.symbol || holding.instrument_id.slice(0, 8)}
                  </span>
                  {holding.name && (
                    <span className="text-[10px] text-text-secondary truncate max-w-[140px]">
                      {holding.name}
                    </span>
                  )}
                  {holding.sector && (
                    <span className="text-[9px] uppercase tracking-wider text-text-secondary/70">
                      {holding.sector}
                    </span>
                  )}
                </div>
              </td>

              <td className="px-4 py-3 text-text-primary">
                {holding.quantity}
              </td>

              <td className="px-4 py-3 text-text-secondary">
                {formatMoney(holding.average_buy_price, currency)}
              </td>

              <td className="px-4 py-3 text-white font-bold">
                {formatMoney(holding.current_price, currency)}
              </td>

              <td className="px-4 py-3 text-cyan-300 font-bold">
                {formatMoney(holding.market_value, currency)}
              </td>

              <td
                className={`px-4 py-3 font-bold ${gainColorClass(
                  holding.unrealized_gain
                )}`}
              >
                {formatMoney(holding.unrealized_gain, currency)}
              </td>

              <td className="px-4 py-3 text-text-primary">
                {formatPercent(holding.allocation_pct)}
              </td>

              <td
                className={`px-4 py-3 font-bold ${gainColorClass(
                  holding.daily_gain
                )}`}
              >
                {formatMoney(holding.daily_gain, currency)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}