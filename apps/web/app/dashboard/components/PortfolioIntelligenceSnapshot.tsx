"use client";

import React from "react";
import Link from "next/link";
import {
  Briefcase,
  TrendingUp,
  Wallet,
  ArrowUpRight,
  PieChart,
  ShieldCheck,
} from "lucide-react";
import { usePortfolios } from "../../../features/portfolio/hooks/usePortfolios";
import { portfolioApi, type PortfolioSummaryResponse } from "../../../lib/portfolio-api";
import { useQuery } from "@tanstack/react-query";
import { CompanyLogo } from "./CompanyLogo";
import { type StockData, VERIFIED_STOCKS } from "./types";

interface PortfolioIntelligenceSnapshotProps {
  stocks?: StockData[];
}

export const PortfolioIntelligenceSnapshot: React.FC<PortfolioIntelligenceSnapshotProps> = ({ stocks }) => {
  const catalogStocks = stocks && stocks.length > 0 ? stocks : VERIFIED_STOCKS;
  const { data: portfoliosData } = usePortfolios();
  const firstPortfolio = portfoliosData?.items?.[0];

  const { data: summary } = useQuery<PortfolioSummaryResponse>({
    queryKey: ["portfolio", "summary", firstPortfolio?.id],
    queryFn: () => portfolioApi.getSummary(firstPortfolio?.id ?? ""),
    enabled: Boolean(firstPortfolio?.id),
  });

  // Dynamic portfolio intelligence grounded in real user data
  const displayData = React.useMemo(() => {
    if (summary) {
      const totalVal = parseFloat(summary.current_value || summary.total_portfolio_value || "0");
      const totalInv = parseFloat(summary.total_investment || "0");
      const pnl = parseFloat(summary.profit_loss || "0");
      const pnlPct = parseFloat(summary.profit_loss_pct || "0");
      const cash = parseFloat(summary.cash_balance || "0");
      const dailyGain = parseFloat(summary.daily_gain || "0");
      const dailyReturnPct = totalVal > 0 ? (dailyGain / totalVal) * 100 : 0;

      const holdings = (summary.holdings || []).map((h) => {
        const sym = h.symbol || "UNKNOWN";
        const clean = sym.replace(/\.(NS|BO)$/i, "").toUpperCase();
        const matched = catalogStocks.find(
          (s) => s.symbol.toUpperCase() === clean || s.canonicalSymbol.toUpperCase() === sym.toUpperCase()
        );
        return {
          symbol: clean,
          name: matched?.name || h.name || sym,
          shares: parseFloat(h.quantity || "0"),
          currentValue: parseFloat(h.market_value || "0"),
          allocationPct: parseFloat(h.allocation_pct || "0"),
          pnlPct: parseFloat(h.unrealized_gain || "0"),
          branding: matched?.branding,
          logoUrl: matched?.logoUrl ?? null,
          logoBg: matched?.logoBg ?? null,
          logoPadding: matched?.logoPadding ?? null,
        };
      });

      const equityVal = holdings.reduce((acc, h) => acc + h.currentValue, 0);
      const totalDenominator = equityVal + Math.max(0, cash);
      const equityPct = totalDenominator > 0 ? (equityVal / totalDenominator) * 100 : 0;
      const cashPct = totalDenominator > 0 ? (Math.max(0, cash) / totalDenominator) * 100 : (cash > 0 ? 100 : 0);

      return {
        totalValue: totalVal,
        investedCapital: totalInv,
        pnl,
        pnlPct,
        dailyReturn: dailyGain,
        dailyReturnPct,
        cashBalance: cash,
        holdings: holdings.slice(0, 4),
        allocation: {
          equity: Number(equityPct.toFixed(1)),
          cash: Number(cashPct.toFixed(1)),
          etf: 0.0,
        },
      };
    }

    if (portfoliosData && portfoliosData.items && portfoliosData.items.length === 0) {
      return {
        totalValue: 0,
        investedCapital: 0,
        pnl: 0,
        pnlPct: 0,
        dailyReturn: 0,
        dailyReturnPct: 0,
        cashBalance: 0,
        holdings: [],
        allocation: {
          equity: 0.0,
          cash: 0.0,
          etf: 0.0,
        },
      };
    }

    // Baseline paper portfolio structure when first initializing
    return {
      totalValue: 0,
      investedCapital: 0,
      pnl: 0,
      pnlPct: 0,
      dailyReturn: 0,
      dailyReturnPct: 0,
      cashBalance: 0,
      holdings: [],
      allocation: {
        equity: 0.0,
        cash: 0.0,
        etf: 0.0,
      },
    };
  }, [summary, portfoliosData, catalogStocks]);

  return (
    <div
      className="relative rounded-2xl border border-slate-200 dark:border-cyan-500/20 bg-white dark:bg-gradient-to-b dark:from-[#03111e]/90 dark:via-[#020b14]/95 dark:to-[#01080e]/95 p-6 backdrop-blur-2xl shadow-[0_4px_20px_-2px_rgba(15,23,42,0.06),0_1px_3px_rgba(15,23,42,0.04)] dark:shadow-[0_8px_32px_rgba(0,0,0,0.6),0_0_24px_rgba(0,240,255,0.06)] flex flex-col justify-between transition-all"
      data-testid="portfolio-intelligence-snapshot"
    >
      <div>
        {/* Top Header */}
        <div className="flex items-center justify-between pb-4 border-b border-slate-100 dark:border-cyan-500/15">
          <div className="flex items-center gap-3">
            <div className="h-10 w-10 rounded-xl bg-emerald-50 dark:bg-emerald-500/10 border border-emerald-200 dark:border-emerald-500/30 flex items-center justify-center text-emerald-600 dark:text-emerald-400 shadow-sm dark:shadow-[0_0_15px_rgba(16,185,129,0.2)]">
              <Briefcase className="h-5 w-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-base font-semibold tracking-tight text-slate-900 dark:text-white">
                  Portfolio Intelligence
                </h3>
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-mono font-medium bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-500/30">
                  <ShieldCheck className="h-2.5 w-2.5" /> SECURE
                </span>
              </div>
              <p className="text-xs text-slate-500 dark:text-text-secondary mt-0.5">
                {firstPortfolio?.name || "Paper Trading Portfolio"} • Quoted Valuation
              </p>
            </div>
          </div>

          <Link
            href="/dashboard/portfolios"
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium text-cyan-800 dark:text-cyan-300 bg-cyan-50 dark:bg-cyan-950/30 hover:bg-cyan-100 dark:hover:bg-cyan-900/40 border border-cyan-200 dark:border-cyan-500/30 transition-all group"
          >
            <span>Portfolios</span>
            <ArrowUpRight className="h-3 w-3 text-cyan-600 dark:text-cyan-400 group-hover:translate-x-0.5 transition-transform" />
          </Link>
        </div>

        {/* Primary Metrics Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-4">
          <div className="p-3 rounded-xl bg-slate-50 dark:bg-[#041422]/60 border border-slate-200 dark:border-cyan-500/15">
            <div className="text-[10px] font-mono uppercase text-slate-500 dark:text-text-secondary">Valuation</div>
            <div className="text-base sm:text-lg font-mono font-bold text-slate-900 dark:text-white mt-1">
              ₹{displayData.totalValue.toLocaleString("en-IN", { maximumFractionDigits: 0 })}
            </div>
            <div className="text-[11px] font-mono text-slate-500 dark:text-text-secondary/70 mt-0.5">
              Cost: ₹{displayData.investedCapital.toLocaleString("en-IN", { maximumFractionDigits: 0 })}
            </div>
          </div>

          <div className="p-3 rounded-xl bg-slate-50 dark:bg-[#041422]/60 border border-slate-200 dark:border-cyan-500/15">
            <div className="text-[10px] font-mono uppercase text-slate-500 dark:text-text-secondary">Unrealized P&amp;L</div>
            <div className="text-base sm:text-lg font-mono font-bold text-emerald-600 dark:text-emerald-400 mt-1 flex items-center gap-1">
              +₹{displayData.pnl.toLocaleString("en-IN", { maximumFractionDigits: 0 })}
            </div>
            <div className="text-[11px] font-mono text-emerald-600 dark:text-emerald-400/90 font-medium mt-0.5">
              +{displayData.pnlPct.toFixed(2)}% All-Time
            </div>
          </div>

          <div className="p-3 rounded-xl bg-slate-50 dark:bg-[#041422]/60 border border-slate-200 dark:border-cyan-500/15">
            <div className="text-[10px] font-mono uppercase text-slate-500 dark:text-text-secondary">Daily Return</div>
            <div className="text-base sm:text-lg font-mono font-bold text-emerald-600 dark:text-emerald-400 mt-1 flex items-center gap-1">
              <TrendingUp className="h-3.5 w-3.5" />
              +₹{displayData.dailyReturn.toLocaleString("en-IN", { maximumFractionDigits: 0 })}
            </div>
            <div className="text-[11px] font-mono text-emerald-600 dark:text-emerald-400/90 font-medium mt-0.5">
              +{displayData.dailyReturnPct.toFixed(2)}% Today
            </div>
          </div>

          <div className="p-3 rounded-xl bg-slate-50 dark:bg-[#041422]/60 border border-slate-200 dark:border-cyan-500/15">
            <div className="text-[10px] font-mono uppercase text-slate-500 dark:text-text-secondary">Available Cash</div>
            <div className="text-base sm:text-lg font-mono font-bold text-slate-900 dark:text-white mt-1 flex items-center gap-1">
              <Wallet className="h-3.5 w-3.5 text-cyan-600 dark:text-cyan-400" />
              ₹{displayData.cashBalance.toLocaleString("en-IN", { maximumFractionDigits: 0 })}
            </div>
            <div className="text-[11px] font-mono text-slate-500 dark:text-text-secondary mt-0.5">
              {displayData.allocation.cash.toFixed(1)}% Liquidity
            </div>
          </div>
        </div>

        {/* Asset Allocation Mini-Bar */}
        <div className="mt-4 p-3 rounded-xl bg-slate-50 dark:bg-[#041422]/60 border border-slate-200 dark:border-cyan-500/15">
          <div className="flex items-center justify-between text-xs mb-2">
            <span className="text-[11px] font-mono uppercase text-slate-600 dark:text-text-secondary flex items-center gap-1.5">
              <PieChart className="h-3 w-3 text-cyan-600 dark:text-cyan-400" /> Asset Allocation
            </span>
            <div className="flex items-center gap-3 text-[10px] font-mono">
              <span className="flex items-center gap-1 text-cyan-700 dark:text-cyan-300">
                <span className="h-2 w-2 rounded-full bg-cyan-500 dark:bg-cyan-400" /> Equity ({displayData.allocation.equity}%)
              </span>
              <span className="flex items-center gap-1 text-emerald-700 dark:text-emerald-300">
                <span className="h-2 w-2 rounded-full bg-emerald-500 dark:bg-emerald-400" /> Cash ({displayData.allocation.cash}%)
              </span>
              <span className="flex items-center gap-1 text-indigo-700 dark:text-indigo-300">
                <span className="h-2 w-2 rounded-full bg-indigo-500 dark:bg-indigo-400" /> ETF ({displayData.allocation.etf}%)
              </span>
            </div>
          </div>

          {/* Stacked bar */}
          <div className="h-2.5 w-full rounded-full overflow-hidden flex bg-slate-200/70 dark:bg-[#020b14] p-0.5 border border-slate-200 dark:border-cyan-500/20">
            <div
              className="h-full bg-cyan-500 dark:bg-cyan-400 rounded-l-full transition-all duration-700 shadow-sm dark:shadow-[0_0_8px_rgba(0,240,255,0.4)]"
              style={{ width: `${displayData.allocation.equity}%` }}
              title={`Equity: ${displayData.allocation.equity}%`}
            />
            <div
              className="h-full bg-emerald-500 dark:bg-emerald-400 transition-all duration-700 shadow-sm dark:shadow-[0_0_8px_rgba(16,185,129,0.4)]"
              style={{ width: `${displayData.allocation.cash}%` }}
              title={`Cash: ${displayData.allocation.cash}%`}
            />
            <div
              className="h-full bg-indigo-500 dark:bg-indigo-400 rounded-r-full transition-all duration-700 shadow-sm dark:shadow-[0_0_8px_rgba(129,140,248,0.4)]"
              style={{ width: `${displayData.allocation.etf}%` }}
              title={`ETF / Debt: ${displayData.allocation.etf}%`}
            />
          </div>
        </div>

        {/* Top Holdings Mini-Table */}
        <div className="mt-4">
          <div className="text-[11px] font-mono tracking-wider uppercase text-slate-500 dark:text-text-secondary mb-2 flex items-center justify-between">
            <span>Core Active Holdings</span>
            <span>Weight &amp; Value</span>
          </div>

          {displayData.holdings.length > 0 ? (
            <div className="space-y-1.5">
              {displayData.holdings.map((holding) => (
                <div
                  key={holding.symbol}
                  className="flex items-center justify-between p-2 rounded-xl bg-slate-50 dark:bg-[#041422]/50 border border-slate-200 dark:border-cyan-500/10 text-xs hover:border-cyan-500/30 transition-colors"
                >
                  <div className="flex items-center gap-2.5">
                    <CompanyLogo
                      symbol={holding.symbol}
                      name={holding.name}
                      branding={holding.branding}
                      logoUrl={holding.logoUrl}
                      logoBg={holding.logoBg}
                      logoPadding={holding.logoPadding}
                      size="sm"
                    />
                    <div>
                      <div className="font-bold text-slate-900 dark:text-white text-xs">{holding.symbol}</div>
                      <div className="text-[10px] text-slate-500 dark:text-text-secondary">{holding.shares} shares</div>
                    </div>
                  </div>

                  <div className="text-right font-mono">
                    <div className="font-bold text-slate-900 dark:text-white text-xs">
                      ₹{holding.currentValue.toLocaleString("en-IN", { maximumFractionDigits: 0 })}
                    </div>
                    <div className="text-[10px] font-medium text-emerald-600 dark:text-emerald-400">
                      +{holding.pnlPct.toFixed(1)}% ({holding.allocationPct.toFixed(1)}%)
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="rounded-xl border border-dashed border-slate-200 dark:border-cyan-500/15 p-4 text-center">
              <p className="text-xs font-mono text-slate-500 dark:text-text-secondary">
                No active positions recorded. Open a paper trading portfolio to track asset allocations.
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Footer quick action bar */}
      <div className="mt-4 pt-3.5 border-t border-slate-100 dark:border-cyan-500/15 flex items-center justify-between text-xs">
        <span className="text-[11px] text-slate-500 dark:text-text-secondary">
          Rebalanced via RealPriceProvider
        </span>
        <Link
          href="/dashboard/portfolios"
          className="inline-flex items-center gap-1 font-medium text-cyan-700 dark:text-cyan-400 hover:underline text-xs"
        >
          View Full Breakdown <ArrowUpRight className="h-3.5 w-3.5" />
        </Link>
      </div>
    </div>
  );
};
