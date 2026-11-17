"use client";

import { Card } from "@investiq/ui";
import { motion } from "motion/react";

/**
 * PlatformCapabilities — highlights the core architectural capabilities of INVEST IQ
 * as an institutional-grade investment research and paper-trading platform.
 */
const CAPABILITIES = [
  {
    title: "Hybrid Machine Learning Consensus",
    category: "Quantitative AI Engine",
    description:
      "Combines XGBoost (35%), Random Forest (30%), LSTM (20%), and ARIMA (15%) with strict probability delta gating (+-0.10) to guard against overconfidence and reduce false signals.",
    badge: "Consensus Architecture",
  },
  {
    title: "Institutional Risk & Portfolio Telemetry",
    category: "Portfolio Analytics",
    description:
      "Calculates Historical & Parametric Value-at-Risk (VaR), Conditional VaR (Expected Shortfall), Sharpe & Sortino ratios, and concentration metrics (HHI) for long-only portfolios.",
    badge: "Risk Intelligence",
  },
  {
    title: "Simulated Paper Trading & Walk-Forward Validation",
    category: "Execution & Backtesting",
    description:
      "Strict cash-funded simulation with transaction costs and zero lookahead bias. Evaluates historical out-of-sample walk-forward predictions against naive baselines.",
    badge: "Validated Environment",
  },
] as const;

export function Testimonials() {
  return (
    <section id="capabilities" className="px-4 py-20">
      <div className="mx-auto max-w-6xl">
        <div className="mb-12 text-center">
          <h2 className="text-3xl font-bold text-text-primary sm:text-4xl">
            Platform Capabilities & Architectural Pillars
          </h2>
          <p className="mx-auto mt-3 max-w-2xl text-text-secondary">
            Engineered for rigorous, scientifically grounded quantitative research and risk-managed paper trading.
          </p>
        </div>

        <div className="grid gap-5 md:grid-cols-3">
          {CAPABILITIES.map((cap, i) => (
            <motion.div
              key={cap.title}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-60px" }}
              transition={{ duration: 0.5, delay: i * 0.1 }}
            >
              <Card className="flex h-full flex-col justify-between p-6">
                <div>
                  <div className="flex items-center justify-between mb-3">
                    <span className="text-xs font-mono text-cyan-400 font-semibold">{cap.category}</span>
                    <span className="rounded-full bg-primary/10 px-2.5 py-0.5 text-[11px] font-mono text-primary border border-primary/20">
                      {cap.badge}
                    </span>
                  </div>
                  <h3 className="text-lg font-bold text-text-primary mb-2">{cap.title}</h3>
                  <p className="text-sm text-text-secondary leading-relaxed">{cap.description}</p>
                </div>
                <div className="mt-5 border-t border-primary-100/40 pt-3">
                  <span className="text-xs font-mono text-[#00FFC2] font-semibold">
                    ✓ Verified In Monorepo
                  </span>
                </div>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
