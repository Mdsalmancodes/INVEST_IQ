import Link from "next/link";
import { AIDashboard } from "../../features/ai/components/AIDashboard";
import { APP_BRAND_TERMINAL_LABEL } from "../../lib/app-version";

export const metadata = {
  title: `AI-Powered Stock Intelligence | ${APP_BRAND_TERMINAL_LABEL}`,
  description:
    "Analyze market trends, forecasts, financial sentiment, and risk indicators in one place using hybrid machine learning.",
};

export default function PublicAIPage() {
  return (
    <main className="min-h-screen bg-[#020B12] px-4 sm:px-6 lg:px-8 py-6 w-full overflow-x-hidden">
      <div className="mx-auto w-full max-w-[1920px]">
        {/* Navigation / Header Bar */}
        <div className="mb-6 flex items-center justify-between border-b border-cyan-500/15 pb-4">
          <Link
            href="/"
            className="flex items-center gap-1.5 text-xs font-mono font-bold text-[#91AFC0] hover:text-[#00E5F0] transition-colors"
          >
            <span>← Back to Home</span>
          </Link>
          <div className="flex items-center gap-3">
            <Link
              href="/login?redirectTo=%2Fdashboard%2Fai"
              className="text-xs font-mono font-medium text-[#91AFC0] hover:text-[#00E5F0] transition-colors px-2 py-1"
            >
              Sign In
            </Link>
            <Link
              href="/register"
              className="rounded-xl bg-[#00E5F0] px-3.5 py-1.5 text-xs font-mono font-bold text-black shadow-[0_0_15px_rgba(0,229,240,0.3)] hover:bg-[#00DFA2] transition-all"
            >
              Get Started
            </Link>
          </div>
        </div>

        <AIDashboard />
      </div>
    </main>
  );
}
