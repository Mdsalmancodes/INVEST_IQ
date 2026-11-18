"use client";

import { useState } from "react";

import { useForecast, useRecommendation } from "../hooks/useAi";
import { useNewsSentiment } from "../../market-data/hooks/useMarketData";
import { AIHeroSection } from "./AIHeroSection";
import { StockOverviewKpis } from "./StockOverviewKpis";
import { AiMarketTerminalChart } from "./AiMarketTerminalChart";
import { AiConsensusPanel } from "./AiConsensusPanel";
import { TechnicalIndicatorIntelligence } from "./TechnicalIndicatorIntelligence";
import { ShapExplanationPanel } from "./ShapExplanationPanel";
import { ForecastChart } from "./ForecastChart";
import { NewsSentimentCard } from "../../market-data/components/NewsSentimentCard";
import { RiskAnalysisCard } from "./RiskAnalysisCard";
import { KeyInsightsCard } from "./KeyInsightsCard";
import { BacktestPerformanceCard } from "./BacktestPerformanceCard";
import { SentimentDashboard } from "./SentimentDashboard";
import { ModelStatus } from "./ModelStatus";
import { PredictionHistory } from "./PredictionHistory";

export interface AIDashboardProps {
  initialSymbol?: string;
}

/**
 * AIDashboard — INVEST IQ Terminal V2.7.0 Institutional AI Financial Intelligence Suite.
 *
 * Implements a high-performance 12-column responsive desktop layout:
 * - Row 1 (12/12): Cybernetic Hero Header & Global Stock Search
 * - Row 2 (12/12): Real-Time Market Overview & 5 Primary AI KPI Cards
 * - Row 3 (8/12 + 4/12): Portfolio-Grade OHLCV Candlestick Terminal & AI Decision Consensus
 * - Row 4 (7/12 + 5/12): Grouped Technical Indicators & TreeSHAP Feature Attribution
 * - Row 5 (7/12 + 5/12): Multi-Horizon Forecast Projections & FinBERT NLP News Sentiment
 * - Row 6 (12/12): Quantitative Risk Boundaries & Volatility Gating
 * - Row 7 (6/12 + 6/12): Synthesized Key Insights & Chronological Walk-Forward Backtesting
 * - Row 8 (12/12): Interactive Sentiment Text Research Console
 * - Row 9 (12/12): Operational Model Registry Lifecycle & Audited Prediction Ledger
 */
export function AIDashboard({ initialSymbol = "RELIANCE.NS" }: AIDashboardProps) {
  const [activeSymbol, setActiveSymbol] = useState(initialSymbol || "RELIANCE.NS");

  const { data: forecastData, isLoading: isForecastLoading } = useForecast(activeSymbol);
  const { data: recommendationData, isLoading: isRecLoading } = useRecommendation(activeSymbol);
  const { data: newsSentimentData } = useNewsSentiment(activeSymbol);

  const priceDeltaPct =
    recommendationData && recommendationData.price_forecast_7d && recommendationData.price_forecast
      ? ((recommendationData.price_forecast_7d - recommendationData.price_forecast) /
          recommendationData.price_forecast) *
        100
      : 0;

  return (
    <div className="flex flex-col gap-6 w-full text-[#F3F8FC]">
      {/* ROW 1: Hero & Stock Search (Full Width) */}
      <section className="w-full">
        <AIHeroSection
          activeSymbol={activeSymbol}
          onSelectSymbol={(symbol) => setActiveSymbol(symbol)}
        />
      </section>

      {/* ROW 2: Stock Overview & 5 Primary AI KPI Cards (Full Width) */}
      <section className="w-full">
        <StockOverviewKpis symbol={activeSymbol} />
      </section>

      {/* ROW 3: Left (8/12) Portfolio Terminal Chart + Right (4/12) AI Model Consensus */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 w-full items-stretch">
        <div className="lg:col-span-8 flex flex-col">
          <AiMarketTerminalChart symbol={activeSymbol} />
        </div>
        <div className="lg:col-span-4 flex flex-col">
          <AiConsensusPanel symbol={activeSymbol} />
        </div>
      </section>

      {/* ROW 4: Left (7/12) Grouped Technical Indicators + Right (5/12) TreeSHAP Explainability */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 w-full items-stretch">
        <div className="lg:col-span-7 flex flex-col">
          <TechnicalIndicatorIntelligence symbol={activeSymbol} />
        </div>
        <div className="lg:col-span-5 flex flex-col">
          {recommendationData?.explainability ? (
            <ShapExplanationPanel
              explainability={recommendationData.explainability}
              verdict={recommendationData.verdict}
            />
          ) : (
            <div className="flex h-full min-h-[360px] items-center justify-center rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-6 animate-pulse">
              <span className="font-mono text-xs text-[#91AFC0]">
                Computing TreeSHAP feature attributions for {activeSymbol}…
              </span>
            </div>
          )}
        </div>
      </section>

      {/* ROW 5: Left (7/12) Multi-Horizon Forecast + Right (5/12) FinBERT Sentiment Card */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 w-full items-stretch">
        <div className="lg:col-span-7 flex flex-col">
          <ForecastChart
            memberForecasts={forecastData?.member_forecasts ?? []}
            excludedModels={recommendationData?.excluded_models ?? forecastData?.excluded_models ?? []}
            exclusionReasons={recommendationData?.exclusion_reasons}
            referencePrice={
              forecastData?.reference_price ??
              recommendationData?.reference_price ??
              recommendationData?.explainability?.base_value
            }
            ensembleForecast={{
              d1: recommendationData?.price_forecast,
              d7: recommendationData?.price_forecast_7d,
              d30: recommendationData?.price_forecast_30d,
            }}
            symbol={activeSymbol}
            isLoading={isForecastLoading || isRecLoading}
            intervalMethodology={forecastData?.interval_methodology}
            prophetDivergenceNote={forecastData?.prophet_divergence_note}
            marketDataCutoff={forecastData?.market_data_cutoff}
          />
        </div>
        <div className="lg:col-span-5 flex flex-col">
          <NewsSentimentCard symbol={activeSymbol} />
        </div>
      </section>

      {/* ROW 6: Quantitative Risk Analysis (Full Width) */}
      <section className="w-full">
        <RiskAnalysisCard
          symbol={activeSymbol}
          riskMetrics={recommendationData?.risk_metrics}
          isLoading={isRecLoading}
        />
      </section>

      {/* ROW 7: Left (6/12) Key AI Synthesized Insights + Right (6/12) Backtest Performance */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 w-full items-stretch">
        <div className="lg:col-span-6 flex flex-col">
          <KeyInsightsCard
            symbol={activeSymbol}
            verdict={recommendationData?.verdict ?? "HOLD"}
            confidence={recommendationData?.confidence ?? 0}
            sentimentScore={
              newsSentimentData && newsSentimentData.articles_analyzed_count > 0
                ? newsSentimentData.sentiment_score
                : recommendationData?.sentiment_score ?? 0
            }
            priceForecastDeltaPct={priceDeltaPct}
          />
        </div>
        <div className="lg:col-span-6 flex flex-col">
          <BacktestPerformanceCard symbol={activeSymbol} />
        </div>
      </section>

      {/* ROW 8: FinBERT Interactive Sentiment Text Analyzer (Full Width) */}
      <section className="w-full">
        <SentimentDashboard symbol={activeSymbol} />
      </section>

      {/* ROW 9: Prediction History Audit Trail & Model Registry Status (Full Width) */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 w-full items-stretch">
        <div className="lg:col-span-6 flex flex-col">
          <PredictionHistory symbol={activeSymbol} />
        </div>
        <div className="lg:col-span-6 flex flex-col">
          <ModelStatus />
        </div>
      </section>
    </div>
  );
}
