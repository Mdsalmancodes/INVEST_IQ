"use client";

import React, { useEffect } from "react";
import {
  Cpu,
  ShieldCheck,
  AlertTriangle,
  Info,
} from "lucide-react";
import { useQueryClient } from "@tanstack/react-query";

import { useRecommendation, aiKeys } from "../hooks/useAi";
import { formatCurrency, resolveCurrency } from "../../../lib/currency";
import { useRealtimeConnection } from "../../realtime/hooks/useRealtimeConnection";

export interface AiConsensusPanelProps {
  symbol: string;
}

const VERDICT_THEMES: Record<
  string,
  { bg: string; text: string; border: string; glow: string; badgeBg: string }
> = {
  buy: {
    bg: "bg-emerald-950/20",
    text: "text-[#00DFA2]",
    border: "border-emerald-500/40",
    glow: "shadow-[0_0_20px_rgba(0,223,162,0.15)]",
    badgeBg: "bg-emerald-500 text-black",
  },
  sell: {
    bg: "bg-rose-950/20",
    text: "text-[#FF4867]",
    border: "border-rose-500/40",
    glow: "shadow-[0_0_20px_rgba(255,72,103,0.15)]",
    badgeBg: "bg-rose-500 text-white",
  },
  hold: {
    bg: "bg-amber-950/20",
    text: "text-[#FFBF47]",
    border: "border-amber-500/40",
    glow: "shadow-[0_0_20px_rgba(255,191,71,0.15)]",
    badgeBg: "bg-amber-500 text-black",
  },
};

const DEFAULT_WEIGHTS: Record<string, number> = {
  xgboost: 0.35,
  random_forest: 0.30,
  lstm: 0.20,
  arima: 0.15,
};

const MODEL_DESCRIPTIONS: Record<string, string> = {
  xgboost: "Extreme Gradient Boosting (Classification & Feature Gating)",
  random_forest: "Bagged Random Forest Ensemble (Non-linear Consensus)",
  lstm: "Deep Long Short-Term Memory Neural Network (Recurrent Sequence)",
  arima: "Autoregressive Integrated Moving Average (Stochastic Trend)",
  prophet: "Additive Time-Series Forecaster (Macro Seasonality)",
  finbert: "Pretrained Transformer NLP (Financial Sentiment Classifier)",
};

export function AiConsensusPanel({ symbol }: AiConsensusPanelProps) {
  const { data, isLoading } = useRecommendation(symbol);
  const queryClient = useQueryClient();
  const { subscribe } = useRealtimeConnection();

  useEffect(() => {
    return subscribe(`ai:${symbol}`, (envelope) => {
      if (!envelope.data) return;
      queryClient.setQueryData(aiKeys.recommendation(symbol), envelope.data);
    });
  }, [symbol, subscribe, queryClient]);

  if (isLoading) {
    return (
      <div className="flex h-full min-h-[460px] items-center justify-center rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-6 backdrop-blur-xl animate-pulse">
        <span className="font-mono text-xs text-[#91AFC0]">
          Synthesizing AI model consensus for {symbol}…
        </span>
      </div>
    );
  }

  const verdict = (data?.verdict ?? "hold").toLowerCase();
  const fallbackTheme = VERDICT_THEMES.hold ?? {
    bg: "bg-amber-950/20",
    text: "text-[#FFBF47]",
    border: "border-amber-500/40",
    glow: "shadow-[0_0_20px_rgba(255,191,71,0.15)]",
    badgeBg: "bg-amber-500 text-black",
  };
  const theme = VERDICT_THEMES[verdict] ?? fallbackTheme;
  const currency = resolveCurrency(symbol);
  const memberSignals = data?.member_signals ?? [];

  // 4 Primary Consensus Models: XGBoost, Random Forest, LSTM, ARIMA
  const consensusFamilies = ["xgboost", "random_forest", "lstm", "arima"];

  const models = consensusFamilies.map((fam) => {
    const found = memberSignals.find((s) => s.model_family.toLowerCase() === fam);
    const weight = found ? found.weight : (DEFAULT_WEIGHTS[fam] ?? 0.2);
    const confidence = found ? found.confidence : (data?.confidence ?? 0.65);
    const signal = found ? found.signal : (verdict === "buy" ? 0.45 : verdict === "sell" ? -0.45 : 0.0);
    const contribution = signal * weight;

    return {
      family: fam,
      label:
        fam === "xgboost"
          ? "XGBoost"
          : fam === "random_forest"
          ? "Random Forest"
          : fam === "lstm"
          ? "LSTM Neural Net"
          : "ARIMA Model",
      shortLabel:
        fam === "xgboost"
          ? "XGB"
          : fam === "random_forest"
          ? "RF"
          : fam === "lstm"
          ? "LSTM"
          : "ARIMA",
      signal,
      weight,
      confidence,
      contribution,
      description: MODEL_DESCRIPTIONS[fam] || "",
    };
  });

  const contributingSet = new Set(
    (data?.contributing_models ?? []).map((m) => m.toLowerCase())
  );
  const activePriceModels =
    data?.active_price_models && data.active_price_models.length > 0
      ? data.active_price_models
      : consensusFamilies.filter((fam) => contributingSet.has(fam));
  const expectedPriceCount = data?.expected_price_models_count ?? 4;
  const activePriceCount = activePriceModels.length;
  const unexpectedExclusions =
    data?.unexpected_exclusions ??
    consensusFamilies.filter((fam) => !activePriceModels.includes(fam));
  const finbertActive =
    (data?.auxiliary_models ?? []).includes("finbert") || contributingSet.has("finbert");
  const isPartial =
    data?.ensemble_status === "partial" ||
    activePriceCount < expectedPriceCount ||
    unexpectedExclusions.length > 0;

  return (
    <div
      className={`relative flex flex-col justify-between rounded-2xl border p-5 sm:p-6 backdrop-blur-xl transition-all h-full min-h-[460px] ${theme.border} ${theme.bg} ${theme.glow}`}
    >
      {/* Panel Header */}
      <div>
        <div className="flex items-center justify-between border-b border-cyan-500/15 pb-3">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-cyan-950/60 border border-cyan-500/30 text-cyan-400">
              <Cpu className="h-4 w-4" />
            </div>
            <div>
              <h3 className="text-base font-bold text-[#F3F8FC]">AI Decision Intelligence</h3>
              <p className="text-[11px] font-mono text-[#91AFC0]">
                Architecture A · 4-Model Weighted Ensemble
              </p>
            </div>
          </div>

          <div
            className={`rounded-full px-3 py-1 font-mono text-xs font-black uppercase ${theme.badgeBg}`}
          >
            {verdict.toUpperCase()}
          </div>
        </div>

        {/* Executive Verdict Metrics Card */}
        <div className="mt-4 rounded-xl border border-cyan-500/20 bg-[#020B12]/80 p-4">
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 mb-3">
            <div>
              <span className="text-[10px] font-mono uppercase text-[#91AFC0]">
                Upward Probability
              </span>
              <div className="flex items-baseline gap-1.5 mt-0.5">
                <span className="text-2xl font-black font-mono text-[#F3F8FC]">
                  {data?.consensus_probability !== undefined
                    ? `${(data.consensus_probability * 100).toFixed(1)}%`
                    : "50.0%"}
                </span>
                <span className="text-[10px] font-mono text-cyan-400">
                  {data?.delta !== undefined
                    ? `(${data.delta >= 0 ? "+" : ""}${(data.delta * 100).toFixed(1)}%)`
                    : ""}
                </span>
              </div>
              <p className="text-[9px] font-mono text-[#91AFC0]/70">P(Upward Consensus)</p>
            </div>

            <div>
              <span className="text-[10px] font-mono uppercase text-[#91AFC0]">
                Decision Conviction
              </span>
              <div className="flex items-baseline gap-1.5 mt-0.5">
                <span className="text-2xl font-black font-mono text-[#F3F8FC]">
                  {Math.round((data?.confidence ?? 0.65) * 100)}%
                </span>
              </div>
              <p className="text-[9px] font-mono text-[#91AFC0]/70">Distance from neutral</p>
            </div>

            <div className="col-span-2 sm:col-span-1 text-left sm:text-right">
              <span className="text-[10px] font-mono uppercase text-[#91AFC0]">
                1D Price Target
              </span>
              <div className="text-lg font-black font-mono text-[#F3F8FC] mt-0.5">
                {data?.price_forecast
                  ? formatCurrency(data.price_forecast, currency)
                  : "—"}
              </div>
              <p className="text-[9px] font-mono text-[#91AFC0]/70">Consensus next-day</p>
            </div>
          </div>

          {/* Calibrated Probability Bar (0% to 100% with 50% midpoint) */}
          <div className="relative h-2 w-full overflow-hidden rounded-full bg-cyan-950/60 border border-cyan-500/20 mt-2">
            <div
              className={`h-full rounded-full transition-all duration-500 ${
                verdict === "buy"
                  ? "bg-[#00DFA2] shadow-[0_0_8px_#00DFA2]"
                  : verdict === "sell"
                  ? "bg-[#FF4867] shadow-[0_0_8px_#FF4867]"
                  : "bg-[#FFBF47] shadow-[0_0_8px_#FFBF47]"
              }`}
              style={{
                width: `${Math.round((data?.consensus_probability ?? data?.confidence ?? 0.5) * 100)}%`,
              }}
            />
          </div>

          <div className="mt-2.5 flex items-center justify-between text-[10px] font-mono text-[#91AFC0]">
            <span>
              Active Price Models: {activePriceCount}/{expectedPriceCount}
            </span>
            {isPartial ? (
              <span className="flex items-center gap-1 text-amber-400">
                <AlertTriangle className="h-3 w-3" />
                <span>Partial Ensemble</span>
              </span>
            ) : (
              <span className="flex items-center gap-1 text-emerald-400">
                <ShieldCheck className="h-3 w-3" />
                <span>Full Ensemble</span>
              </span>
            )}
          </div>
        </div>

        {/* 4 Model Breakdown Rows */}
        <div className="mt-4 flex flex-col gap-2.5">
          <div className="flex items-center justify-between text-[10px] font-mono text-[#91AFC0] px-1 uppercase tracking-wider">
            <span>Model Family & Direction</span>
            <span>Weight · Conf · Impact</span>
          </div>

          {models.map((m) => {
            const isBullish = m.signal > 0.05;
            const isBearish = m.signal < -0.05;
            const signalPct = Math.min(100, Math.abs(m.signal) * 100);

            return (
              <div
                key={m.family}
                className="rounded-xl border border-cyan-500/15 bg-[#020B12]/60 p-2.5 hover:border-cyan-500/30 transition-all"
              >
                <div className="flex items-center justify-between text-xs">
                  <div className="flex items-center gap-2">
                    <span className="font-mono font-bold text-[#F3F8FC]">{m.shortLabel}</span>
                    <span className="text-[10px] font-mono text-[#91AFC0] truncate hidden sm:inline">
                      {m.description.split("(")[0]?.trim()}
                    </span>
                  </div>

                  <div className="flex items-center gap-2 font-mono text-[11px]">
                    <span className="text-[#91AFC0]">w: {Math.round(m.weight * 100)}%</span>
                    <span className="text-[#91AFC0]">c: {Math.round(m.confidence * 100)}%</span>
                    <span
                      className={`font-bold ${
                        isBullish
                          ? "text-[#00DFA2]"
                          : isBearish
                          ? "text-[#FF4867]"
                          : "text-[#FFBF47]"
                      }`}
                    >
                      {m.contribution >= 0 ? `+${m.contribution.toFixed(2)}` : m.contribution.toFixed(2)}
                    </span>
                  </div>
                </div>

                {/* Diverging directional signal bar (-1.0 to +1.0 with 0 center) */}
                <div className="mt-2 relative h-1.5 w-full rounded-full bg-cyan-950/80 overflow-hidden border border-cyan-500/15">
                  <div
                    className={`absolute h-full rounded-full transition-all ${
                      isBullish
                        ? "bg-[#00DFA2]"
                        : isBearish
                        ? "bg-[#FF4867]"
                        : "bg-[#FFBF47]"
                    }`}
                    style={{
                      width: `${signalPct / 2}%`,
                      left: isBullish ? "50%" : `${50 - signalPct / 2}%`,
                    }}
                  />
                  {/* Zero centerline */}
                  <div className="absolute left-1/2 top-0 h-full w-0.5 bg-cyan-400" />
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Footer Notes on Architectural Roles & Unexpected Exclusions */}
      <div className="mt-4 border-t border-cyan-500/15 pt-3 space-y-1.5">
        <div className="flex flex-wrap items-center gap-2 text-[10px] font-mono">
          <span className="rounded bg-cyan-950/60 px-2 py-0.5 border border-cyan-500/20 text-cyan-300">
            Auxiliary NLP: FinBERT ({finbertActive ? "Active" : "Standby"})
          </span>
          <span className="rounded bg-slate-900/60 px-2 py-0.5 border border-slate-600/30 text-[#91AFC0]">
            Experimental Forecast: Prophet (Isolated)
          </span>
        </div>
        <div className="flex items-start gap-1.5 text-[10px] font-mono text-[#91AFC0]">
          <Info className="h-3.5 w-3.5 text-cyan-400 shrink-0 mt-0.5" />
          <p className="leading-relaxed">
            Directional price consensus strictly counts XGBoost (35%), Random Forest (30%), LSTM (20%),
            and ARIMA (15%). FinBERT provides auxiliary news sentiment; Prophet runs independently.
          </p>
        </div>
        {unexpectedExclusions.length > 0 && (
          <p className="mt-1 text-[10px] font-mono text-amber-400">
            Unavailable price models: {unexpectedExclusions.join(", ")}
          </p>
        )}
      </div>
    </div>
  );
}
