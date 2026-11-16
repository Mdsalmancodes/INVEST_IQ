"use client";

import { useState } from "react";
import { MessageSquare, Sparkles, AlertCircle } from "lucide-react";

import { useSentimentAnalysis } from "../hooks/useAi";

export interface SentimentDashboardProps {
  symbol: string;
}

const LABEL_STYLES: Record<string, { bg: string; text: string; border: string }> = {
  positive: { bg: "bg-emerald-950/40", text: "text-[#00DFA2]", border: "border-emerald-500/30" },
  negative: { bg: "bg-rose-950/40", text: "text-[#FF4867]", border: "border-rose-500/30" },
  neutral: { bg: "bg-cyan-950/40", text: "text-cyan-300", border: "border-cyan-500/30" },
};

/**
 * SentimentDashboard — Interactive FinBERT NLP research tool:
 * Lets analysts paste arbitrary financial headlines, earnings call excerpts, or regulatory filings
 * to compute per-sentence sentiment and volume-weighted aggregate market tone.
 */
export function SentimentDashboard({ symbol }: SentimentDashboardProps) {
  const [textInput, setTextInput] = useState("");
  const { mutate, data, isPending, isError, error } = useSentimentAnalysis();

  const handleAnalyze = () => {
    const texts = textInput
      .split("\n")
      .map((line) => line.trim())
      .filter((line) => line.length > 0);
    if (texts.length === 0) return;
    mutate({ symbol, texts });
  };

  return (
    <div className="rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-5 sm:p-6 backdrop-blur-xl shadow-[0_8px_32px_rgba(0,0,0,0.7)]">
      <div className="flex items-center justify-between border-b border-cyan-500/15 pb-4 mb-4">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-cyan-950/60 border border-cyan-500/30 text-cyan-400">
            <MessageSquare className="h-4 w-4" />
          </div>
          <div>
            <h3 className="text-base font-bold text-[#F3F8FC]">Sentiment Analysis</h3>
            <p className="text-[11px] font-mono text-[#91AFC0]">
              Interactive FinBERT NLP Research Console for {symbol}
            </p>
          </div>
        </div>

        <span className="rounded-full bg-cyan-950/80 px-3 py-1 text-xs font-mono text-cyan-300 border border-cyan-500/30">
          NLP TOOL
        </span>
      </div>

      <p className="text-xs text-[#91AFC0] mb-3">
        Paste financial news, company news, or social posts (one per line) for {symbol}.
      </p>

      <div className="space-y-3">
        <textarea
          value={textInput}
          onChange={(event) => setTextInput(event.target.value)}
          placeholder="e.g. Company reports record quarterly profits and raises full-year guidance."
          rows={3}
          className="w-full rounded-xl border border-cyan-500/25 bg-[#020B12] p-3 text-sm font-mono text-[#F3F8FC] placeholder:text-[#91AFC0]/50 focus:border-cyan-400 focus:outline-none focus:ring-2 focus:ring-cyan-500/20 transition-all"
          aria-label="News or social text to analyze"
        />

        <div className="flex justify-end">
          <button
            type="button"
            onClick={handleAnalyze}
            disabled={isPending || textInput.trim().length === 0}
            className="rounded-xl bg-[#00E5F0] px-5 py-2.5 text-xs font-mono font-bold text-black hover:bg-[#00DFA2] disabled:opacity-40 disabled:cursor-not-allowed shadow-[0_0_15px_rgba(0,229,240,0.3)] transition-all flex items-center gap-2"
          >
            <Sparkles className="h-3.5 w-3.5" />
            <span>{isPending ? "Analyzing with FinBERT…" : "Analyze Sentiment"}</span>
          </button>
        </div>
      </div>

      {isError && (
        <div role="alert" className="mt-4 rounded-xl border border-rose-500/40 bg-rose-950/30 p-3 text-xs font-mono text-[#FF4867] flex items-center gap-2">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>Failed to analyze sentiment{error instanceof Error ? `: ${error.message}` : "."}</span>
        </div>
      )}

      {data && (
        <div className="mt-5 rounded-xl border border-cyan-500/20 bg-[#020B12]/80 p-4 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-cyan-500/15 pb-3">
            <div className="flex items-center gap-2">
              <span className="text-xs font-mono text-[#91AFC0]">Aggregate Sentiment:</span>
              <span
                className={`rounded-full px-3 py-0.5 text-xs font-mono font-bold uppercase border ${
                  LABEL_STYLES[data.aggregate_label]?.bg ?? ""
                } ${LABEL_STYLES[data.aggregate_label]?.text ?? ""} ${
                  LABEL_STYLES[data.aggregate_label]?.border ?? ""
                }`}
              >
                {data.aggregate_label}
              </span>
            </div>

            <span className="text-xs font-mono text-[#91AFC0]">
              {data.aggregate_article_count} item(s) analyzed
            </span>
          </div>

          <div className="space-y-1">
            <div className="flex justify-between text-xs font-mono text-[#91AFC0]">
              <span>Aggregate Confidence</span>
              <span className="text-[#F3F8FC] font-bold">
                {Math.round(data.aggregate_confidence * 100)}%
              </span>
            </div>
            <div className="h-2 w-full rounded-full bg-cyan-950/80 overflow-hidden border border-cyan-500/15">
              <div
                className="h-full bg-cyan-400 rounded-full transition-all duration-300"
                style={{ width: `${Math.round(data.aggregate_confidence * 100)}%` }}
              />
            </div>
          </div>

          <div className="space-y-2 pt-2">
            <h4 className="text-[11px] font-mono uppercase text-[#91AFC0]">Sentence Breakdown</h4>
            <ul className="flex flex-col gap-2">
              {data.per_item_scores.map((item, index) => (
                <li
                  key={index}
                  className="rounded-lg border border-cyan-500/15 bg-[#071824]/80 p-3 text-xs font-mono"
                >
                  <div className="flex items-center justify-between mb-1">
                    <span
                      className={`font-bold uppercase ${
                        LABEL_STYLES[item.label]?.text ?? "text-cyan-300"
                      }`}
                    >
                      {item.label}
                    </span>
                    <span className="text-[#91AFC0]">
                      {Math.round(item.confidence * 100)}% confidence
                    </span>
                  </div>
                  {item.source_text && (
                    <p className="text-[#F3F8FC] text-xs font-sans mt-1">{item.source_text}</p>
                  )}
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
}
