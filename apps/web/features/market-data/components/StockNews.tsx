"use client";

import { Card } from "@investiq/ui";
import { ExternalLink, Globe, Newspaper } from "lucide-react";

import { useCompanyNews, useGeneralNews } from "../hooks/useMarketData";

export interface StockNewsProps {
  symbol?: string;
  limit?: number;
}

function formatRelativeTime(isoString: string): string {
  try {
    const diffMs = Date.now() - new Date(isoString).getTime();
    const diffHours = Math.floor(diffMs / (1000 * 60 * 60));
    if (diffHours < 1) {
      const diffMins = Math.max(1, Math.floor(diffMs / (1000 * 60)));
      return `${diffMins}m ago`;
    }
    if (diffHours < 24) {
      return `${diffHours}h ago`;
    }
    const diffDays = Math.floor(diffHours / 24);
    return `${diffDays}d ago`;
  } catch {
    return "";
  }
}

/**
 * StockNews — displays real financial news articles from Finnhub / verified market feeds.
 * Supports company-specific articles or general market intelligence.
 */
export function StockNews({ symbol, limit = 8 }: StockNewsProps) {
  const companyQuery = useCompanyNews(symbol, limit);
  const generalQuery = useGeneralNews(limit);

  const activeQuery = symbol ? companyQuery : generalQuery;
  const { data, isLoading, isError, refetch } = activeQuery;
  const articles = data?.items ?? [];

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="flex h-7 w-7 items-center justify-center rounded-lg border border-cyan-500/30 bg-cyan-950/40 text-cyan-400">
            {symbol ? <Newspaper className="h-4 w-4" /> : <Globe className="h-4 w-4" />}
          </div>
          <div>
            <h3 className="text-sm font-bold text-text-primary">
              {symbol ? `${symbol} Financial News` : "Global Market Intelligence"}
            </h3>
            <p className="text-[10px] font-mono text-text-secondary/70">
              Verified Real-Time Provider Feed
            </p>
          </div>
        </div>
        <span className="text-[10px] font-mono text-cyan-400 bg-cyan-950/30 px-2 py-0.5 rounded border border-cyan-500/20">
          {articles.length} Stories
        </span>
      </div>

      {isLoading && (
        <div className="space-y-2">
          {[1, 2, 3].map((i) => (
            <Card key={i} className="animate-pulse p-3.5 bg-[#04101A]/60 border-cyan-500/10">
              <div className="h-4 w-3/4 bg-cyan-950/60 rounded mb-2" />
              <div className="h-3 w-1/2 bg-cyan-950/40 rounded" />
            </Card>
          ))}
        </div>
      )}

      {isError && (
        <Card className="p-4 text-center border-red-500/20 bg-red-950/10">
          <p className="text-xs text-red-400">Failed to load market news feed.</p>
          <button
            type="button"
            onClick={() => refetch()}
            className="mt-2 text-[11px] font-mono text-cyan-400 hover:underline"
          >
            Retry Feed
          </button>
        </Card>
      )}

      {!isLoading && !isError && articles.length === 0 && (
        <Card className="p-6 text-center border-cyan-500/10 bg-[#04101A]/60">
          <p className="text-xs text-text-secondary">
            {symbol
              ? `No recent news articles found for ${symbol}.`
              : "No market news articles currently available."}
          </p>
          <p className="mt-1 text-[11px] text-text-secondary/50">
            Check back later as new regulatory and financial reports are filed.
          </p>
        </Card>
      )}

      {!isLoading && !isError && articles.length > 0 && (
        <div className="grid gap-2.5 sm:grid-cols-2">
          {articles.map((article) => (
            <a
              key={article.id}
              href={article.url}
              target="_blank"
              rel="noopener noreferrer"
              className="group flex flex-col justify-between rounded-xl border border-cyan-500/20 bg-[#04101A]/80 p-3.5 backdrop-blur-md transition-all hover:border-cyan-400/50 hover:bg-cyan-950/20 hover:shadow-[0_4px_20px_rgba(0,240,255,0.12)]"
            >
              <div>
                <div className="flex items-center justify-between gap-2 mb-1.5">
                  <span className="rounded bg-cyan-950/70 px-2 py-0.5 text-[10px] font-mono font-medium text-cyan-300 border border-cyan-500/30">
                    {article.source}
                  </span>
                  <span className="text-[10px] font-mono text-text-secondary/60">
                    {formatRelativeTime(article.published_at)}
                  </span>
                </div>
                <h4 className="text-xs font-semibold text-text-primary group-hover:text-cyan-300 transition-colors line-clamp-2 leading-snug">
                  {article.headline}
                </h4>
                {article.summary && (
                  <p className="mt-1.5 text-[11px] text-text-secondary/80 line-clamp-2 leading-relaxed">
                    {article.summary}
                  </p>
                )}
              </div>

              <div className="mt-2.5 flex items-center justify-between pt-2 border-t border-cyan-500/10 text-[10px] font-mono text-cyan-400/80">
                <span>Read Full Report</span>
                <ExternalLink className="h-3 w-3 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-transform" />
              </div>
            </a>
          ))}
        </div>
      )}
    </div>
  );
}
