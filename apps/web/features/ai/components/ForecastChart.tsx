"use client";

import {
  ColorType,
  createChart,
  type IChartApi,
  type ISeriesApi,
  LineSeries,
  type LineData,
  type Time,
  type UTCTimestamp,
} from "lightweight-charts";
import { useEffect, useRef } from "react";
import { TrendingUp } from "lucide-react";

import type { MemberForecastResponse } from "../../../lib/ai-api";

export interface ForecastChartProps {
  memberForecasts: MemberForecastResponse[];
  excludedModels?: string[];
}

const SERIES_COLORS: Record<string, string> = {
  lstm: "#00E5F0",    // Neon Cyan
  arima: "#00DFA2",   // Emerald Bullish
  prophet: "#FFBF47", // Amber Warning
};

function toChartData(
  forecast: MemberForecastResponse,
  baseTime: number
): LineData<Time>[] {
  return forecast.points.map((point) => ({
    time: (baseTime + point.horizon_days * 86_400) as UTCTimestamp,
    value: point.predicted_price,
  }));
}

/**
 * ForecastChart — Multi-horizon price projections comparing LSTM, ARIMA, and Prophet
 * on a high-fidelity lightweight-charts line canvas with custom terminal styling.
 */
export function ForecastChart({ memberForecasts, excludedModels = [] }: ForecastChartProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const seriesRefs = useRef<Map<string, ISeriesApi<"Line">>>(new Map());

  useEffect(() => {
    if (!containerRef.current) return;

    const initialWidth = containerRef.current.clientWidth || 600;
    const chart = createChart(containerRef.current, {
      layout: {
        background: { type: ColorType.Solid, color: "transparent" },
        textColor: "#91AFC0",
      },
      grid: {
        vertLines: { color: "rgba(0, 229, 240, 0.08)" },
        horzLines: { color: "rgba(0, 229, 240, 0.08)" },
      },
      width: initialWidth,
      height: 300,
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
      resizeObserver.observe(containerRef.current);
    }

    const handleResize = () => {
      if (containerRef.current && chartRef.current) {
        chartRef.current.applyOptions({ width: containerRef.current.clientWidth });
      }
    };
    window.addEventListener("resize", handleResize);

    return () => {
      resizeObserver?.disconnect();
      window.removeEventListener("resize", handleResize);
      chart.remove();
      chartRef.current = null;
      seriesRefs.current.clear();
    };
  }, []);

  useEffect(() => {
    const chart = chartRef.current;
    if (!chart) return;

    for (const series of seriesRefs.current.values()) {
      chart.removeSeries(series);
    }
    seriesRefs.current.clear();

    const baseTime = Math.floor(Date.now() / 1000);
    for (const forecast of memberForecasts) {
      const series = chart.addSeries(LineSeries, {
        color: SERIES_COLORS[forecast.model_family] ?? "#00E5F0",
        lineWidth: 2,
        title: forecast.model_family.toUpperCase(),
      });
      series.setData(toChartData(forecast, baseTime));
      seriesRefs.current.set(forecast.model_family, series);
    }
    chart.timeScale().fitContent();
  }, [memberForecasts]);

  if (memberForecasts.length === 0) {
    return (
      <div className="flex h-72 items-center justify-center rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-5 text-sm font-mono text-[#91AFC0]">
        No forecasting models were available for this symbol.
      </div>
    );
  }

  return (
    <div className="rounded-2xl border border-cyan-500/20 bg-[#071824]/90 p-5 sm:p-6 backdrop-blur-xl shadow-[0_8px_32px_rgba(0,0,0,0.7)] flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between border-b border-cyan-500/15 pb-4 mb-4">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-cyan-950/60 border border-cyan-500/30 text-cyan-400">
              <TrendingUp className="h-4 w-4" />
            </div>
            <div>
              <h3 className="text-base font-bold text-[#F3F8FC]">
                Multi-Horizon Price Projections
              </h3>
              <p className="text-[11px] font-mono text-[#91AFC0]">
                Time-Series Trajectories (1-Day, 7-Day, 30-Day Horizons)
              </p>
            </div>
          </div>

          <span className="rounded-full bg-cyan-950/80 px-3 py-1 text-xs font-mono text-cyan-300 border border-cyan-500/30">
            TIME-SERIES
          </span>
        </div>

        {/* Lightweight Charts Canvas */}
        <div ref={containerRef} className="w-full min-h-[300px]" />
      </div>

      {/* Model Legend with Confidence & Horizons */}
      <div className="mt-4 border-t border-cyan-500/15 pt-3">
        <div className="flex flex-wrap items-center justify-between gap-3 text-xs font-mono">
          <div className="flex flex-wrap items-center gap-4">
            {memberForecasts.map((forecast) => (
              <span key={forecast.model_family} className="flex items-center gap-1.5 text-[#F3F8FC]">
                <span
                  className="h-2.5 w-2.5 rounded-full shadow-[0_0_6px_currentColor]"
                  style={{
                    backgroundColor: SERIES_COLORS[forecast.model_family] ?? "#00E5F0",
                    color: SERIES_COLORS[forecast.model_family] ?? "#00E5F0",
                  }}
                />
                <span>
                  {forecast.model_family.toUpperCase()} ({Math.round(forecast.confidence * 100)}%)
                </span>
              </span>
            ))}
          </div>

          <span className="text-[11px] text-[#91AFC0]">
            Horizons: 1D (Next-Day) · 7D · 30D
          </span>
        </div>

        {excludedModels.length > 0 && (
          <p className="mt-2 text-[10px] font-mono text-amber-400">
            Excluded models: {excludedModels.join(", ")}
          </p>
        )}
      </div>
    </div>
  );
}
