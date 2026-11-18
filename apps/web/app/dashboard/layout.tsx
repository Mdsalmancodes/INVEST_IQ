"use client";

import Image from "next/image";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useState } from "react";
import { AnimatePresence, motion } from "motion/react";

import { APP_TERMINAL_LABEL } from "../../lib/app-version";
import { authApi } from "../../lib/auth-api";
import { useAuthStore } from "../../store/auth-store";
import { NotificationBell } from "../../features/notifications/components/NotificationBell";
import { ThemeToggle } from "../../features/theme";
import { useRealtimeConnection } from "../../features/realtime/hooks/useRealtimeConnection";

/**
 * Shared dashboard navigation shell — INVEST IQ Financial Intelligence Terminal.
 * Features the official INVEST IQ emblem, live telemetry status, theme toggle,
 * and high-contrast dual-theme navigation.
 */
const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/markets", label: "Markets" },
  { href: "/dashboard/ai", label: "AI Insights" },
  { href: "/dashboard/portfolios", label: "Portfolios" },
  { href: "/dashboard/watchlists", label: "Watchlists" },
  { href: "/dashboard/alerts", label: "Alerts" },
  { href: "/dashboard/notifications", label: "Notifications" },
] as const;

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const accessToken = useAuthStore((state) => state.accessToken);
  const clearSession = useAuthStore((state) => state.clearSession);
  const user = useAuthStore((state) => state.user);
  const { connectionState } = useRealtimeConnection();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const isAdmin = user?.role === "admin";

  const handleLogout = async () => {
    if (accessToken) {
      try {
        await authApi.logoutCurrentSession(accessToken);
      } catch {
        // Best-effort — still clear the local session below even if the
        // server-side blacklist call fails (e.g. token already expired).
      }
    }
    clearSession();
    router.push("/login");
  };

  const navLinkClassName = (href: string, isMobile = false) => {
    const isActive = pathname?.startsWith(href);
    const base = isMobile
      ? "block rounded-lg px-3.5 py-2.5 text-sm font-medium transition-all"
      : "rounded-lg px-3.5 py-2 text-sm font-medium transition-all duration-200";
    return `${base} ${
      isActive
        ? "border border-cyan-600/30 dark:border-cyan-500/30 bg-cyan-600/10 dark:bg-cyan-500/15 text-cyan-800 dark:text-cyan-300 shadow-sm dark:shadow-[0_0_15px_rgba(0,240,255,0.18)] font-semibold"
        : "text-slate-600 dark:text-text-secondary hover:text-slate-900 dark:hover:text-text-primary hover:bg-slate-100 dark:hover:bg-cyan-500/5 hover:border-slate-200 dark:hover:border-cyan-500/10 border border-transparent"
    }`;
  };

  return (
    <div className="min-h-screen bg-background cyber-grid">
      <header className="sticky top-0 z-40 backdrop-blur-2xl bg-white/85 dark:bg-[#02070D]/85 border-b border-slate-200/80 dark:border-cyan-500/20 shadow-[0_4px_20px_rgba(0,0,0,0.04)] dark:shadow-[0_4px_30px_rgba(0,0,0,0.6)] transition-colors">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 sm:px-6 py-3">
          <Link href="/dashboard" className="flex items-center gap-3 group">
            <div className="relative h-10 w-10 rounded-xl overflow-hidden border border-slate-200 dark:border-cyan-500/30 bg-slate-50 dark:bg-[#061521]/90 p-1 shadow-sm dark:shadow-[0_0_15px_rgba(0,240,255,0.25)] group-hover:border-cyan-500 group-hover:shadow-[0_0_22px_rgba(0,240,255,0.35)] transition-all">
              <Image
                src="/invest-iq-logo.png"
                alt="INVEST IQ"
                width={36}
                height={36}
                className="object-contain"
                priority
              />
            </div>
            <div className="flex flex-col">
              <span className="text-base font-bold tracking-wider text-text-primary group-hover:text-primary transition-colors">
                INVEST <span className="text-primary font-black">IQ</span>
              </span>
              <span className="text-[10px] font-mono tracking-widest text-text-secondary/70 uppercase">
                {APP_TERMINAL_LABEL}
              </span>
            </div>
          </Link>

          {/* Telemetry live status */}
          <div className="hidden lg:flex items-center gap-2 px-3 py-1 rounded-full border border-slate-200 dark:border-cyan-500/20 bg-slate-50 dark:bg-cyan-950/20 text-xs font-mono text-slate-700 dark:text-cyan-300">
            <span className="relative flex h-2 w-2">
              <span
                className={`animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 ${
                  connectionState === "connected"
                    ? "bg-emerald-400"
                    : connectionState === "connecting" || connectionState === "reconnecting"
                    ? "bg-amber-400"
                    : "bg-slate-400"
                }`}
              />
              <span
                className={`relative inline-flex rounded-full h-2 w-2 ${
                  connectionState === "connected"
                    ? "bg-emerald-500"
                    : connectionState === "connecting" || connectionState === "reconnecting"
                    ? "bg-amber-500"
                    : "bg-slate-500"
                }`}
              />
            </span>
            <span>
              {connectionState === "connected"
                ? "STREAM: CONNECTED"
                : connectionState === "connecting"
                ? "STREAM: CONNECTING"
                : connectionState === "reconnecting"
                ? "STREAM: RECONNECTING"
                : "STREAM: OFFLINE"}
            </span>
          </div>

          {/* Desktop nav */}
          <nav className="hidden items-center gap-1.5 md:flex">
            {NAV_ITEMS.map((item) => (
              <Link key={item.href} href={item.href} className={navLinkClassName(item.href)}>
                {item.label}
              </Link>
            ))}
          </nav>

          {/* Desktop Actions: Admin Badge, Theme Toggle, Notifications, Disconnect */}
          <div className="hidden md:flex items-center gap-2.5">
            {isAdmin && (
              <span className="rounded-md border border-cyan-500/40 bg-cyan-950/60 px-2 py-0.5 text-[10px] font-mono font-bold tracking-wider text-cyan-300">
                ADMIN
              </span>
            )}
            <ThemeToggle />
            <NotificationBell />
            <button
              type="button"
              onClick={handleLogout}
              className="rounded-lg border border-red-500/20 bg-red-500/5 px-3.5 py-1.5 text-xs font-medium text-red-500 dark:text-red-400 transition-all hover:bg-red-500/15 hover:border-red-500/40"
            >
              Disconnect
            </button>
          </div>

          {/* Mobile Actions: Theme Toggle + Bell + Menu Toggle */}
          <div className="flex md:hidden items-center gap-2">
            <ThemeToggle size="sm" />
            <NotificationBell />
            <button
              type="button"
              onClick={() => setMobileMenuOpen((open) => !open)}
              aria-label={mobileMenuOpen ? "Close menu" : "Open menu"}
              aria-expanded={mobileMenuOpen}
              className="flex h-10 w-10 items-center justify-center rounded-lg text-text-primary"
            >
              <motion.span
                animate={{ rotate: mobileMenuOpen ? 45 : 0, y: mobileMenuOpen ? 6 : 0 }}
                className="absolute block h-0.5 w-5 bg-current"
              />
              <motion.span
                animate={{ opacity: mobileMenuOpen ? 0 : 1 }}
                className="absolute block h-0.5 w-5 bg-current"
              />
              <motion.span
                animate={{ rotate: mobileMenuOpen ? -45 : 0, y: mobileMenuOpen ? -6 : 0 }}
                className="absolute block h-0.5 w-5 bg-current"
              />
            </button>
          </div>
        </div>

        <AnimatePresence>
          {mobileMenuOpen && (
            <motion.nav
              initial={{ height: 0, opacity: 0 }}
              animate={{ height: "auto", opacity: 1 }}
              exit={{ height: 0, opacity: 0 }}
              transition={{ duration: 0.2 }}
              className="overflow-hidden border-t border-slate-200 dark:border-[var(--glass-border)] bg-white/95 dark:bg-[#02070D]/95 backdrop-blur-xl md:hidden"
            >
              <div className="flex flex-col gap-1 px-4 py-3">
                {NAV_ITEMS.map((item) => (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={() => setMobileMenuOpen(false)}
                    className={navLinkClassName(item.href, true)}
                  >
                    {item.label}
                  </Link>
                ))}
                <button
                  type="button"
                  onClick={() => {
                    setMobileMenuOpen(false);
                    void handleLogout();
                  }}
                  className="block rounded-md px-3 py-2.5 text-left text-sm font-medium text-red-500 dark:text-red-400 hover:bg-red-500/10"
                >
                  Log out
                </button>
              </div>
            </motion.nav>
          )}
        </AnimatePresence>
      </header>

      <motion.main
        key={pathname}
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.25, ease: "easeOut" }}
      >
        {children}
      </motion.main>
    </div>
  );
}
