"use client";

import {
  ColorType,
  createChart,
  type IChartApi,
  type ISeriesApi,
  LineSeries,
  type LineData,
  LineStyle,
  type Time,
  type UTCTimestamp,
} from "lightweight-charts";
import { useEffect, useRef, useState } from "react";
import { TrendingUp, Info, AlertTriangle, ShieldCheck } from "lucide-react";

import type { MemberForecastResponse } from "../../../lib/ai-api";

export interface EnsembleForecastProps {
  d1?: number;
  d7?: number;
  d30?: number;
}

export interface ForecastChartProps {
  memberForecasts: MemberForecastResponse[];
  excludedModels?: string[];
  exclusionReasons?: Record<string, string>;
  referencePrice?: number;
  ensembleForecast?: EnsembleForecastProps;
  symbol?: string;
  isLoading?: boolean;
  intervalMethodology?: string | null;
  prophetDivergenceNote?: string | null;
  marketDataCutoff?: string | null;
}

const SERIES_COLORS: Record<string, string> = {
  ensemble: "#F3F8FC", // Bright crisp white for consensus ensemble
  lstm: "#00E5F0",     // Neon Cyan
  arima: "#00DFA2",    // Emerald Bullish
  prophet: "#FFBF47",  // Amber Warning
};

function formatINR(val?: number | null): string {
  if (val === undefined || val === null || isNaN(val)) return "—";
  return `₹${val.toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;
}

function formatDelta(current: number, base: number): string {
  if (!base || isNaN(base) || isNaN(current)) return "0.00%";
  const pct = ((current - base) / base) * 100;
  const sign = pct > 0 ? "+" : "";
  return `${sign}${pct.toFixed(2)}%`;
}

/**
 * ForecastChart — Multi-horizon price projections comparing Ensemble, LSTM, ARIMA, and Prophet
 * on a high-fidelity lightweight-charts line canvas with dark cyan terminal styling.
 */
export function ForecastChart({
  memberForecasts,
  excludedModels = [],
  exclusionReasons = {},
  referencePrice,
  ensembleForecast,
  symbol,
  isLoading = false,
  intervalMethodology,
  prophetDivergenceNote,
  marketDataCutoff,
}: ForecastChartProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const seriesMapRef = useRef<Map<string, ISeriesApi<"Line">>>(new Map());

  const [activeTooltip, setActiveTooltip] = useState<{
    dateStr: string;
    horizon: string;
    prices: Record<string, number>;
  } | null>(null);

  // Initialize or re-create the chart when container is attached
  useEffect(() => {
    if (!containerRef.current) return;

    // Clean up any existing chart
    if (chartRef.current) {
      chartRef.current.remove();
      chartRef.current = null;
      seriesMapRef.current.clear();
    }

    const container = containerRef.current;
    const initialWidth = container.clientWidth > 0 ? container.clientWidth : 650;

    const chart = createChart(container, {
      layout: {
        background: { type: ColorType.Solid, color: "transparent" },
        textColor: "#91AFC0",
        fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
        fontSize: 11,
      },
      grid: {
        vertLines: { color: "rgba(0, 229, 240, 0.06)", style: LineStyle.Dotted },
        horzLines: { color: "rgba(0, 229, 240, 0.06)", style: LineStyle.Dotted },
      },
      crosshair: {
        vertLine: {
          color: "rgba(0, 229, 240, 0.4)",
          width: 1,
          style: LineStyle.Dashed,
          labelBackgroundColor: "#0A253A",
        },
        horzLine: {
          color: "rgba(0, 229, 240, 0.4)",
          width: 1,
          style: LineStyle.Dashed,
          labelBackgroundColor: "#0A253A",
        },
      },
      rightPriceScale: {
        borderColor: "rgba(0, 229, 240, 0.2)",
        scaleMargins: { top: 0.15, bottom: 0.15 },
      },
      timeScale: {
        borderColor: "rgba(0, 229, 240, 0.2)",
        timeVisible: true,
        secondsVisible: false,
        fixLeftEdge: true,
        fixRightEdge: true,
      },
      localization: {
        priceFormatter: (price: number) =>
          `₹${price.toLocaleString("en-IN", {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2,
          })}`,
      },
      width: initialWidth,
      height: 320,
    });

    chartRef.current = chart;

    let resizeObserver: ResizeObserver | null = null;
    if (typeof ResizeObserver !== "undefined") {
      resizeObserver = new ResizeObserver((entries) => {
        for (const entry of entries) {
          if (entry.contentRect.width > 0 && chartRef.current) {
            chartRef.current.applyOptions({ width: Math.floor(entry.contentRect.width) });
            chartRef.current.timeScale().fitContent();
          }
        }
      });
      resizeObserver.observe(container);
    }

    const handleResize = () => {
      if (container && chartRef.current) {
        chartRef.current.applyOptions({ width: container.clientWidth });
      }
    };
    window.addEventListener("resize", handleResize);

    return () => {
      resizeObserver?.disconnect();
      window.removeEventListener("resize", handleResize);
      chart.remove();
      chartRef.current = null;
      seriesMapRef.current.clear();
    };
  }, []);

  // Update Series Data whenever forecast data or reference price changes
  useEffect(() => {
    const chart = chartRef.current;
    if (!chart) return;

    // Remove existing series
    for (const series of seriesMapRef.current.values()) {
      try {
        chart.removeSeries(series);
      } catch {
        // Series might have already been cleaned up
      }
    }
    seriesMapRef.current.clear();

    const nowSec = Math.floor(Date.now() / 1000);
    // Align base time to midnight UTC of current day
    const baseDay = Math.floor(nowSec / 86400) * 86400;

    const t0 = baseDay as UTCTimestamp;
    const t1 = (baseDay + 1 * 86400) as UTCTimestamp;
    const t7 = (baseDay + 7 * 86400) as UTCTimestamp;
    const t30 = (baseDay + 30 * 86400) as UTCTimestamp;

    const hasRef = referencePrice !== undefined && referencePrice > 0;
    const refVal = hasRef ? referencePrice : undefined;

    // 1. Add Ensemble line if available
    if (ensembleForecast && (ensembleForecast.d1 || ensembleForecast.d7 || ensembleForecast.d30)) {
      const ensembleSeries = chart.addSeries(LineSeries, {
        color: SERIES_COLORS.ensemble,
        lineWidth: 3,
        title: "ENSEMBLE",
        priceLineVisible: true,
        lastValueVisible: true,
      });

      const ensembleData: LineData<Time>[] = [];
      if (refVal) ensembleData.push({ time: t0, value: refVal });
      if (ensembleForecast.d1) ensembleData.push({ time: t1, value: ensembleForecast.d1 });
      if (ensembleForecast.d7) ensembleData.push({ time: t7, value: ensembleForecast.d7 });
      if (ensembleForecast.d30) ensembleData.push({ time: t30, value: ensembleForecast.d30 });

      if (ensembleData.length >= 2) {
        ensembleSeries.setData(ensembleData);
        seriesMapRef.current.set("ensemble", ensembleSeries);
      }
    }

    // 2. Add Individual Member Forecast Lines (LSTM, ARIMA, PROPHET)
    for (const forecast of memberForecasts) {
      const color = SERIES_COLORS[forecast.model_family] ?? "#00E5F0";
      const isProphet = forecast.model_family === "prophet";

      const series = chart.addSeries(LineSeries, {
        color: color,
        lineWidth: isProphet ? 1 : 2,
        lineStyle: isProphet ? LineStyle.Dashed : LineStyle.Solid,
        title: forecast.model_family.toUpperCase(),
        priceLineVisible: false,
        lastValueVisible: true,
      });

      const pointsData: LineData<Time>[] = [];
      if (refVal) {
        pointsData.push({ time: t0, value: refVal });
      }

      for (const pt of forecast.points) {
        const ptTime = (baseDay + pt.horizon_days * 86400) as UTCTimestamp;
        pointsData.push({
          time: ptTime,
          value: pt.predicted_price,
        });
      }

      // Sort points chronologically
      pointsData.sort((a, b) => (Number(a.time) - Number(b.time)));

      if (pointsData.length >= 2) {
        series.setData(pointsData);
        seriesMapRef.current.set(forecast.model_family, series);
      }
    }

    // 3. Add Uncertainty Interval Bounds (e.g. from LSTM or strongest model)
    const primaryForecast = memberForecasts.find((f) => f.model_family === "lstm") || memberForecasts[0];
    if (primaryForecast && primaryForecast.points.some((p) => p.lower_bound && p.upper_bound)) {
      const upperData: LineData<Time>[] = [];
      const lowerData: LineData<Time>[] = [];

      if (refVal) {
        upperData.push({ time: t0, value: refVal });
        lowerData.push({ time: t0, value: refVal });
      }

      for (const pt of primaryForecast.points) {
        const ptTime = (baseDay + pt.horizon_days * 86400) as UTCTimestamp;
        if (pt.upper_bound) upperData.push({ time: ptTime, value: pt.upper_bound });
        if (pt.lower_bound) lowerData.push({ time: ptTime, value: pt.lower_bound });
      }

      if (upperData.length >= 2) {
        const upperSeries = chart.addSeries(LineSeries, {
          color: "rgba(0, 229, 240, 0.35)",
          lineWidth: 1,
          lineStyle: LineStyle.Dotted,
          title: "LSTM UPPER 95%",
          priceLineVisible: false,
          lastValueVisible: false,
        });
        upperSeries.setData(upperData);
        seriesMapRef.current.set("upper_bound", upperSeries);
      }

      if (lowerData.length >= 2) {
        const lowerSeries = chart.addSeries(LineSeries, {
          color: "rgba(0, 229, 240, 0.35)",
          lineWidth: 1,
          lineStyle: LineStyle.Dotted,
          title: "LSTM LOWER 95%",
          priceLineVisible: false,
          lastValueVisible: false,
        });
        lowerSeries.setData(lowerData);
        seriesMapRef.current.set("lower_bound", lowerSeries);
      }
    }

    // Auto-fit content
    try {
      chart.timeScale().fitContent();
    } catch {
      // fitContent safe guard
    }
  }, [memberForecasts, ensembleForecast, referencePrice]);

  // Extract tabular values for display
  const d1Ensemble = ensembleForecast?.d1;
  const d7Ensemble = ensembleForecast?.d7;
  const d30Ensemble = ensembleForecast?.d30;

  const lstm = memberForecasts.find((m) => m.model_family === "lstm");
  const arima = memberForecasts.find((m) => m.model_family === "arima");
  const prophet = memberForecasts.find((m) => m.model_family === "prophet");

  const getPt = (m: MemberForecastResponse | undefined, days: number) =>
    m?.points.find((p) => p.horizon_days === days);

  const hasData = memberForecasts.length > 0 || (ensembleForecast && (ensembleForecast.d1 || ensembleForecast.d7));

  return (
    <div className="rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-5 sm:p-6 backdrop-blur-xl shadow-[0_8px_32px_rgba(0,0,0,0.7)] flex flex-col justify-between">
      <div>
        {/* Header */}
        <div className="flex flex-wrap items-center justify-between border-b border-cyan-500/15 pb-4 mb-4 gap-3">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-cyan-950/60 border border-cyan-500/30 text-cyan-400">
              <TrendingUp className="h-5 w-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-base font-bold text-[#F3F8FC]">
                  Multi-Horizon Price Projections
                </h3>
                {symbol && (
                  <span className="rounded bg-cyan-950/80 px-2 py-0.5 text-[11px] font-mono text-cyan-300 border border-cyan-500/20">
                    {symbol}
                  </span>
                )}
              </div>
              <p className="text-[11px] font-mono text-[#91AFC0] mt-0.5">
                Reference Base Price:{" "}
                <span className="text-[#F3F8FC] font-semibold">
                  {formatINR(referencePrice)}
                </span>{" "}
                · Anchored at T₀ (Today)
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <span className="rounded-full bg-cyan-950/80 px-3 py-1 text-xs font-mono text-cyan-300 border border-cyan-500/30 flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-cyan-400 animate-pulse" />
              CALIBRATED CONSENSUS
            </span>
          </div>
        </div>

        {/* Lightweight Charts Canvas with relative positioning for loading overlay */}
        <div className="relative w-full">
          <div ref={containerRef} className="w-full min-h-[320px]" />

          {isLoading && (
            <div className="absolute inset-0 flex items-center justify-center bg-[#071824]/80 backdrop-blur-sm z-10 rounded-lg">
              <div className="flex items-center gap-2 text-xs font-mono text-cyan-400">
                <div className="h-4 w-4 rounded-full border-2 border-cyan-400 border-t-transparent animate-spin" />
                Calculating Multi-Horizon Trajectories...
              </div>
            </div>
          )}

          {!isLoading && !hasData && (
            <div className="absolute inset-0 flex items-center justify-center bg-[#071824]/80 z-10 rounded-lg">
              <div className="text-xs font-mono text-[#91AFC0] text-center p-4">
                No active forecasting models available for this symbol.
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Structured Projection Table */}
      <div className="mt-4 border-t border-cyan-500/15 pt-4">
        <h4 className="text-xs font-mono font-semibold text-[#F3F8FC] mb-2 flex items-center gap-1.5">
          <ShieldCheck className="h-3.5 w-3.5 text-cyan-400" />
          Multi-Horizon Price Matrix (INR)
        </h4>
        <div className="overflow-x-auto">
          <table className="w-full text-left font-mono text-xs border-collapse">
            <thead>
              <tr className="border-b border-cyan-500/20 text-[#91AFC0] text-[10px] uppercase">
                <th className="py-2 px-3">Horizon</th>
                <th className="py-2 px-3 text-[#F3F8FC]">Ensemble (Consensus)</th>
                <th className="py-2 px-3 text-cyan-300">LSTM</th>
                <th className="py-2 px-3 text-emerald-400">ARIMA</th>
                <th className="py-2 px-3 text-amber-400">Prophet</th>
                <th className="py-2 px-3 text-right">95% Confidence Band</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-cyan-500/10 text-[11px]">
              {/* Day 1 */}
              <tr className="hover:bg-cyan-950/20 transition-colors">
                <td className="py-2 px-3 font-semibold text-[#F3F8FC]">
                  1-Day (Next Session)
                </td>
                <td className="py-2 px-3 text-[#F3F8FC] font-bold">
                  {formatINR(d1Ensemble)}
                  {referencePrice && d1Ensemble && (
                    <span
                      className={`ml-1.5 text-[10px] ${
                        d1Ensemble >= referencePrice ? "text-emerald-400" : "text-rose-400"
                      }`}
                    >
                      ({formatDelta(d1Ensemble, referencePrice)})
                    </span>
                  )}
                </td>
                <td className="py-2 px-3 text-cyan-300">
                  {formatINR(getPt(lstm, 1)?.predicted_price)}
                </td>
                <td className="py-2 px-3 text-emerald-400">
                  {formatINR(getPt(arima, 1)?.predicted_price)}
                </td>
                <td className="py-2 px-3 text-amber-400">
                  {formatINR(getPt(prophet, 1)?.predicted_price)}
                </td>
                <td className="py-2 px-3 text-right text-[#91AFC0]">
                  {formatINR(getPt(lstm, 1)?.lower_bound)} – {formatINR(getPt(lstm, 1)?.upper_bound)}
                </td>
              </tr>

              {/* Day 7 */}
              <tr className="hover:bg-cyan-950/20 transition-colors">
                <td className="py-2 px-3 font-semibold text-[#F3F8FC]">
                  7-Day (1-Week)
                </td>
                <td className="py-2 px-3 text-[#F3F8FC] font-bold">
                  {formatINR(d7Ensemble)}
                  {referencePrice && d7Ensemble && (
                    <span
                      className={`ml-1.5 text-[10px] ${
                        d7Ensemble >= referencePrice ? "text-emerald-400" : "text-rose-400"
                      }`}
                    >
                      ({formatDelta(d7Ensemble, referencePrice)})
                    </span>
                  )}
                </td>
                <td className="py-2 px-3 text-cyan-300">
                  {formatINR(getPt(lstm, 7)?.predicted_price)}
                </td>
                <td className="py-2 px-3 text-emerald-400">
                  {formatINR(getPt(arima, 7)?.predicted_price)}
                </td>
                <td className="py-2 px-3 text-amber-400">
                  {formatINR(getPt(prophet, 7)?.predicted_price)}
                </td>
                <td className="py-2 px-3 text-right text-[#91AFC0]">
                  {formatINR(getPt(lstm, 7)?.lower_bound)} – {formatINR(getPt(lstm, 7)?.upper_bound)}
                </td>
              </tr>

              {/* Day 30 */}
              <tr className="hover:bg-cyan-950/20 transition-colors">
                <td className="py-2 px-3 font-semibold text-[#F3F8FC]">
                  30-Day (1-Month)
                </td>
                <td className="py-2 px-3 text-[#F3F8FC] font-bold">
                  {formatINR(d30Ensemble)}
                  {referencePrice && d30Ensemble && (
                    <span
                      className={`ml-1.5 text-[10px] ${
                        d30Ensemble >= referencePrice ? "text-emerald-400" : "text-rose-400"
                      }`}
                    >
                      ({formatDelta(d30Ensemble, referencePrice)})
                    </span>
                  )}
                </td>
                <td className="py-2 px-3 text-cyan-300">
                  {formatINR(getPt(lstm, 30)?.predicted_price)}
                </td>
                <td className="py-2 px-3 text-emerald-400">
                  {formatINR(getPt(arima, 30)?.predicted_price)}
                </td>
                <td className="py-2 px-3 text-amber-400">
                  {formatINR(getPt(prophet, 30)?.predicted_price)}
                </td>
                <td className="py-2 px-3 text-right text-[#91AFC0]">
                  {formatINR(getPt(lstm, 30)?.lower_bound)} – {formatINR(getPt(lstm, 30)?.upper_bound)}
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        {/* Legend Pills & Exclusion Explanations */}
        <div className="mt-4 flex flex-wrap items-center justify-between gap-3 text-xs font-mono border-t border-cyan-500/10 pt-3">
          <div className="flex flex-wrap items-center gap-4">
            <span className="flex items-center gap-1.5 text-[#F3F8FC]">
              <span className="h-3 w-3 rounded-full bg-white shadow-[0_0_8px_#FFF]" />
              <span className="font-bold">ENSEMBLE</span>
            </span>
            <span className="flex items-center gap-1.5 text-cyan-300">
              <span className="h-2.5 w-2.5 rounded-full bg-cyan-400 shadow-[0_0_6px_#00E5F0]" />
              <span>LSTM</span>
            </span>
            <span className="flex items-center gap-1.5 text-emerald-400">
              <span className="h-2.5 w-2.5 rounded-full bg-emerald-400 shadow-[0_0_6px_#00DFA2]" />
              <span>ARIMA</span>
            </span>
            <span className="flex items-center gap-1.5 text-amber-400">
              <span className="h-2.5 w-2.5 rounded-full bg-amber-400 shadow-[0_0_6px_#FFBF47]" />
              <span>PROPHET (Phase 7 isolated)</span>
            </span>
            <span className="flex items-center gap-1.5 text-[#91AFC0]/70">
              <span className="h-0.5 w-4 border-b border-dotted border-cyan-400" />
              <span>95% Bounds</span>
            </span>
          </div>

          <div className="text-[11px] text-[#91AFC0] flex items-center gap-1">
            <Info className="h-3.5 w-3.5 text-cyan-400" />
            <span>
              {intervalMethodology ||
                "Statistical 95% Log-Normal PI (z=1.96, trailing daily σ scaled by √h)"}
              {marketDataCutoff ? ` · Cutoff: ${marketDataCutoff.slice(0, 10)}` : ""}
            </span>
          </div>
        </div>

        {/* Honest Prophet Divergence Explanation (Without Forcing Agreement) */}
        {prophetDivergenceNote && (
          <div className="mt-3 p-2.5 rounded-lg bg-cyan-950/30 border border-cyan-500/25 flex items-start gap-2">
            <Info className="h-4 w-4 text-cyan-400 shrink-0 mt-0.5" />
            <div className="text-[11px] font-mono text-[#91AFC0] leading-relaxed">
              <span className="font-bold text-cyan-300">Prophet Divergence Analysis: </span>
              {prophetDivergenceNote}
            </div>
          </div>
        )}

        {/* Excluded Models Callout */}
        {excludedModels.length > 0 && (
          <div className="mt-3 p-2.5 rounded-lg bg-amber-950/30 border border-amber-500/30 flex items-start gap-2">
            <AlertTriangle className="h-4 w-4 text-amber-400 shrink-0 mt-0.5" />
            <div className="text-[11px] font-mono text-amber-300">
              <span className="font-bold">Architectural Isolation Notice: </span>
              {excludedModels.map((m) => (
                <span key={m} className="block mt-0.5">
                  • <span className="font-semibold uppercase">{m}</span>:{" "}
                  {exclusionReasons[m] || "Isolated experimental benchmark (not counted in 4-model directional consensus)"}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}