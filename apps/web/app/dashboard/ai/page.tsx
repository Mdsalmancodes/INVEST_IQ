"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect } from "react";

import { AIDashboard } from "../../../features/ai/components/AIDashboard";
import { useAuthStore } from "../../../store/auth-store";

function AIInsightsContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const isBootstrapping = useAuthStore((state) => state.isBootstrapping);

  const symbolParam = searchParams.get("symbol")?.trim().toUpperCase() || undefined;

  useEffect(() => {
    if (!isBootstrapping && !isAuthenticated) {
      const target = symbolParam
        ? `/dashboard/ai?symbol=${encodeURIComponent(symbolParam)}`
        : "/dashboard/ai";
      router.replace(`/login?redirectTo=${encodeURIComponent(target)}`);
    }
  }, [isAuthenticated, isBootstrapping, router, symbolParam]);

  if (isBootstrapping || !isAuthenticated) {
    return null;
  }

  return (
    <main className="min-h-screen bg-[#020B12] px-4 sm:px-6 lg:px-8 py-6 w-full overflow-x-hidden">
      <div className="mx-auto w-full max-w-[1920px]">
        <AIDashboard key={symbolParam ?? "default"} initialSymbol={symbolParam} />
      </div>
    </main>
  );
}

/**
 * AI Insights dashboard — Full-Width Desktop Institutional Trading Terminal.
 * Client-side auth guard protects the dashboard route while the content expands
 * fluidly across 1366px, 1440px, 1728px, and 1920px+ ultra-wide viewports.
 */
export default function AIInsightsPage() {
  return (
    <Suspense fallback={null}>
      <AIInsightsContent />
    </Suspense>
  );
}
