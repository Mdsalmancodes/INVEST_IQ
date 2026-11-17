"use client";

import React, { useState } from "react";
import {
  Brain,
  ChevronDown,
  ChevronUp,
  Sliders,
  Sparkles,
} from "lucide-react";

import type { ExplainabilityResponse } from "../../../lib/ai-api";

export interface ShapExplanationPanelProps {
  explainability: ExplainabilityResponse;
  verdict?: string;
}

const FEATURE_READABLE_NAMES: Record<string, string> = {
  rsi_14: "Relative Strength Index (RSI 14)",
  macd_histogram: "MACD Histogram Delta",
  macd_diff: "MACD Spread",
  close_sma_50_ratio: "Price / SMA 50 Ratio",
  close_sma_20_ratio: "Price / SMA 20 Ratio",
  volatility_30d: "30-Day Realized Volatility",
  volume_ratio: "Volume / 20-Day SMA Ratio",
  bollinger_pct_b: "Bollinger Bands %B Bandwidth",
  sentiment_score: "FinBERT Market Sentiment Score",
  return_5d: "5-Day Trailing Return",
  return_20d: "20-Day Trailing Return",
};

/**
 * ShapExplanationPanel — institutional-grade SHAP Feature Attribution panel:
 * - Synthesizes clean human-readable rationale
 * - Renders ranked TreeSHAP feature contributions with zero-centered diverging bars
 * - Distinct emerald/teal (bullish) and coral/red (bearish) directional treatments
 * - Expandable Advanced Model Diagnostics panel preserving raw variables & math
 */
export function ShapExplanationPanel({
  explainability,
  verdict = "HOLD",
}: ShapExplanationPanelProps) {
  const [showAdvanced, setShowAdvanced] = useState(false);

  const maxAbsValue = Math.max(
    ...explainability.top_contributions.map((c) => Math.abs(c.value)),
    0.0001
  );

  const cleanVerdict = verdict.toUpperCase();
  const effectiveBaseValue =
    explainability.shap_base_value !== undefined && explainability.shap_base_value !== null
      ? explainability.shap_base_value
      : explainability.base_value;
  const explainedModelLabel = explainability.explained_model
    ? `${explainability.explained_model.toUpperCase()} TreeSHAP`
    : "TreeSHAP Classifier";
  const outputScaleLabel =
    explainability.output_scale || "TreeSHAP margin / feature attribution";
  const scopeNote =
    explainability.attribution_scope ||
    "TreeSHAP explains the individual named tree classifier only; it is not an exact additive attribution of the 4-model hybrid ensemble.";

  return (
    <div className="rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-5 sm:p-6 backdrop-blur-xl shadow-[0_8px_32px_rgba(0,0,0,0.7)] flex flex-col justify-between h-full">
      <div>
        {/* Panel Header */}
        <div className="flex items-center justify-between border-b border-cyan-500/15 pb-4 mb-4">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-cyan-950/60 border border-cyan-500/30 text-cyan-400">
              <Brain className="h-4 w-4" />
            </div>
            <div>
              <h3 className="text-base font-bold text-[#F3F8FC]">
                Why this recommendation?
              </h3>
              <p className="text-[11px] font-mono text-[#91AFC0]">
                {explainedModelLabel} · {outputScaleLabel}
              </p>
            </div>
          </div>

          <span className="rounded-full bg-cyan-950/80 px-3 py-1 text-xs font-mono text-cyan-300 border border-cyan-500/30">
            EXPLAINABLE AI
          </span>
        </div>

        {/* Executive Reasoning Card */}
        <div className="rounded-xl border border-cyan-500/20 bg-[#020B12]/80 p-4 mb-4">
          <div className="flex items-center gap-2 text-xs font-mono text-cyan-400 mb-1.5">
            <Sparkles className="h-3.5 w-3.5" />
            <span className="font-bold">Recommendation Synthesis (Why {cleanVerdict}?):</span>
          </div>
          <p className="text-xs sm:text-sm text-[#F3F8FC] leading-relaxed">
            {explainability.reasoning}
          </p>
        </div>

        {/* SHAP Feature Contribution Bars */}
        <div className="flex flex-col gap-2.5">
          <div className="flex items-center justify-between text-[10px] font-mono text-[#91AFC0] px-1 uppercase tracking-wider">
            <span>Feature Contribution (TreeSHAP)</span>
            <span>SHAP Impact Value</span>
          </div>

          <ul className="flex flex-col gap-2" aria-label="Feature contributions">
            {explainability.top_contributions.map((contribution) => {
              const widthPct = Math.min(100, (Math.abs(contribution.value) / maxAbsValue) * 100);
              const isPositive = contribution.value >= 0 || contribution.direction === "positive";
              const readableName =
                FEATURE_READABLE_NAMES[contribution.name] || contribution.name;

              return (
                <li
                  key={contribution.name}
                  className="rounded-xl border border-cyan-500/15 bg-[#020B12]/60 p-2.5 hover:border-cyan-500/30 transition-all"
                >
                  <div className="flex items-center justify-between text-xs mb-1.5">
                    <div>
                      <span className="font-mono font-bold text-[#F3F8FC]">
                        {contribution.name}
                      </span>
                      {readableName !== contribution.name && (
                        <span className="text-[10px] text-[#91AFC0] ml-2 hidden sm:inline">
                          {readableName}
                        </span>
                      )}
                    </div>

                    <span
                      className={`font-mono font-bold text-xs ${
                        isPositive ? "text-[#00DFA2]" : "text-[#FF4867]"
                      }`}
                    >
                      {contribution.value >= 0
                        ? `+${contribution.value.toFixed(3)}`
                        : contribution.value.toFixed(3)}
                    </span>
                  </div>

                  {/* Diverging Bar with Zero Center Baseline */}
                  <div className="relative h-2 w-full rounded-full bg-cyan-950/80 overflow-hidden border border-cyan-500/15">
                    <div
                      className={`absolute h-full rounded-full transition-all duration-300 ${
                        isPositive ? "bg-[#00DFA2]" : "bg-[#FF4867]"
                      }`}
                      style={{
                        width: `${widthPct / 2}%`,
                        left: isPositive ? "50%" : `${50 - widthPct / 2}%`,
                      }}
                    />
                    {/* Zero Baseline Line */}
                    <div className="absolute left-1/2 top-0 h-full w-0.5 bg-cyan-400" />
                  </div>
                </li>
              );
            })}
          </ul>
        </div>
      </div>

      {/* Expandable Advanced Model Diagnostics Panel */}
      <div className="mt-4 border-t border-cyan-500/15 pt-3">
        <button
          type="button"
          onClick={() => setShowAdvanced(!showAdvanced)}
          className="flex w-full items-center justify-between text-xs font-mono text-cyan-400 hover:text-cyan-300 py-1"
        >
          <span className="flex items-center gap-1.5">
            <Sliders className="h-3.5 w-3.5" />
            <span>Advanced Model Diagnostics & Base Values</span>
          </span>
          {showAdvanced ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
        </button>

        {showAdvanced && (
          <div className="mt-2 rounded-xl border border-cyan-500/20 bg-[#020B12] p-3 text-[11px] font-mono text-[#91AFC0] space-y-2 animate-in fade-in">
            <div className="flex items-center justify-between">
              <span>Explained Model:</span>
              <span className="text-cyan-300 font-bold">{explainedModelLabel}</span>
            </div>
            <div className="flex items-center justify-between">
              <span>Output Scale:</span>
              <span className="text-[#F3F8FC]">{outputScaleLabel}</span>
            </div>
            <div className="flex items-center justify-between">
              <span>Attribution Method:</span>
              <span className="text-cyan-300">{explainability.method}</span>
            </div>
            <div className="flex items-center justify-between">
              <span>TreeSHAP Expected Base Value E[f(x)]:</span>
              <span className="text-[#F3F8FC] font-bold">
                {effectiveBaseValue.toFixed(3)}
              </span>
            </div>
            <p className="text-[10px] text-[#91AFC0]/80 pt-1 border-t border-cyan-500/10 leading-relaxed">
              {scopeNote}
            </p>
          </div>
        )}

        <p className="mt-2 text-[10px] font-mono text-amber-300/80 leading-snug">
          Scope: {scopeNote}
        </p>

        <div className="mt-1.5 flex flex-wrap items-center justify-between gap-2 text-[10px] font-mono text-[#91AFC0]">
          <span>
            Model: {explainedModelLabel} · Method: {explainability.method}
          </span>
          <span>
            SHAP Base value: {effectiveBaseValue.toFixed(3)} ({outputScaleLabel})
          </span>
        </div>
      </div>
    </div>
  );
}
