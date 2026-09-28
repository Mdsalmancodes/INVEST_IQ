"use client";

import { usePortfolioAllocation } from "../hooks/useTransactions";

interface PortfolioAllocationViewProps {
  portfolioId: string;
  currency: string;
}

function formatMoney(value: string | null | undefined, currency: string): string {
  if (!value) return "—";
  const num = Number.parseFloat(value);
  if (isNaN(num)) return "—";
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: currency || "USD",
  }).format(num);
}

function formatPercent(value: string | null | undefined): string {
  if (!value) return "0.0%";
  const num = Number.parseFloat(value);
  if (isNaN(num)) return "0.0%";
  return `${num.toFixed(1)}%`;
}

export function PortfolioAllocationView({
  portfolioId,
  currency,
}: PortfolioAllocationViewProps) {
  const { data: allocation, isLoading, isError } = usePortfolioAllocation(portfolioId);

  if (isLoading) {
    return (
      <div className="h-48 rounded-xl border border-cyan-500/10 bg-[#061521]/50 p-4 animate-pulse">
        <span className="sr-only">Loading allocation breakdown…</span>
      </div>
    );
  }

  if (isError || !allocation) {
    return null;
  }

  const hasHoldings = allocation.holdings && allocation.holdings.length > 0;
  const hasSectors = allocation.sectors && allocation.sectors.length > 0;

  if (!hasHoldings && (!allocation.cash_balance || Number.parseFloat(allocation.cash_balance) === 0)) {
    return null;
  }

  return (
    <div className="rounded-2xl border border-cyan-500/20 bg-[#061521]/75 backdrop-blur-xl p-5 sm:p-6 shadow-xl">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-cyan-500/15 pb-3">
        <div>
          <h3 className="text-xs font-mono uppercase tracking-widest text-cyan-400">
            Real Portfolio Allocation & Concentration
          </h3>
          <p className="text-[11px] font-mono text-text-secondary mt-0.5">
            Asset distribution derived from current holdings and cash reserves
          </p>
        </div>
        <div className="flex items-center gap-3 text-xs font-mono">
          <span className="text-text-secondary">
            Sectors: <strong className="text-white">{allocation.number_of_sectors}</strong>
          </span>
          <span className="text-text-secondary">
            Holdings: <strong className="text-white">{allocation.number_of_holdings}</strong>
          </span>
          {allocation.top_holdings_concentration_pct && (
            <span className="rounded border border-cyan-500/30 bg-cyan-950/40 px-2 py-0.5 text-cyan-300">
              Top Conc.: {formatPercent(allocation.top_holdings_concentration_pct)}
            </span>
          )}
        </div>
      </div>

      <div className="mt-5 grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Sector Allocation Breakdown */}
        <div>
          <h4 className="text-xs font-mono font-semibold uppercase text-text-secondary mb-3">
            Sector Distribution
          </h4>
          {hasSectors ? (
            <div className="space-y-3">
              {allocation.sectors.map((sec) => {
                const pct = Number.parseFloat(sec.allocation_pct) || 0;
                return (
                  <div key={sec.sector} className="rounded-lg border border-cyan-500/10 bg-[#030e18]/60 p-3">
                    <div className="flex items-center justify-between text-xs font-mono">
                      <span className="font-semibold text-text-primary">{sec.sector}</span>
                      <span className="text-cyan-300 font-bold">{pct.toFixed(1)}%</span>
                    </div>
                    <div className="mt-2 h-1.5 w-full rounded-full bg-cyan-950/40 overflow-hidden">
                      <div
                        className="h-full rounded-full bg-gradient-to-r from-cyan-500 to-[#00FFC2]"
                        style={{ width: `${Math.min(pct, 100)}%` }}
                      />
                    </div>
                    <p className="mt-1 text-right font-mono text-[10px] text-text-secondary">
                      {formatMoney(sec.market_value, currency)}
                    </p>
                  </div>
                );
              })}
            </div>
          ) : (
            <p className="text-xs font-mono text-text-secondary">No sector allocation data available.</p>
          )}

          {/* Cash Allocation */}
          {allocation.cash_balance && Number.parseFloat(allocation.cash_balance) > 0 && (
            <div className="mt-3 rounded-lg border border-emerald-500/20 bg-emerald-950/20 p-3">
              <div className="flex items-center justify-between text-xs font-mono">
                <span className="font-semibold text-emerald-300">Cash Reserves</span>
                <span className="text-emerald-400 font-bold">
                  {formatPercent(allocation.cash_allocation_pct)}
                </span>
              </div>
              <p className="mt-1 text-right font-mono text-[10px] text-emerald-400/80">
                {formatMoney(allocation.cash_balance, currency)}
              </p>
            </div>
          )}
        </div>

        {/* Top Asset Weights */}
        <div>
          <h4 className="text-xs font-mono font-semibold uppercase text-text-secondary mb-3">
            Individual Asset Weights
          </h4>
          {hasHoldings ? (
            <div className="space-y-2.5 max-h-[360px] overflow-y-auto pr-1">
              {allocation.holdings.map((h) => {
                const pct = Number.parseFloat(h.allocation_pct) || 0;
                return (
                  <div
                    key={h.instrument_id}
                    className="flex items-center justify-between rounded-lg border border-cyan-500/10 bg-[#030e18]/40 px-3 py-2 text-xs font-mono"
                  >
                    <div className="flex flex-col">
                      <span className="font-bold text-cyan-300">{h.symbol}</span>
                      <span className="text-[10px] text-text-secondary truncate max-w-[160px]">
                        {h.name}
                      </span>
                    </div>
                    <div className="text-right">
                      <span className="font-bold text-white">{pct.toFixed(2)}%</span>
                      <span className="block text-[10px] text-text-secondary">
                        {formatMoney(h.market_value, currency)}
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>
          ) : (
            <p className="text-xs font-mono text-text-secondary">No holding allocation data available.</p>
          )}
        </div>
      </div>
    </div>
  );
}
