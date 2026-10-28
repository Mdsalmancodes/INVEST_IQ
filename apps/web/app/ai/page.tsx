import Link from "next/link";
import { AIDashboard } from "../../features/ai/components/AIDashboard";

export const metadata = {
  title: "AI-Powered Stock Intelligence | INVEST IQ",
  description:
    "Analyze market trends, forecasts, financial sentiment, and risk indicators in one place using hybrid machine learning.",
};

export default function PublicAIPage() {
  return (
    <main className="min-h-screen bg-background px-4 py-8">
      <div className="mx-auto max-w-5xl">
        <div className="mb-4 flex items-center justify-between">
          <Link
            href="/"
            className="text-xs font-medium text-text-secondary hover:text-primary transition-colors"
          >
            ← Back to Home
          </Link>
          <div className="flex items-center gap-3">
            <Link
              href="/login?redirectTo=%2Fdashboard%2Fai"
              className="text-xs font-medium text-text-secondary hover:text-primary transition-colors"
            >
              Sign In
            </Link>
            <Link
              href="/register"
              className="rounded-lg bg-primary px-3 py-1.5 text-xs font-semibold text-white shadow-sm hover:bg-primary/90 transition-all"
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
