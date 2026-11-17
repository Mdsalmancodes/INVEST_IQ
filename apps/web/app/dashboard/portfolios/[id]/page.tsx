"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { AddTransactionDialog } from "../../../../features/portfolio/components/AddTransactionDialog";
import { DepositCashDialog } from "../../../../features/portfolio/components/DepositCashDialog";
import { PortfolioPerformanceChart } from "../../../../features/portfolio/components/PortfolioPerformanceChart";
import { HoldingsTable } from "../../../../features/portfolio/components/HoldingsTable";
import { PortfolioAllocationView } from "../../../../features/portfolio/components/PortfolioAllocationView";
import { PortfolioAnalyticsView } from "../../../../features/portfolio/components/PortfolioAnalyticsView";
import { PortfolioSummaryCards } from "../../../../features/portfolio/components/PortfolioSummaryCards";
import { TransactionHistory } from "../../../../features/portfolio/components/TransactionHistory";
import { usePortfolio } from "../../../../features/portfolio/hooks/usePortfolios";
import { useAuthStore } from "../../../../store/auth-store";

/**
 * Portfolio detail dashboard — Cybernetic Dark Teal & Cyan edition.
 */
export default function PortfolioDetailPage() {
  const router = useRouter();
  const params = useParams<{ id: string }>();
  const portfolioId = params.id;

  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const isBootstrapping = useAuthStore((state) => state.isBootstrapping);

  const {
    data: portfolio,
    isLoading,
    isError,
    error,
  } = usePortfolio(portfolioId);

  const [isAddTransactionOpen, setIsAddTransactionOpen] = useState(false);
  const [isDepositCashOpen, setIsDepositCashOpen] = useState(false);

  useEffect(() => {
    if (!isBootstrapping && !isAuthenticated) {
      router.replace(
        `/login?redirectTo=%2Fdashboard%2Fportfolios%2F${portfolioId}`
      );
    }
  }, [isAuthenticated, isBootstrapping, router, portfolioId]);

  if (isBootstrapping || !isAuthenticated) {
    return null;
  }

  return (
    <main className="min-h-screen bg-background px-4 sm:px-6 py-8">
      <div className="mx-auto max-w-7xl space-y-6">
        {/* Header HUD */}
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-cyan-500/15 pb-4">
          <div>
            <Link
              href="/dashboard/portfolios"
              className="inline-flex items-center gap-1.5 font-mono text-xs text-cyan-400 hover:text-cyan-300 transition-colors"
            >
              ← Return to Portfolios
            </Link>

            {isLoading && (
              <p className="mt-2 text-2xl font-bold font-mono text-text-primary animate-pulse">
                Syncing Portfolio Data…
              </p>
            )}

            {isError && (
              <p role="alert" className="mt-2 text-sm font-mono text-red-400">
                Failed to load portfolio{error instanceof Error ? `: ${error.message}` : "."}
              </p>
            )}

            {portfolio && (
              <div className="mt-1 flex items-baseline gap-3">
                <h1 className="text-2xl sm:text-3xl font-black tracking-tight text-white">
                  {portfolio.name}
                </h1>
                <span className="rounded-full border border-cyan-500/20 bg-cyan-950/30 px-3 py-0.5 text-xs font-mono text-cyan-300">
                  {portfolio.base_currency} · {portfolio.is_paper ? "Paper Simulation" : "Live Trading"}
                </span>
              </div>
            )}
          </div>

          <div className="flex items-center gap-2.5">
            <button
              type="button"
              onClick={() => setIsDepositCashOpen(true)}
              className="rounded-xl border border-emerald-500/30 bg-emerald-500/15 px-4 py-2.5 text-xs font-mono font-bold text-emerald-300 shadow-[0_0_15px_rgba(16,185,129,0.2)] transition-all hover:bg-emerald-500/25 hover:border-emerald-400"
            >
              + Deposit Virtual Cash
            </button>
            <button
              type="button"
              onClick={() => setIsAddTransactionOpen(true)}
              className="rounded-xl border border-cyan-500/30 bg-cyan-500/15 px-5 py-2.5 text-xs font-mono font-bold text-cyan-300 shadow-[0_0_15px_rgba(0,240,255,0.2)] transition-all hover:bg-cyan-500/25 hover:border-cyan-400 hover:shadow-[0_0_20px_rgba(0,240,255,0.35)]"
            >
              + Record Transaction
            </button>
          </div>
        </div>

        {portfolio && (
          <div className="flex flex-col gap-6">
            {/* Top Headline Telemetry Cards */}
            <PortfolioSummaryCards
              portfolioId={portfolioId}
              currency={portfolio.base_currency}
            />

            {/* Genuine Portfolio Performance Curve & NAV Telemetry */}
            <PortfolioPerformanceChart
              portfolioId={portfolioId}
              portfolioName={portfolio.name}
              currency={portfolio.base_currency}
            />

            {/* Quantitative Risk Analytics & AI Recommendations */}
            <PortfolioAnalyticsView portfolioId={portfolioId} />

            {/* Real Portfolio Allocation & Concentration */}
            <PortfolioAllocationView
              portfolioId={portfolioId}
              currency={portfolio.base_currency}
            />

            {/* Holdings Table */}
            <div className="rounded-2xl border border-cyan-500/20 bg-[#061521]/75 backdrop-blur-xl p-5 sm:p-6 shadow-xl">
              <h3 className="mb-4 text-xs font-mono uppercase tracking-widest text-cyan-400">
                Current Asset Allocations & Holdings
              </h3>
              <HoldingsTable
                portfolioId={portfolioId}
                currency={portfolio.base_currency}
              />
            </div>

            {/* Transaction History */}
            <div className="rounded-2xl border border-cyan-500/20 bg-[#061521]/75 backdrop-blur-xl p-5 sm:p-6 shadow-xl">
              <h3 className="mb-4 text-xs font-mono uppercase tracking-widest text-cyan-400">
                Execution & Transaction Ledger
              </h3>
              <TransactionHistory
                portfolioId={portfolioId}
                currency={portfolio.base_currency}
              />
            </div>
          </div>
        )}
      </div>

      <AddTransactionDialog
        portfolioId={portfolioId}
        isOpen={isAddTransactionOpen}
        onClose={() => setIsAddTransactionOpen(false)}
      />

      {portfolio && (
        <DepositCashDialog
          portfolioId={portfolioId}
          isOpen={isDepositCashOpen}
          onClose={() => setIsDepositCashOpen(false)}
          currency={portfolio.base_currency}
        />
      )}
    </main>
  );
}