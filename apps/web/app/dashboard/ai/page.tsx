"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";

import { AIDashboard } from "../../../features/ai/components/AIDashboard";
import { useAuthStore } from "../../../store/auth-store";

/**
 * AI Insights dashboard — Full-Width Desktop Institutional Trading Terminal.
 * Client-side auth guard protects the dashboard route while the content expands
 * fluidly across 1366px, 1440px, 1728px, and 1920px+ ultra-wide viewports.
 */
export default function AIInsightsPage() {
  const router = useRouter();
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const isBootstrapping = useAuthStore((state) => state.isBootstrapping);

  useEffect(() => {
    if (!isBootstrapping && !isAuthenticated) {
      router.replace("/login?redirectTo=%2Fdashboard%2Fai");
    }
  }, [isAuthenticated, isBootstrapping, router]);

  if (isBootstrapping || !isAuthenticated) {
    return null;
  }

  return (
    <main className="min-h-screen bg-[#020B12] px-4 sm:px-6 lg:px-8 py-6 w-full overflow-x-hidden">
      <div className="mx-auto w-full max-w-[1920px]">
        <AIDashboard />
      </div>
    </main>
  );
}
