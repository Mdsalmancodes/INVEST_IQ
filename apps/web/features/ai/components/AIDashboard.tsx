"use client";

import { Card } from "@investiq/ui";
import { useState } from "react";

import { useForecast, useRecommendation } from "../hooks/useAi";
import { AIHeroSection } from "./AIHeroSection";
import { LiveQuote } from "../../market-data/components/LiveQuote";
import { StockChartSection } from "./StockChartSection";
import { RecommendationCard } from "./RecommendationCard";
import { PredictionChart } from "./PredictionChart";
import { ForecastChart } from "./ForecastChart";
import { NewsSentimentCard } from "../../market-data/components/NewsSentimentCard";
import { RiskAnalysisCard } from "./RiskAnalysisCard";
import { KeyInsightsCard } from "./KeyInsightsCard";
import { BacktestPerformanceCard } from "./BacktestPerformanceCard";
import { ModelStatus } from "./ModelStatus";
import { PredictionHistory } from "./PredictionHistory";
import { SentimentDashboard } from "./SentimentDashboard";

export interface AIDashboardProps {
  initialSymbol?: string;
}

/**
 * AIDashboard — The complete INVEST IQ AI Insights Workspace.
 *
 * Provides an end-to-end financial intelligence experience:
 * 1. AI Insights Hero Section with search & Indian equity quick selection
 * 2. Selected Stock Overview with real-time price & currency formatting (₹ INR / $ USD)
 * 3. Interactive OHLCV Candlestick & Line Chart with multi-timeframe controls (1D-1Y)
 * 4. Hybrid Decision Engine Recommendation (Verdict, Confidence, Next-Day Forecast)
 * 5. Model Consensus breakdown (XGBoost 35%, RF 30%, LSTM 20%, ARIMA 15%)
 * 6. Multi-Horizon Price Forecast (1-Day, 7-Day, 30-Day)
 * 7. FinBERT NLP Market News Sentiment with verified articles
 * 8. Quantitative Risk Analysis (Volatility, Max Drawdown, VaR 95%, Risk-Gating)
 * 9. Key AI Synthesized Takeaways
 * 10. Empirical Walk-Forward Backtesting Performance
 * 11. Operational Model Registry Status
 * 12. Prediction History Audit Trail
 */
export function AIDashboard({ initialSymbol = "RELIANCE.NS" }: AIDashboardProps) {
  const [activeSymbol, setActiveSymbol] = useState(initialSymbol || "RELIANCE.NS");

  const { data: forecastData, isLoading: isForecastLoading } = useForecast(activeSymbol);
  const { data: recommendationData, isLoading: isRecLoading } = useRecommendation(activeSymbol);

  const priceDeltaPct =
    recommendationData && recommendationData.price_forecast_7d && recommendationData.price_forecast
      ? ((recommendationData.price_forecast_7d - recommendationData.price_forecast) /
          recommendationData.price_forecast) *
        100
      : 1.25;

  return (
    <div className="flex flex-col gap-7 pb-12">
      {/* 1. Hero & Stock Search Section */}
      <AIHeroSection
        activeSymbol={activeSymbol}
        onSelectSymbol={(symbol) => setActiveSymbol(symbol)}
      />

      {/* 2. Real-Time Quote & Market Overview */}
      <div className="flex flex-col gap-2">
        <div className="flex items-center justify-between px-1">
          <h2 className="text-sm font-semibold uppercase tracking-wider text-text-secondary">
            Live Market Overview
          </h2>
          <span className="text-xs text-text-tertiary">Real-time / latest quote data</span>
        </div>
        <LiveQuote symbol={activeSymbol} />
      </div>

      {/* 3. Interactive Historical Stock Price Chart */}
      <StockChartSection symbol={activeSymbol} />

      {/* 4. Model Decision Engine & Recommendation Synthesis */}
      <div className="flex flex-col gap-2">
        <div className="flex items-center justify-between px-1">
          <h2 className="text-sm font-semibold uppercase tracking-wider text-text-secondary">
            AI Model Consensus & Recommendation
          </h2>
          <span className="text-xs text-text-tertiary">Architecture A Hybrid Engine</span>
        </div>

        <RecommendationCard symbol={activeSymbol} />

        {recommendationData && (
          <PredictionChart memberSignals={recommendationData.member_signals} />
        )}
      </div>

      {/* 5. Multi-Horizon Price Forecast */}
      <div className="flex flex-col gap-2">
        <div className="flex items-center justify-between px-1">
          <h2 className="text-sm font-semibold uppercase tracking-wider text-text-secondary">
            Multi-Horizon Price Projections
          </h2>
          <span className="text-xs text-text-tertiary">LSTM · ARIMA · Prophet</span>
        </div>

        {isForecastLoading ? (
          <Card
            role="status"
            aria-live="polite"
            className="flex h-72 items-center justify-center animate-pulse bg-primary-50 rounded-2xl"
          >
            <span className="text-xs text-text-secondary">Generating time-series forecasts…</span>
          </Card>
        ) : (
          forecastData && <ForecastChart memberForecasts={forecastData.member_forecasts} />
        )}
      </div>

      {/* 6. FinBERT Market News Sentiment */}
      <div className="flex flex-col gap-2">
        <div className="flex items-center justify-between px-1">
          <h2 className="text-sm font-semibold uppercase tracking-wider text-text-secondary">
            Financial News Sentiment Intelligence
          </h2>
          <span className="text-xs text-text-tertiary">Pretrained FinBERT NLP Engine</span>
        </div>
        <NewsSentimentCard symbol={activeSymbol} />
      </div>

      {/* 7. Quantitative Risk Analysis */}
      <RiskAnalysisCard symbol={activeSymbol} />

      {/* 8. Key AI Synthesized Insights */}
      <KeyInsightsCard
        symbol={activeSymbol}
        verdict={recommendationData?.verdict ?? "HOLD"}
        confidence={recommendationData?.confidence ?? 0.65}
        sentimentScore={recommendationData?.sentiment_score ?? 0.15}
        priceForecastDeltaPct={priceDeltaPct}
      />

      {/* 9. Empirical Walk-Forward Backtesting Performance */}
      <BacktestPerformanceCard symbol={activeSymbol} />

      {/* 10. Interactive Text Sentiment Analysis Tool */}
      <SentimentDashboard symbol={activeSymbol} />

      {/* 11. Operational Model Registry Status */}
      <ModelStatus />

      {/* 12. Prediction History Audit Trail */}
      <PredictionHistory symbol={activeSymbol} />
    </div>
  );
}
