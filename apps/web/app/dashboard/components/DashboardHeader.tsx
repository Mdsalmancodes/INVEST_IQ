"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import {
  Clock,
  Cpu,
  RefreshCw,
  Bookmark,
  Briefcase,
  Compass,
} from "lucide-react";

import { APP_BRAND_TERMINAL_LABEL } from "../../../lib/app-version";
import { useAuthStore } from "../../../store/auth-store";
import { useMarketStatus } from "../../../features/market-data/hooks/useMarketData";

export interface DashboardHeaderProps {
  onRefreshAll?: () => void;
  isRefreshing?: boolean;
}

export function DashboardHeader({ onRefreshAll, isRefreshing = false }: DashboardHeaderProps) {
  const user = useAuthStore((state) => state.user);
  const [currentTime, setCurrentTime] = useState<string>("");
  const [istTime, setIstTime] = useState<string>("");

  const { data: marketStatusData } = useMarketStatus();

  useEffect(() => {
    const updateClock = () => {
      const now = new Date();
      setCurrentTime(
        now.toLocaleTimeString("en-US", {
          hour: "2-digit",
          minute: "2-digit",
          second: "2-digit",
          hour12: true,
          timeZone: "UTC",
        })
      );
      setIstTime(
        now.toLocaleTimeString("en-IN", {
          timeZone: "Asia/Kolkata",
          hour: "2-digit",
          minute: "2-digit",
          second: "2-digit",
          hour12: true,
        })
      );
    };

    updateClock();
    const interval = setInterval(updateClock, 1000);
    return () => clearInterval(interval);
  }, []);

  // Determine market session status (NSE: 9:15 AM - 3:30 PM IST, Mon-Fri)
  const isMarketOpen = () => {
    if (marketStatusData && typeof marketStatusData.is_open === "boolean") {
      return marketStatusData.is_open;
    }

    const now = new Date();
    const istOffset = 5.5 * 60 * 60 * 1000;
    const istDate = new Date(now.getTime() + istOffset);
    const day = istDate.getUTCDay();
    if (day === 0 || day === 6) return false;

    const hours = istDate.getUTCHours();
    const minutes = istDate.getUTCMinutes();
    const currentMins = hours * 60 + minutes;

    return currentMins >= 555 && currentMins <= 930;
  };

  const marketActive = isMarketOpen();

  const formattedDate = new Date().toLocaleDateString("en-US", {
    weekday: "long",
    year: "numeric",
    month: "short",
    day: "numeric",
  });

  return (
    <div
      data-testid="dashboard-header"
      className="relative overflow-hidden rounded-2xl border border-slate-200 dark:border-cyan-500/25 bg-white dark:bg-gradient-to-r dark:from-[#030d17]/95 dark:via-[#061826]/90 dark:to-[#020b14]/95 p-5 sm:p-6 backdrop-blur-2xl shadow-[0_4px_20px_-2px_rgba(15,23,42,0.06),0_1px_3px_rgba(15,23,42,0.04)] dark:shadow-[0_8px_32px_rgba(0,0,0,0.6),0_0_24px_rgba(0,240,255,0.08)] transition-all"
    >
      {/* Subtle ambient lighting */}
      <div className="pointer-events-none absolute -left-20 -top-20 h-64 w-64 rounded-full bg-cyan-500/05 dark:bg-cyan-500/10 blur-3xl" />
      <div className="pointer-events-none absolute -right-20 -bottom-20 h-64 w-64 rounded-full bg-emerald-500/05 dark:bg-emerald-500/10 blur-3xl" />

      <div className="relative z-10 flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
        {/* Left: Terminal Welcome & Identification */}
        <div className="space-y-1.5">
          <div className="flex flex-wrap items-center gap-2.5">
            <div className="flex items-center gap-1.5 rounded-full border border-slate-200 dark:border-cyan-500/30 bg-slate-100 dark:bg-cyan-950/40 px-3 py-0.5 text-[11px] font-mono font-medium tracking-wider text-cyan-800 dark:text-cyan-300 shadow-sm dark:shadow-[0_0_12px_rgba(0,240,255,0.15)]">
              <span className="relative flex h-2 w-2">
                <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-cyan-400 opacity-75" />
                <span className="relative inline-flex h-2 w-2 rounded-full bg-cyan-500" />
              </span>
              {APP_BRAND_TERMINAL_LABEL}
            </div>

            <span className="rounded-full border border-emerald-200 dark:border-emerald-500/30 bg-emerald-50 dark:bg-emerald-950/40 px-2.5 py-0.5 text-[11px] font-mono font-semibold text-emerald-700 dark:text-emerald-300">
              {user?.role ? user.role.toUpperCase().replace("_", " ") : "QUANT TRADER"}
            </span>

            <span className="text-xs font-mono text-slate-400 dark:text-text-secondary/60">|</span>

            <span className="text-xs font-mono text-slate-600 dark:text-text-secondary">{formattedDate}</span>
          </div>

          <h1 className="text-xl font-black tracking-tight text-slate-900 dark:text-white sm:text-2xl md:text-3xl">
            Financial Intelligence{" "}
            <span className="bg-gradient-to-r from-cyan-600 via-teal-600 to-emerald-600 dark:from-cyan-400 dark:via-teal-300 dark:to-emerald-400 bg-clip-text text-transparent">
              Command Center
            </span>
          </h1>
        </div>

        {/* Right: Operational Status, Real-Time Clock & Quick Navigation */}
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center lg:flex-col lg:items-end">
          {/* Real-time telemetry pills */}
          <div className="flex flex-wrap items-center gap-2">
            {/* Market Session Status */}
            <div
              className={`flex items-center gap-2 rounded-xl border px-3 py-1.5 text-xs font-mono ${
                marketActive
                  ? "border-emerald-200 dark:border-emerald-500/30 bg-emerald-50 dark:bg-emerald-950/30 text-emerald-700 dark:text-emerald-300 shadow-sm dark:shadow-[0_0_12px_rgba(0,255,194,0.15)]"
                  : "border-amber-200 dark:border-amber-500/30 bg-amber-50 dark:bg-amber-950/30 text-amber-700 dark:text-amber-300"
              }`}
            >
              <span className="relative flex h-2 w-2">
                <span
                  className={`absolute inline-flex h-full w-full animate-ping rounded-full opacity-75 ${
                    marketActive ? "bg-emerald-400" : "bg-amber-400"
                  }`}
                />
                <span
                  className={`relative inline-flex h-2 w-2 rounded-full ${
                    marketActive ? "bg-emerald-500" : "bg-amber-500"
                  }`}
                />
              </span>
              <span>NSE: {marketActive ? "SESSION OPEN" : "MARKET CLOSED"}</span>
            </div>

            {/* Live Dual Clocks */}
            <div className="flex items-center gap-1.5 rounded-xl border border-slate-200 dark:border-cyan-500/20 bg-slate-50 dark:bg-[#04121d]/90 px-3 py-1.5 font-mono text-xs text-slate-800 dark:text-text-primary">
              <Clock className="h-3.5 w-3.5 text-cyan-600 dark:text-cyan-400" />
              <span>IST: {istTime || "--:--:--"}</span>
              <span className="text-slate-400 dark:text-text-secondary/50">|</span>
              <span className="text-slate-500 dark:text-text-secondary">UTC: {currentTime || "--:--:--"}</span>
            </div>

            {/* Refresh Action */}
            {onRefreshAll && (
              <button
                type="button"
                onClick={onRefreshAll}
                disabled={isRefreshing}
                aria-label="Refresh telemetry"
                className="flex items-center gap-1.5 rounded-xl border border-slate-200 dark:border-cyan-500/30 bg-white dark:bg-cyan-500/10 px-3 py-1.5 text-xs font-mono font-medium text-cyan-700 dark:text-cyan-300 shadow-sm transition-all hover:bg-cyan-50 dark:hover:bg-cyan-500/20 hover:border-cyan-500/40 dark:hover:border-cyan-400 disabled:opacity-50"
              >
                <RefreshCw className={`h-3.5 w-3.5 ${isRefreshing ? "animate-spin" : ""}`} />
                <span>Sync</span>
              </button>
            )}
          </div>

          {/* Quick Action Shortcuts */}
          <div className="flex flex-wrap items-center gap-2">
            <Link
              href="/dashboard/ai"
              className="flex items-center gap-1.5 rounded-lg border border-slate-200 dark:border-cyan-500/20 bg-slate-50 dark:bg-cyan-950/30 px-2.5 py-1 text-xs font-medium text-cyan-800 dark:text-cyan-300 shadow-sm transition-colors hover:border-cyan-500/40 hover:bg-cyan-50 dark:hover:bg-cyan-900/40"
            >
              <Cpu className="h-3.5 w-3.5 text-cyan-600 dark:text-cyan-400" />
              <span>AI Insights</span>
            </Link>

            <Link
              href="/dashboard/portfolios"
              className="flex items-center gap-1.5 rounded-lg border border-slate-200 dark:border-cyan-500/20 bg-slate-50 dark:bg-cyan-950/30 px-2.5 py-1 text-xs font-medium text-cyan-800 dark:text-cyan-300 shadow-sm transition-colors hover:border-cyan-500/40 hover:bg-cyan-50 dark:hover:bg-cyan-900/40"
            >
              <Briefcase className="h-3.5 w-3.5 text-cyan-600 dark:text-cyan-400" />
              <span>Portfolios</span>
            </Link>

            <Link
              href="/dashboard/watchlists"
              className="flex items-center gap-1.5 rounded-lg border border-slate-200 dark:border-cyan-500/20 bg-slate-50 dark:bg-cyan-950/30 px-2.5 py-1 text-xs font-medium text-cyan-800 dark:text-cyan-300 shadow-sm transition-colors hover:border-cyan-500/40 hover:bg-cyan-50 dark:hover:bg-cyan-900/40"
            >
              <Bookmark className="h-3.5 w-3.5 text-cyan-600 dark:text-cyan-400" />
              <span>Watchlists</span>
            </Link>

            <Link
              href="/markets"
              className="flex items-center gap-1.5 rounded-lg border border-slate-200 dark:border-cyan-500/20 bg-slate-50 dark:bg-cyan-950/30 px-2.5 py-1 text-xs font-medium text-cyan-800 dark:text-cyan-300 shadow-sm transition-colors hover:border-cyan-500/40 hover:bg-cyan-50 dark:hover:bg-cyan-900/40"
            >
              <Compass className="h-3.5 w-3.5 text-cyan-600 dark:text-cyan-400" />
              <span>Markets</span>
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
