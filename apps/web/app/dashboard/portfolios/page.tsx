"use client";

import Image from "next/image";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { motion } from "motion/react";
import { zodResolver } from "@hookform/resolvers/zod";
import {
  createPortfolioSchema,
  type CreatePortfolioFormValues,
} from "@investiq/validation";

import { CyberMarketChart } from "../../../features/portfolio/components/CyberMarketChart";
import { StockSpotlight } from "../../../features/portfolio/components/StockSpotlight";
import {
  useCreatePortfolio,
  usePortfolios,
} from "../../../features/portfolio/hooks/usePortfolios";
import { APP_TERMINAL_LABEL } from "../../../lib/app-version";
import { ApiError } from "../../../lib/auth-api";
import { useAuthStore } from "../../../store/auth-store";

/**
 * Portfolio list dashboard — Cybernetic Dark Teal & Cyan edition.
 */
export default function PortfoliosPage() {
  const router = useRouter();

  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const isBootstrapping = useAuthStore((state) => state.isBootstrapping);

  const { data, isLoading, isError, error } = usePortfolios();
  const createPortfolio = useCreatePortfolio();

  const [serverError, setServerError] = useState<string | null>(null);
  const [showCreateForm, setShowCreateForm] = useState(false);

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<CreatePortfolioFormValues>({
    resolver: zodResolver(createPortfolioSchema),
    defaultValues: {
      name: "",
      baseCurrency: "INR",
      isPaper: true,
    },
  });

  useEffect(() => {
    if (!isBootstrapping && !isAuthenticated) {
      router.replace("/login?redirectTo=%2Fdashboard%2Fportfolios");
    }
  }, [isAuthenticated, isBootstrapping, router]);

  if (isBootstrapping || !isAuthenticated) {
    return null;
  }

  const onCreate = async (values: CreatePortfolioFormValues) => {
    setServerError(null);

    try {
      await createPortfolio.mutateAsync({
        name: values.name,
        base_currency: values.baseCurrency,
        is_paper: values.isPaper,
      });

      reset({
        name: "",
        baseCurrency: "INR",
        isPaper: true,
      });

      setShowCreateForm(false);
    } catch (err) {
      setServerError(
        err instanceof ApiError ? err.message : "Failed to create portfolio."
      );
    }
  };

  const totalPortfolios = data?.items.length ?? 0;

  return (
    <main className="min-h-screen bg-background px-4 sm:px-6 py-8">
      <div className="mx-auto max-w-7xl space-y-8">
        {/* Cybernetic HUD Hero Banner */}
        <div className="relative overflow-hidden rounded-3xl border border-cyan-500/25 bg-[#030d17] shadow-[0_0_40px_rgba(0,0,0,0.8)]">
          {/* Background image from user */}
          <div className="absolute inset-0 opacity-40 mix-blend-screen overflow-hidden">
            <Image
              src="/invest-iq-banner.png"
              alt="INVEST IQ Cybernetic Environment"
              fill
              className="object-cover object-center"
              priority
            />
          </div>

          {/* Vignette and cyber gradients */}
          <div className="absolute inset-0 bg-gradient-to-r from-[#02070D] via-[#02070D]/80 to-transparent" />
          <div className="absolute inset-0 bg-gradient-to-t from-[#02070D] via-transparent to-transparent" />

          {/* Banner content */}
          <div className="relative z-10 p-6 sm:p-10 flex flex-col justify-between min-h-[220px]">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div className="flex items-center gap-2.5 rounded-full border border-cyan-500/30 bg-cyan-950/40 px-3.5 py-1 text-xs font-mono text-cyan-300 backdrop-blur-md">
                <span className="relative flex h-2 w-2">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-cyan-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-2 w-2 bg-cyan-500"></span>
                </span>
                <span>AI DECISION ENGINE ONLINE</span>
              </div>

              <div className="flex items-center gap-2 font-mono text-xs text-text-secondary">
                <span className="hidden sm:inline">DATA STREAM:</span>
                <span className="text-emerald-400 font-bold">WEBSOCKET CONNECTED</span>
              </div>
            </div>

            <div className="my-4 max-w-2xl">
              <h1 className="text-3xl sm:text-4xl lg:text-5xl font-black tracking-tight text-white drop-shadow-md">
                INVEST <span className="bg-gradient-to-r from-cyan-400 to-[#00FFC2] bg-clip-text text-transparent">IQ</span> {APP_TERMINAL_LABEL}
              </h1>
              <p className="mt-2 text-sm sm:text-base text-text-secondary">
                Autonomous algorithmic portfolio telemetry, multi-asset risk intelligence, and machine-learning predictive signals.
              </p>
            </div>

            {/* Quick Metrics Bar */}
            <div className="flex flex-wrap items-center gap-4 sm:gap-8 pt-2 border-t border-cyan-500/15 font-mono text-xs">
              <div>
                <span className="text-text-secondary block">ACTIVE PORTFOLIOS</span>
                <span className="text-lg font-bold text-white">{totalPortfolios}</span>
              </div>
              <div className="h-8 w-[1px] bg-cyan-500/15" />
              <div>
                <span className="text-text-secondary block">CONSENSUS MODELS</span>
                <span className="text-lg font-bold text-cyan-300">4 Active (XGB, RF, LSTM, ARIMA)</span>
              </div>
              <div className="h-8 w-[1px] bg-cyan-500/15" />
              <div>
                <span className="text-text-secondary block">EXECUTION MODE</span>
                <span className="text-lg font-bold text-[#00FFC2]">Simulated Paper Trading</span>
              </div>
            </div>
          </div>
        </div>

        {/* Live Interactive Market Candlestick & Wave Chart */}
        <CyberMarketChart />

        {/* Top 5 Stocks — Real-time Data, Charts & News */}
        <StockSpotlight />

        {/* Portfolios Section */}
        <div>
          <div className="flex items-center justify-between border-b border-cyan-500/15 pb-4">
            <div>
              <h2 className="text-xl font-bold text-text-primary tracking-tight">
                Your Asset Portfolios
              </h2>
              <p className="text-xs font-mono text-text-secondary mt-0.5">
                Select a portfolio to view real-time holdings, AI recommendations, and execute trades
              </p>
            </div>

            <button
              type="button"
              onClick={() => {
                setServerError(null);
                setShowCreateForm((v) => !v);
              }}
              className="rounded-xl border border-cyan-500/30 bg-cyan-500/15 px-4 py-2 text-xs font-mono font-bold text-cyan-300 shadow-[0_0_15px_rgba(0,240,255,0.2)] transition-all hover:bg-cyan-500/25 hover:border-cyan-400 hover:shadow-[0_0_20px_rgba(0,240,255,0.35)]"
            >
              {showCreateForm ? "Cancel" : "+ New Portfolio"}
            </button>
          </div>

          {/* Create Portfolio Form */}
          {showCreateForm && (
            <motion.form
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              onSubmit={handleSubmit(onCreate)}
              noValidate
              className="mt-6 rounded-2xl border border-cyan-500/20 bg-[#061521]/80 backdrop-blur-xl p-6 shadow-2xl flex flex-col gap-4"
            >
              <h3 className="text-sm font-mono uppercase tracking-widest text-cyan-400">
                Initialize New Portfolio
              </h3>

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                {/* Portfolio Name */}
                <div className="flex flex-col gap-1.5">
                  <label htmlFor="name" className="text-xs font-mono text-text-secondary">
                    Portfolio Name
                  </label>
                  <input
                    id="name"
                    type="text"
                    placeholder="e.g. Alpha Momentum Fund"
                    autoComplete="off"
                    className="h-11 rounded-lg border border-cyan-500/20 bg-[#02070D]/90 px-3.5 font-mono text-sm text-text-primary outline-none transition focus:border-cyan-400 focus:shadow-[0_0_12px_rgba(0,240,255,0.25)]"
                    {...register("name")}
                  />
                  {errors.name && (
                    <p role="alert" className="text-xs font-mono text-red-400">
                      {errors.name.message}
                    </p>
                  )}
                </div>

                {/* Base Currency */}
                <div className="flex flex-col gap-1.5">
                  <label htmlFor="baseCurrency" className="text-xs font-mono text-text-secondary">
                    Base Currency
                  </label>
                  <select
                    id="baseCurrency"
                    className="h-11 rounded-lg border border-cyan-500/20 bg-[#02070D]/90 px-3.5 font-mono text-sm text-text-primary outline-none transition focus:border-cyan-400 focus:shadow-[0_0_12px_rgba(0,240,255,0.25)]"
                    {...register("baseCurrency")}
                  >
                    <option value="USD">USD — US Dollar</option>
                    <option value="INR">INR — Indian Rupee</option>
                    <option value="EUR">EUR — Euro</option>
                    <option value="GBP">GBP — British Pound</option>
                  </select>
                </div>
              </div>

              {serverError && (
                <p role="alert" className="rounded-lg border border-red-500/30 bg-red-950/30 px-3 py-2 text-xs font-mono text-red-400">
                  {serverError}
                </p>
              )}

              <div className="flex justify-end gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => setShowCreateForm(false)}
                  className="rounded-lg px-4 py-2 text-xs font-mono text-text-secondary hover:text-text-primary"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="rounded-lg bg-cyan-500 px-5 py-2 text-xs font-mono font-bold text-black shadow-[0_0_15px_rgba(0,240,255,0.5)] transition hover:bg-cyan-400 disabled:opacity-50"
                >
                  {isSubmitting ? "Creatingâ€¦" : "Initialize Portfolio"}
                </button>
              </div>
            </motion.form>
          )}

          {/* Portfolio List */}
          <div className="mt-6">
            {isLoading && (
              <div role="status" aria-live="polite" className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {Array.from({ length: 3 }).map((_, index) => (
                  <div
                    key={index}
                    className="h-28 rounded-2xl border border-cyan-500/10 bg-[#061521]/50 animate-pulse"
                    aria-hidden="true"
                  />
                ))}
              </div>
            )}

            {isError && (
              <div role="alert" className="rounded-2xl border border-red-500/30 bg-red-950/20 p-5 text-sm text-red-400">
                Failed to load portfolios{error instanceof Error ? `: ${error.message}` : "."}
              </div>
            )}

            {data && data.items.length === 0 && (
              <div className="rounded-2xl border border-dashed border-cyan-500/20 bg-[#061521]/40 py-12 text-center">
                <p className="text-base font-semibold text-text-primary">
                  No portfolios active yet
                </p>
                <p className="mt-1 text-xs font-mono text-text-secondary">
                  Click "+ New Portfolio" above to launch your first algorithmic or paper portfolio.
                </p>
              </div>
            )}

            {data && data.items.length > 0 && (
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {data.items.map((portfolio, index) => (
                  <motion.div
                    key={portfolio.id}
                    initial={{ opacity: 0, y: 12 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{
                      duration: 0.3,
                      delay: index * 0.05,
                    }}
                  >
                    <Link href={`/dashboard/portfolios/${portfolio.id}`}>
                      <div className="group relative overflow-hidden rounded-2xl border border-cyan-500/20 bg-[#061521]/75 backdrop-blur-xl p-5 shadow-lg transition-all duration-300 hover:border-cyan-400/60 hover:shadow-[0_0_25px_rgba(0,240,255,0.2)] hover:-translate-y-1">
                        {/* Top neon line */}
                        <div className="absolute top-0 left-0 right-0 h-[2px] bg-gradient-to-r from-transparent via-cyan-400 to-transparent opacity-40 group-hover:opacity-100 transition-opacity" />

                        <div className="flex items-start justify-between">
                          <h3 className="text-base font-bold text-text-primary group-hover:text-cyan-300 transition-colors">
                            {portfolio.name}
                          </h3>

                          <span className="rounded-full border border-cyan-500/20 bg-cyan-950/30 px-2.5 py-0.5 text-[10px] font-mono font-semibold text-cyan-300">
                            {portfolio.base_currency}
                          </span>
                        </div>

                        <div className="mt-4 flex items-center justify-between border-t border-cyan-500/10 pt-3 text-xs font-mono">
                          <span className="flex items-center gap-1.5 text-text-secondary">
                            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 shadow-[0_0_6px_rgba(52,211,153,0.8)]" />
                            {portfolio.is_paper ? "Simulation / Paper" : "Live Trading"}
                          </span>

                          <span className="text-cyan-400 group-hover:translate-x-1 transition-transform">
                            Inspect →
                          </span>
                        </div>
                      </div>
                    </Link>
                  </motion.div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </main>
  );
}
