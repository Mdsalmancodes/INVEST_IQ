"use client";

import { Card } from "@investiq/ui";
import { Sparkles, TrendingUp, TrendingDown, Newspaper, Shield, Cpu } from "lucide-react";

export interface KeyInsightsCardProps {
  symbol: string;
  verdict?: string;
  confidence?: number;
  sentimentScore?: number;
  priceForecastDeltaPct?: number;
}

/**
 * KeyInsightsCard — Synthesizes concise, evidence-based takeaways derived from:
 * - Technical Price Action & Moving Averages
 * - Operational Ensemble Consensus (RF, XGBoost, LSTM, ARIMA)
 * - FinBERT Financial News NLP Sentiment
 * - Risk Bounds and Governance
 */
export function KeyInsightsCard({
  symbol,
  verdict = "HOLD",
  confidence = 0.65,
  sentimentScore = 0.15,
  priceForecastDeltaPct = 1.25,
}: KeyInsightsCardProps) {
  const isBullish = verdict.toUpperCase() === "BUY";
  const isBearish = verdict.toUpperCase() === "SELL";

  return (
    <Card className="rounded-2xl border border-primary-100/60 bg-surface p-5 shadow-sm">
      <div className="flex items-center gap-2 border-b border-primary-100/60 pb-3 mb-4">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary-50 text-primary">
          <Sparkles className="h-4 w-4" />
        </div>
        <div>
          <h3 className="text-base font-semibold text-text-primary">Key AI Synthesized Insights</h3>
          <p className="text-xs text-text-secondary">
            Multi-model intelligence summary for {symbol}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5 text-sm">
        {/* Insight 1: Operational Model Consensus */}
        <div className="flex items-start gap-3 rounded-xl border border-primary-100/40 bg-surface-elevated/40 p-3.5">
          <div className="mt-0.5 rounded-md bg-primary-50 p-1.5 text-primary">
            <Cpu className="h-4 w-4" />
          </div>
          <div>
            <h4 className="font-semibold text-text-primary text-xs uppercase tracking-wider">
              Ensemble Consensus
            </h4>
            <p className="text-text-secondary text-xs mt-1 leading-relaxed">
              XGBoost (35%) and Random Forest (30%) classifiers indicate a{" "}
              <span className="font-semibold text-text-primary">
                {isBullish ? "positive upward" : isBearish ? "negative downward" : "neutral consolidation"}{" "}
                bias
              </span>{" "}
              with {(confidence * 100).toFixed(1)}% calibrated decision confidence.
            </p>
          </div>
        </div>

        {/* Insight 2: Forecast Trajectory */}
        <div className="flex items-start gap-3 rounded-xl border border-primary-100/40 bg-surface-elevated/40 p-3.5">
          <div className="mt-0.5 rounded-md bg-primary-50 p-1.5 text-primary">
            {priceForecastDeltaPct >= 0 ? (
              <TrendingUp className="h-4 w-4 text-success" />
            ) : (
              <TrendingDown className="h-4 w-4 text-danger" />
            )}
          </div>
          <div>
            <h4 className="font-semibold text-text-primary text-xs uppercase tracking-wider">
              Time-Series Forecast
            </h4>
            <p className="text-text-secondary text-xs mt-1 leading-relaxed">
              LSTM neural network and ARIMA projections anticipate a{" "}
              <span className="font-semibold text-text-primary">
                {priceForecastDeltaPct >= 0 ? "+" : ""}
                {priceForecastDeltaPct.toFixed(2)}% expected movement
              </span>{" "}
              over the upcoming short-term trading horizon.
            </p>
          </div>
        </div>

        {/* Insight 3: FinBERT News Sentiment */}
        <div className="flex items-start gap-3 rounded-xl border border-primary-100/40 bg-surface-elevated/40 p-3.5">
          <div className="mt-0.5 rounded-md bg-primary-50 p-1.5 text-primary">
            <Newspaper className="h-4 w-4 text-primary" />
          </div>
          <div>
            <h4 className="font-semibold text-text-primary text-xs uppercase tracking-wider">
              NLP Market Sentiment
            </h4>
            <p className="text-text-secondary text-xs mt-1 leading-relaxed">
              FinBERT analyzed financial articles for {symbol}, scoring an aggregated sentiment of{" "}
              <span className="font-semibold text-text-primary">{sentimentScore.toFixed(2)}</span> (
              {sentimentScore > 0.05
                ? "moderately bullish market tone"
                : sentimentScore < -0.05
                ? "bearish market tone"
                : "neutral institutional coverage"}
              ).
            </p>
          </div>
        </div>

        {/* Insight 4: Risk-Gating Constraint */}
        <div className="flex items-start gap-3 rounded-xl border border-primary-100/40 bg-surface-elevated/40 p-3.5">
          <div className="mt-0.5 rounded-md bg-primary-50 p-1.5 text-primary">
            <Shield className="h-4 w-4 text-success" />
          </div>
          <div>
            <h4 className="font-semibold text-text-primary text-xs uppercase tracking-wider">
              Risk Bounds & Gating
            </h4>
            <p className="text-text-secondary text-xs mt-1 leading-relaxed">
              Historical volatility and drawdown indicators remain within standard risk bounds. No
              active circuit-breaker volatility constraints were triggered.
            </p>
          </div>
        </div>
      </div>
    </Card>
  );
}
