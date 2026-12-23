"use client";

import React from "react";
import Link from "next/link";
import {
  Bell,
  Clock,
  ExternalLink,
  ShieldAlert,
  Radio,
} from "lucide-react";
import { useAlerts } from "../../../features/alerts/hooks/useAlerts";
import { useNotifications } from "../../../features/notifications/hooks/useNotifications";
import { CompanyLogo } from "./CompanyLogo";
import { type StockData, VERIFIED_STOCKS } from "./types";

interface AlertsAndActivitySectionProps {
  stocks?: StockData[];
}

export const AlertsAndActivitySection: React.FC<AlertsAndActivitySectionProps> = ({ stocks }) => {
  const catalogStocks = stocks && stocks.length > 0 ? stocks : VERIFIED_STOCKS;
  const { data: alertsData } = useAlerts();
  const { data: notificationsData } = useNotifications();

  // Real alerts from API — no misleading mock data
  const activeAlerts = React.useMemo(() => {
    if (!alertsData?.items || alertsData.items.length === 0) {
      return [];
    }

    return alertsData.items.slice(0, 3).map((a) => {
      const sym = a.symbol || "EQUITY";
      const clean = sym.replace(/\.(NS|BO)$/i, "").toUpperCase();
      const matched = catalogStocks.find(
        (s) => s.symbol.toUpperCase() === clean || s.canonicalSymbol.toUpperCase() === sym.toUpperCase()
      );
      return {
        id: a.id,
        symbol: clean,
        name: matched?.name,
        condition: `${a.condition_type.toUpperCase()} ₹${Number(a.threshold).toLocaleString("en-IN")}`,
        status: a.is_active ? "ARMED" : "TRIGGERED",
        created: a.is_active ? "Active Monitor" : "Triggered",
        branding: matched?.branding,
        logoUrl: matched?.logoUrl ?? null,
        logoBg: matched?.logoBg ?? null,
        logoPadding: matched?.logoPadding ?? null,
      };
    });
  }, [alertsData, catalogStocks]);

  // Real notifications from API — no misleading mock data
  const recentNotifications = React.useMemo(() => {
    if (!notificationsData?.items || notificationsData.items.length === 0) {
      return [];
    }

    return notificationsData.items.slice(0, 3).map((n) => ({
      id: n.id,
      title: n.title,
      message: n.body,
      read: n.is_read,
      time: new Date(n.created_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
    }));
  }, [notificationsData]);

  return (
    <div
      className="relative rounded-2xl border border-slate-200 dark:border-cyan-500/20 bg-white dark:bg-gradient-to-b dark:from-[#03111e]/90 dark:via-[#020b14]/95 dark:to-[#01080e]/95 p-6 backdrop-blur-2xl shadow-[0_4px_20px_-2px_rgba(15,23,42,0.06),0_1px_3px_rgba(15,23,42,0.04)] dark:shadow-[0_8px_32px_rgba(0,0,0,0.6),0_0_24px_rgba(0,240,255,0.06)] transition-all"
      data-testid="alerts-activity-section"
    >
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-100 dark:border-cyan-500/15">
        <div className="flex items-center gap-3">
          <div className="h-10 w-10 rounded-xl bg-cyan-50 dark:bg-cyan-500/10 border border-cyan-200 dark:border-cyan-500/30 flex items-center justify-center text-cyan-600 dark:text-cyan-400 shadow-sm dark:shadow-[0_0_15px_rgba(0,240,255,0.2)]">
            <Radio className="h-5 w-5 animate-pulse text-cyan-600 dark:text-cyan-400" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-base font-semibold tracking-tight text-slate-900 dark:text-white">
                Alerts &amp; Intelligence Telemetry
              </h3>
              <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-mono font-medium bg-cyan-50 dark:bg-cyan-950/60 text-cyan-800 dark:text-cyan-300 border border-cyan-200 dark:border-cyan-500/30">
                LIVE BUS
              </span>
            </div>
            <p className="text-xs text-slate-500 dark:text-text-secondary mt-0.5">
              Active algorithmic monitors, price thresholds &amp; event triggers
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <Link
            href="/dashboard/alerts"
            className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl text-xs font-medium text-cyan-800 dark:text-cyan-300 bg-cyan-50 dark:bg-cyan-950/30 hover:bg-cyan-100 dark:hover:bg-cyan-900/40 border border-cyan-200 dark:border-cyan-500/30 transition-all"
          >
            <span>Alerts</span>
            <ExternalLink className="h-3 w-3 text-cyan-600 dark:text-cyan-400" />
          </Link>
          <Link
            href="/dashboard/notifications"
            className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl text-xs font-medium text-cyan-800 dark:text-cyan-300 bg-cyan-50 dark:bg-cyan-950/30 hover:bg-cyan-100 dark:hover:bg-cyan-900/40 border border-cyan-200 dark:border-cyan-500/30 transition-all"
          >
            <span>Notifications</span>
            <ExternalLink className="h-3 w-3 text-cyan-600 dark:text-cyan-400" />
          </Link>
        </div>
      </div>

      {/* Two Column Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">
        {/* Column 1: Active Alert Monitors */}
        <div className="space-y-2">
          <div className="text-[11px] font-mono uppercase text-slate-500 dark:text-text-secondary flex items-center justify-between">
            <span className="flex items-center gap-1.5">
              <ShieldAlert className="h-3.5 w-3.5 text-amber-500 dark:text-amber-400" /> Active Price &amp; Indicator Monitors
            </span>
            <span className="text-[10px] text-slate-400 dark:text-text-secondary/70">{activeAlerts.length} Active</span>
          </div>

          <div className="space-y-2">
            {activeAlerts.length > 0 ? (
              activeAlerts.map((alert) => (
                <div
                  key={alert.id}
                  className="p-2.5 rounded-xl bg-slate-50 dark:bg-[#041422]/50 border border-slate-200 dark:border-cyan-500/10 flex items-center justify-between text-xs"
                >
                  <div className="flex items-center gap-2.5">
                    <CompanyLogo
                      symbol={alert.symbol}
                      name={alert.name}
                      branding={alert.branding}
                      logoUrl={alert.logoUrl}
                      logoBg={alert.logoBg}
                      logoPadding={alert.logoPadding}
                      size="sm"
                    />
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="font-bold font-mono text-slate-900 dark:text-white">{alert.symbol}</span>
                        <span className="font-mono text-[11px] text-slate-500 dark:text-text-secondary">
                          {alert.condition}
                        </span>
                      </div>
                      <div className="text-[10px] text-slate-400 dark:text-text-secondary mt-0.5">{alert.created}</div>
                    </div>
                  </div>

                  <span
                    className={`px-2 py-0.5 rounded-md text-[10px] font-mono font-semibold ${
                      alert.status === "TRIGGERED"
                        ? "bg-rose-50 dark:bg-rose-500/15 text-rose-700 dark:text-rose-400 border border-rose-200 dark:border-rose-500/30 animate-pulse"
                        : "bg-emerald-50 dark:bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border border-emerald-200 dark:border-emerald-500/20"
                    }`}
                  >
                    {alert.status}
                  </span>
                </div>
              ))
            ) : (
              <div className="p-4 rounded-xl bg-slate-50/50 dark:bg-[#041422]/30 border border-slate-200/80 dark:border-cyan-500/10 text-center text-xs">
                <p className="font-medium text-slate-700 dark:text-slate-300">No active alerts</p>
                <p className="text-[11px] mt-0.5 text-slate-500 dark:text-text-secondary">Configure alerts to track price thresholds or RSI conditions.</p>
                <Link
                  href="/dashboard/alerts"
                  className="mt-2 inline-flex items-center gap-1 text-[11px] font-medium text-cyan-600 dark:text-cyan-400 hover:underline"
                >
                  Create an alert &rarr;
                </Link>
              </div>
            )}
          </div>
        </div>

        {/* Column 2: Recent Notifications */}
        <div className="space-y-2">
          <div className="text-[11px] font-mono uppercase text-slate-500 dark:text-text-secondary flex items-center justify-between">
            <span className="flex items-center gap-1.5">
              <Bell className="h-3.5 w-3.5 text-cyan-600 dark:text-cyan-400" /> System Broadcasts &amp; Activity
            </span>
            <Link
              href="/dashboard/notifications"
              className="text-[10px] font-medium text-cyan-600 dark:text-cyan-400 hover:underline"
            >
              Mark Read
            </Link>
          </div>

          <div className="space-y-2">
            {recentNotifications.length > 0 ? (
              recentNotifications.map((n) => (
                <div
                  key={n.id}
                  className={`p-2.5 rounded-xl border text-xs transition-colors ${
                    !n.read
                      ? "bg-cyan-50/70 dark:bg-cyan-500/10 border-cyan-300 dark:border-cyan-500/30"
                      : "bg-slate-50 dark:bg-[#041422]/50 border-slate-200 dark:border-cyan-500/10"
                  }`}
                >
                  <div className="flex items-center justify-between mb-0.5">
                    <div className="flex items-center gap-1.5">
                      {!n.read && (
                        <span className="h-1.5 w-1.5 rounded-full bg-cyan-500 dark:bg-cyan-400 animate-pulse" />
                      )}
                      <span className="font-semibold text-slate-900 dark:text-white text-xs">{n.title}</span>
                    </div>
                    <span className="text-[10px] font-mono text-slate-500 dark:text-text-secondary flex items-center gap-1">
                      <Clock className="h-2.5 w-2.5" /> {n.time}
                    </span>
                  </div>
                  <div className="text-[11px] text-slate-500 dark:text-text-secondary line-clamp-1">{n.message}</div>
                </div>
              ))
            ) : (
              <div className="p-4 rounded-xl bg-slate-50/50 dark:bg-[#041422]/30 border border-slate-200/80 dark:border-cyan-500/10 text-center text-xs">
                <p className="font-medium text-slate-700 dark:text-slate-300">No recent notifications</p>
                <p className="text-[11px] mt-0.5 text-slate-500 dark:text-text-secondary">Telemetry broadcasts and alerts will appear here.</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
