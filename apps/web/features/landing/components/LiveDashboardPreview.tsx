"use client";

import { motion } from "motion/react";
import { APP_BRAND_TERMINAL_LABEL } from "../../../lib/app-version";
import { CyberMarketChart } from "../../portfolio/components/CyberMarketChart";

/**
 * LiveDashboardPreview — Cybernetic Dark Teal & Cyan edition.
 * Showcases the futuristic terminal, live candlestick chart, and real-time telemetry.
 */
const HOLDINGS = [
  { symbol: "NVDA", name: "Nvidia Corp", value: "$48,920.00", change: "+4.6%", positive: true, share: "33%" },
  { symbol: "AAPL", name: "Apple Inc", value: "$36,410.50", change: "+1.8%", positive: true, share: "25%" },
  { symbol: "MSFT", name: "Microsoft Corp", value: "$32,150.20", change: "+2.1%", positive: true, share: "22%" },
  { symbol: "TSLA", name: "Tesla Inc", value: "$18,809.70", change: "-1.2%", positive: false, share: "13%" },
] as const;

export function LiveDashboardPreview() {
  return (
    <section id="dashboard-preview" className="relative px-4 py-24 overflow-hidden">
      {/* Ambient background glow */}
      <div className="pointer-events-none absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 h-[500px] w-[800px] rounded-full bg-cyan-500/10 blur-[120px]" />

      <div className="relative mx-auto max-w-6xl">
        <div className="mb-14 text-center">
          <div className="inline-flex items-center gap-2 rounded-full border border-cyan-500/30 bg-cyan-950/40 px-4 py-1.5 text-xs font-mono text-cyan-300 backdrop-blur-md mb-4 shadow-[0_0_15px_rgba(0,240,255,0.2)]">
            <span className="h-1.5 w-1.5 rounded-full bg-[#00FFC2] animate-pulse" />
            LIVE MARKET INTELLIGENCE
          </div>

          <h2 className="text-3xl sm:text-5xl font-black tracking-tight text-white">
            Your portfolio, engineered for the{" "}
            <span className="bg-gradient-to-r from-cyan-400 via-[#00FFC2] to-cyan-300 bg-clip-text text-transparent">
              quantum era
            </span>
          </h2>
          <p className="mx-auto mt-4 max-w-2xl text-text-secondary text-base">
            Real-time multi-model valuation, automated risk signals, and live streaming candlestick indicators — all within one dark cybernetic HUD.
          </p>
        </div>

        <motion.div
          initial={{ opacity: 0, y: 40 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: "-80px" }}
          transition={{ duration: 0.7, ease: "easeOut" }}
          className="relative rounded-3xl border border-cyan-500/25 bg-[#030d17]/90 backdrop-blur-2xl p-4 sm:p-8 shadow-[0_0_50px_rgba(0,0,0,0.8),0_0_30px_rgba(0,240,255,0.12)]"
        >
          {/* Top highlight bar */}
          <div className="absolute top-0 left-0 right-0 h-[2px] bg-gradient-to-r from-transparent via-cyan-400 to-transparent" />

          {/* Terminal Window Header */}
          <div className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-cyan-500/15 pb-4">
            <div className="flex items-center gap-3">
              <div className="flex items-center gap-1.5">
                <span className="h-3 w-3 rounded-full bg-red-500/80 border border-red-400/50" />
                <span className="h-3 w-3 rounded-full bg-yellow-500/80 border border-yellow-400/50" />
                <span className="h-3 w-3 rounded-full bg-emerald-500/80 border border-emerald-400/50" />
              </div>
              <span className="font-mono text-xs text-text-secondary uppercase">
                {APP_BRAND_TERMINAL_LABEL} // ILLUSTRATIVE PREVIEW (SIMULATED DATA)
              </span>
            </div>

            <div className="flex items-center gap-4 font-mono text-xs">
              <span className="flex items-center gap-1.5 text-emerald-400">
                <span className="h-2 w-2 rounded-full bg-emerald-400 animate-ping" />
                SIMULATED PREVIEW
              </span>
              <span className="hidden sm:inline text-text-secondary text-[10px]">
                DEMO PURPOSE ONLY
              </span>
            </div>
          </div>

          {/* Top Metrics Row */}
          <div className="mb-8 grid grid-cols-1 gap-4 sm:grid-cols-3">
            <div className="rounded-xl border border-cyan-500/15 bg-[#061521]/70 p-4">
              <span className="text-xs font-mono text-text-secondary">SAMPLE PORTFOLIO VALUATION</span>
              <div className="mt-1 flex items-baseline gap-2">
                <span className="text-2xl sm:text-3xl font-bold font-mono text-white">$136,290.40</span>
                <span className="text-xs font-mono font-semibold text-[#00FFC2]">+14.2%</span>
              </div>
              <p className="mt-1 text-[10px] font-mono text-text-secondary">Illustrative simulated paper account</p>
            </div>

            <div className="rounded-xl border border-cyan-500/15 bg-[#061521]/70 p-4">
              <span className="text-xs font-mono text-text-secondary">STRATEGY SHARPE RATIO</span>
              <div className="mt-1 flex items-baseline gap-2">
                <span className="text-2xl sm:text-3xl font-bold font-mono text-cyan-300">2.84</span>
                <span className="text-xs font-mono text-text-secondary">Simulated</span>
              </div>
              <p className="mt-1 text-[10px] font-mono text-text-secondary">Hypothetical walk-forward simulation</p>
            </div>

            <div className="rounded-xl border border-cyan-500/15 bg-[#061521]/70 p-4">
              <span className="text-xs font-mono text-text-secondary">SIMULATED DAILY RETURN</span>
              <div className="mt-1 flex items-baseline gap-2">
                <span className="text-2xl sm:text-3xl font-bold font-mono text-[#00FFC2]">+$3,420.80</span>
                <span className="text-xs font-mono font-semibold text-[#00FFC2]">+2.57%</span>
              </div>
              <p className="mt-1 text-[10px] font-mono text-text-secondary">Hypothetical backtest observation</p>
            </div>
          </div>

          {/* Interactive Candlestick & Wave Chart Preview */}
          <CyberMarketChart
            title="Simulated Portfolio Trajectory (Illustrative Preview)"
            symbol="SIM-DEMO"
            basePrice={4180.50}
          />

          {/* Holdings Breakdown */}
          <div className="mt-6 rounded-2xl border border-cyan-500/15 bg-[#061521]/60 p-5">
            <h4 className="text-xs font-mono uppercase tracking-widest text-cyan-400 mb-3">
              Top Active Positions
            </h4>

            <div className="flex flex-col gap-2">
              {HOLDINGS.map((holding, i) => (
                <motion.div
                  key={holding.symbol}
                  initial={{ opacity: 0, x: -12 }}
                  whileInView={{ opacity: 1, x: 0 }}
                  viewport={{ once: true }}
                  transition={{ duration: 0.35, delay: 0.1 + i * 0.05 }}
                  className="flex items-center justify-between rounded-xl border border-cyan-500/10 bg-[#02070D]/70 px-4 py-3 hover:border-cyan-400/30 hover:bg-cyan-500/5 transition-all"
                >
                  <div className="flex items-center gap-3">
                    <span className="rounded border border-cyan-500/20 bg-cyan-950/40 px-2.5 py-1 font-mono text-xs font-bold text-cyan-300">
                      {holding.symbol}
                    </span>
                    <span className="text-sm font-medium text-text-primary hidden sm:inline">
                      {holding.name}
                    </span>
                  </div>

                  <div className="flex items-center gap-6 font-mono text-sm">
                    <span className="text-xs text-text-secondary hidden md:inline">
                      Alloc: {holding.share}
                    </span>
                    <span className="font-bold text-white">{holding.value}</span>
                    <span
                      className={`text-xs font-semibold ${
                        holding.positive ? "text-[#00FFC2]" : "text-[#FF3366]"
                      }`}
                    >
                      {holding.change}
                    </span>
                  </div>
                </motion.div>
              ))}
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
