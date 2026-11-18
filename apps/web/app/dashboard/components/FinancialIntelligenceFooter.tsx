"use client";

import React from "react";
import { ShieldCheck, Cpu, Clock, Info, Server } from "lucide-react";

import {
  APP_BRAND_TERMINAL_LABEL,
  APP_VERSION_TAG,
} from "../../../lib/app-version";

export const FinancialIntelligenceFooter: React.FC = () => {
  return (
    <footer
      className="mt-8 pt-5 pb-8 border-t border-slate-200 dark:border-cyan-500/15 text-xs text-slate-500 dark:text-text-secondary flex flex-col gap-4"
      data-testid="financial-intelligence-footer"
    >
      {/* Telemetry pill bar */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2 text-[11px] font-mono">
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-xl bg-cyan-50 dark:bg-cyan-950/40 border border-cyan-200 dark:border-cyan-500/20 text-cyan-800 dark:text-cyan-300">
            <Cpu className="h-3.5 w-3.5 text-cyan-600 dark:text-cyan-400" /> Hybrid Engine {APP_VERSION_TAG}
          </span>
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-xl bg-emerald-50 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-500/20 text-emerald-700 dark:text-emerald-400">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-500 dark:bg-emerald-400 animate-pulse" /> Telemetry: Synchronized
          </span>
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-xl bg-slate-50 dark:bg-[#041422]/60 border border-slate-200 dark:border-cyan-500/15 text-slate-600 dark:text-text-secondary">
            <Clock className="h-3 w-3 text-cyan-600 dark:text-cyan-400" /> Cache TTL: 30s (In-Memory L1)
          </span>
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-xl bg-indigo-50 dark:bg-indigo-950/30 border border-indigo-200 dark:border-indigo-500/20 text-indigo-700 dark:text-indigo-300">
            <ShieldCheck className="h-3 w-3 text-indigo-600 dark:text-indigo-400" /> Zero Lookahead Temporal Model
          </span>
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-xl bg-slate-50 dark:bg-[#041422]/60 border border-slate-200 dark:border-cyan-500/15 text-slate-600 dark:text-text-secondary">
            <Server className="h-3 w-3 text-cyan-600 dark:text-cyan-400" /> API Gateway: Core API v1.0
          </span>
        </div>

        <div className="text-[11px] font-mono text-slate-400 dark:text-text-secondary/70">
          {APP_BRAND_TERMINAL_LABEL} • Clean Layered Architecture
        </div>
      </div>

      {/* Disclaimers & Regulatory Notices */}
      <div className="p-4 rounded-xl bg-slate-50 dark:bg-[#03111e]/60 border border-slate-200 dark:border-cyan-500/15 text-[11px] leading-relaxed text-slate-600 dark:text-text-secondary/80 flex items-start gap-3">
        <Info className="h-4 w-4 text-cyan-600 dark:text-cyan-400 shrink-0 mt-0.5" />
        <div>
          <span className="font-semibold text-slate-900 dark:text-white">Institutional Quantitative Disclosure:</span>{" "}
          INVEST IQ provides algorithmic decision-support models synthesizing machine learning (LSTM, ARIMA, Random Forest, XGBoost) and natural language sentiment (FinBERT). Market feeds are ingested through standardized exchange adapters. Forecasts, model confidence indicators, and consensus scores are calculated for research and analytical demonstration purposes and do not constitute registered investment advice. Backtested metrics do not guarantee future returns.
        </div>
      </div>
    </footer>
  );
};
