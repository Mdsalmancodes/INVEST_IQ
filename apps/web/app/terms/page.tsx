import React from "react";
import Link from "next/link";
import { ShieldCheck, ArrowLeft, FileText, AlertTriangle } from "lucide-react";

import {
  APP_BRAND_TERMINAL_LABEL,
  APP_VERSION,
} from "../../lib/app-version";

export const metadata = {
  title: `Terms of Service | ${APP_BRAND_TERMINAL_LABEL}`,
  description: "Terms of Service and Simulated Trading Platform Agreement for INVEST IQ",
};

export default function TermsPage() {
  return (
    <main className="min-h-screen bg-[#02070D] text-slate-200 px-4 py-12 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-4xl space-y-8">
        {/* Navigation & Header */}
        <div className="flex items-center justify-between border-b border-cyan-500/20 pb-6">
          <Link
            href="/"
            className="inline-flex items-center gap-2 text-xs font-mono text-cyan-400 hover:text-cyan-300 transition-colors"
          >
            <ArrowLeft className="h-4 w-4" />
            <span>Return to Platform</span>
          </Link>

          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-mono bg-cyan-950/60 text-cyan-300 border border-cyan-500/30">
            <ShieldCheck className="h-3.5 w-3.5" /> Effective Version {APP_VERSION}
          </span>
        </div>

        <div className="space-y-3">
          <div className="inline-flex items-center gap-2 text-xs font-mono uppercase text-cyan-400 tracking-widest">
            <FileText className="h-4 w-4" /> Legal & Regulatory Agreement
          </div>
          <h1 className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight">
            Terms of Service &amp; Usage Protocol
          </h1>
          <p className="text-sm font-mono text-slate-400">
            Last Updated: November 2026 · Academic Research &amp; Simulated Quantitative Analytics
          </p>
        </div>

        {/* Highlighted Analytical Risk Notice */}
        <div className="rounded-2xl border border-amber-500/30 bg-amber-950/20 p-5 sm:p-6 backdrop-blur-md space-y-2">
          <div className="flex items-center gap-2 text-amber-400 font-mono text-sm font-bold">
            <AlertTriangle className="h-5 w-5 shrink-0" />
            <span>Important Research &amp; Paper Trading Disclosure</span>
          </div>
          <p className="text-xs leading-relaxed text-amber-200/90 font-mono">
            INVEST IQ is an algorithmic investment intelligence, research, and simulated paper-trading platform.
            All trade executions, cash balances, deposits, withdrawals, and portfolio holdings represent virtual
            paper transactions within an isolated sandboxed environment. INVEST IQ does not execute live financial
            orders on regulated securities exchanges and does not provide certified personalized investment advice.
          </p>
        </div>

        {/* Detailed Sections */}
        <div className="space-y-6 text-sm text-slate-300 leading-relaxed font-sans">
          <section className="rounded-2xl border border-slate-800 bg-[#061521]/60 p-6 space-y-3">
            <h2 className="text-lg font-bold text-white font-mono">1. Acceptance of Terms</h2>
            <p>
              By accessing, registering an account on, or utilizing the INVEST IQ platform, you acknowledge that you
              have read, understood, and agreed to be legally bound by these Terms of Service. If you do not agree with
              any portion of these terms, you must refrain from using the platform and API endpoints.
            </p>
          </section>

          <section className="rounded-2xl border border-slate-800 bg-[#061521]/60 p-6 space-y-3">
            <h2 className="text-lg font-bold text-white font-mono">2. AI Models &amp; Quantitative Forecasts</h2>
            <p>
              The platform utilizes a hybrid machine learning consensus architecture comprising XGBoost, Random Forest,
              LSTM neural networks, ARIMA time-series models, and FinBERT natural language sentiment analysis.
            </p>
            <p>
              Machine learning predictions, consensus probabilities, price forecast bounds, and TreeSHAP explainability
              attributions are generated automatically for analytical demonstration and historical walk-forward
              evaluation. Past model performance and backtest metrics do not guarantee future market returns.
            </p>
          </section>

          <section className="rounded-2xl border border-slate-800 bg-[#061521]/60 p-6 space-y-3">
            <h2 className="text-lg font-bold text-white font-mono">3. Paper Trading &amp; Portfolio Mechanics</h2>
            <p>
              Accounts are provisioned for paper trading. Cash balances and capital deposits are simulated.
              Users agree to strictly long-only trading rules requiring adequate virtual cash balances prior to order
              execution. Overselling and unauthorized leverage are restricted by institutional validation invariants.
            </p>
          </section>

          <section className="rounded-2xl border border-slate-800 bg-[#061521]/60 p-6 space-y-3">
            <h2 className="text-lg font-bold text-white font-mono">4. Account Security &amp; Credentials</h2>
            <p>
              Users are responsible for maintaining the confidentiality of their credentials and session tokens.
              INVEST IQ enforces argon2id password hashing, automated brute-force rate-limiting, and single-use
              time-expiring cryptographic tokens for password reset and email verification workflows.
            </p>
          </section>

          <section className="rounded-2xl border border-slate-800 bg-[#061521]/60 p-6 space-y-3">
            <h2 className="text-lg font-bold text-white font-mono">5. Intellectual Property &amp; Architecture</h2>
            <p>
              The software architecture, neural models, decision engines, algorithmic pipelines, and UI designs
              are proprietary intellectual property developed under the INVEST IQ monorepo engineering standards.
            </p>
          </section>
        </div>

        {/* Footer */}
        <div className="border-t border-cyan-500/20 pt-6 text-center text-xs font-mono text-slate-500">
          © {new Date().getFullYear()} {APP_BRAND_TERMINAL_LABEL}. All rights reserved. Built for institutional quantitative intelligence.
        </div>
      </div>
    </main>
  );
}

