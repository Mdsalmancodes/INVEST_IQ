"use client";

import { Card } from "@investiq/ui";
import { Brain, ExternalLink, Info, Sparkles, TrendingDown, TrendingUp } from "lucide-react";

import { useNewsSentiment } from "../hooks/useMarketData";

export interface NewsSentimentCardProps {
  symbol: string;
}

function formatArticleDate(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

/**
 * NewsSentimentCard — displays FinBERT NLP sentiment analysis computed from real financial news.
 * Uses identical continuous confidence-weighted aggregation as StockOverviewKpis.
 */
export function NewsSentimentCard({ symbol }: NewsSentimentCardProps) {
  const { data, isLoading, isError, refetch } = useNewsSentiment(symbol);

  if (isLoading) {
    return (
      <Card className="animate-pulse p-5 bg-[#04101A]/80 border-cyan-500/20">
        <div className="h-5 w-1/3 bg-cyan-950/60 rounded mb-4" />
        <div className="h-10 w-full bg-cyan-950/40 rounded mb-3" />
        <div className="h-4 w-2/3 bg-cyan-950/30 rounded" />
      </Card>
    );
  }

  if (isError || !data) {
    return (
      <Card className="p-4 border-cyan-500/10 bg-[#04101A]/60 text-center">
        <p className="text-xs text-text-secondary">
          Unable to compute news sentiment for {symbol}.
        </p>
        <button
          type="button"
          onClick={() => refetch()}
          className="mt-2 text-[11px] font-mono text-cyan-400 hover:underline"
        >
          Retry Sentiment Analysis
        </button>
      </Card>
    );
  }

  const hasArticles = data.articles_analyzed_count > 0;
  const isBullish = hasArticles && data.verdict === "Bullish";
  const isBearish = hasArticles && data.verdict === "Bearish";

  // Map score [-1.0, +1.0] to [0%, 100%]
  const percentage = hasArticles
    ? Math.min(100, Math.max(0, ((data.sentiment_score + 1.0) / 2.0) * 100))
    : 50;

  const evaluatedLabel = data.evaluated_at
    ? new Date(data.evaluated_at).toLocaleTimeString("en-IN", {
        hour: "2-digit",
        minute: "2-digit",
      })
    : null;

  return (
    <Card className="overflow-hidden rounded-2xl border border-cyan-500/25 bg-[#030C16]/90 p-5 backdrop-blur-xl shadow-[0_8px_32px_rgba(0,0,0,0.7)] flex flex-col justify-between">
      <div>
        {/* Header */}
        <div className="flex items-center justify-between border-b border-cyan-500/15 pb-4">
          <div className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg border border-cyan-500/30 bg-cyan-950/50 text-cyan-300 shadow-[0_0_12px_rgba(0,240,255,0.2)]">
              <Brain className="h-4 w-4" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-text-primary flex items-center gap-1.5">
                <span>FinBERT News Sentiment</span>
                <span className="rounded bg-cyan-950/80 px-1.5 py-0.2 text-[9px] font-mono text-cyan-300 border border-cyan-500/30">
                  AUXILIARY NLP
                </span>
              </h3>
              <p className="text-[10px] font-mono text-text-secondary/70">
                {hasArticles
                  ? `Evaluated ${data.articles_analyzed_count} verified articles${
                      evaluatedLabel ? ` · Updated ${evaluatedLabel}` : ""
                    }`
                  : `${data.verdict} · Insufficient recent news coverage`}
              </p>
            </div>
          </div>

          <div
            className={`flex items-center gap-1.5 px-3 py-1 rounded-full border text-xs font-mono font-bold ${
              !hasArticles
                ? "border-amber-500/40 bg-amber-950/40 text-amber-300"
                : isBullish
                ? "border-emerald-500/40 bg-emerald-950/40 text-emerald-300 shadow-[0_0_15px_rgba(16,185,129,0.25)]"
                : isBearish
                ? "border-red-500/40 bg-red-950/40 text-red-300 shadow-[0_0_15px_rgba(239,68,68,0.25)]"
                : "border-cyan-500/40 bg-cyan-950/40 text-cyan-300"
            }`}
          >
            {isBullish && <TrendingUp className="h-3.5 w-3.5 text-emerald-400" />}
            {isBearish && <TrendingDown className="h-3.5 w-3.5 text-red-400" />}
            {!isBullish && !isBearish && <Sparkles className="h-3.5 w-3.5 text-cyan-400" />}
            <span>{hasArticles ? data.verdict.toUpperCase() : data.verdict.toUpperCase()}</span>
          </div>
        </div>

        {/* Main Score Gauge */}
        <div className="mt-4 rounded-xl border border-cyan-500/15 bg-cyan-950/20 p-4">
          <div className="flex items-baseline justify-between mb-2">
            <span className="text-xs font-medium text-text-secondary">
              Aggregated Sentiment Index
            </span>
            <span
              className={`text-lg font-mono font-black ${
                !hasArticles
                  ? "text-amber-400"
                  : isBullish
                  ? "text-emerald-400"
                  : isBearish
                  ? "text-red-400"
                  : "text-cyan-400"
              }`}
            >
              {hasArticles
                ? data.sentiment_score > 0
                  ? `+${data.sentiment_score.toFixed(2)}`
                  : data.sentiment_score.toFixed(2)
                : "N/A"}
            </span>
          </div>

          {/* Visual Score Bar */}
          <div className="relative h-2.5 w-full rounded-full bg-cyan-950/80 overflow-hidden border border-cyan-500/20">
            <div className="absolute inset-0 bg-gradient-to-r from-red-500 via-amber-400 to-emerald-500 opacity-40" />
            <div
              className="absolute top-0 bottom-0 w-2.5 bg-white rounded-full shadow-[0_0_8px_rgba(255,255,255,0.9)] transform -translate-x-1/2 transition-all duration-500"
              style={{ left: `${percentage}%` }}
            />
          </div>
          <div className="flex justify-between text-[9px] font-mono text-text-secondary/60 mt-1.5">
            <span>-1.0 (Bearish)</span>
            <span>0.0 (Neutral)</span>
            <span>+1.0 (Bullish)</span>
          </div>
        </div>

        {/* Metric Breakdown Badges */}
        <div className="mt-3 grid grid-cols-3 gap-2 text-center">
          <div className="rounded-lg border border-cyan-500/15 bg-cyan-950/20 p-2">
            <span className="text-[10px] text-text-secondary/70 block">Mean Softmax</span>
            <span className="text-xs font-mono font-bold text-cyan-300">
              {hasArticles ? `${(data.confidence * 100).toFixed(1)}%` : "—"}
            </span>
          </div>
          <div className="rounded-lg border border-cyan-500/15 bg-cyan-950/20 p-2">
            <span className="text-[10px] text-text-secondary/70 block">Analyzed</span>
            <span className="text-xs font-mono font-bold text-cyan-300">
              {data.articles_analyzed_count} articles
            </span>
          </div>
          <div className="rounded-lg border border-cyan-500/15 bg-cyan-950/20 p-2">
            <span className="text-[10px] text-text-secondary/70 block">Feed Scope</span>
            <span className="text-xs font-mono font-bold text-cyan-300 truncate block">
              {data.time_period}
            </span>
          </div>
        </div>

        {/* Article Sentiment Breakdown with Publishers, Dates, URLs & Per-Item Softmax */}
        {data.articles.length > 0 && (
          <div className="mt-4 space-y-2">
            <h4 className="text-[11px] font-mono uppercase tracking-wider text-text-secondary/80">
              Analyzed Headlines & FinBERT Classification
            </h4>
            <div className="space-y-2 max-h-64 overflow-y-auto pr-1">
              {data.articles.slice(0, 8).map((item, idx) => {
                const itemPos = item.sentiment === "positive";
                const itemNeg = item.sentiment === "negative";
                return (
                  <div
                    key={idx}
                    className="rounded-lg border border-cyan-500/10 bg-[#04101A]/80 p-2.5 text-xs text-text-primary space-y-1 hover:border-cyan-500/30 transition-colors"
                  >
                    <div className="flex items-start justify-between gap-2">
                      {item.url ? (
                        <a
                          href={item.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="flex-1 text-[11px] font-medium text-[#F3F8FC] hover:text-cyan-300 transition-colors leading-snug inline-flex items-start gap-1"
                        >
                          <span className="line-clamp-2">{item.headline}</span>
                          <ExternalLink className="h-3 w-3 shrink-0 mt-0.5 text-cyan-400/70" />
                        </a>
                      ) : (
                        <p className="flex-1 text-[11px] font-medium text-[#F3F8FC] leading-snug line-clamp-2">
                          {item.headline}
                        </p>
                      )}
                      <span
                        className={`flex-shrink-0 rounded px-1.5 py-0.5 text-[9px] font-mono font-semibold uppercase ${
                          itemPos
                            ? "bg-emerald-950/80 text-emerald-300 border border-emerald-500/30"
                            : itemNeg
                            ? "bg-red-950/80 text-red-300 border border-red-500/30"
                            : "bg-cyan-950/80 text-cyan-300 border border-cyan-500/30"
                        }`}
                      >
                        {item.sentiment} · {(item.confidence * 100).toFixed(0)}%
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-[10px] font-mono text-[#91AFC0]/80">
                      <span>{item.source}</span>
                      <span>{formatArticleDate(item.published_at)}</span>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>

      {/* Methodology note */}
      <div className="mt-3.5 flex items-start gap-1.5 text-[10px] text-text-secondary/60 leading-tight border-t border-cyan-500/10 pt-2.5">
        <Info className="h-3 w-3 flex-shrink-0 text-cyan-400 mt-0.5" />
        <span>{data.aggregation_methodology || data.sentiment_scale}</span>
      </div>
    </Card>
  );
}
