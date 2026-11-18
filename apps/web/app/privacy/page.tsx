import React from "react";
import Link from "next/link";
import { ShieldCheck, ArrowLeft, Lock, EyeOff } from "lucide-react";

import {
  APP_BRAND_TERMINAL_LABEL,
  APP_VERSION_TAG,
} from "../../lib/app-version";

export const metadata = {
  title: `Privacy Policy | ${APP_BRAND_TERMINAL_LABEL}`,
  description: "Privacy and Data Protection Policy for INVEST IQ Financial Intelligence Platform",
};

export default function PrivacyPage() {
  return (
    <main className="min-h-screen bg-[#02070D] text-slate-200 px-4 py-12 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-4xl space-y-8">
        {/* Navigation & Header */}
        <div className="flex items-center justify-between border-b border-cyan-500/20 pb-6">
          <Link
            href="/"
            className="inline-flex items-center gap-2 text-xs font-mono text-cyan-400 hover:text-cyan-300 transition-colors"
          >
            <ArrowLeft className="h-4 w-4" />
            <span>Return to Platform</span>
          </Link>

          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-mono bg-cyan-950/60 text-cyan-300 border border-cyan-500/30">
            <ShieldCheck className="h-3.5 w-3.5" /> Privacy {APP_VERSION_TAG}
          </span>
        </div>

        <div className="space-y-3">
          <div className="inline-flex items-center gap-2 text-xs font-mono uppercase text-cyan-400 tracking-widest">
            <Lock className="h-4 w-4" /> Security &amp; Data Protection
          </div>
          <h1 className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight">
            Privacy Policy &amp; Data Protection
          </h1>
          <p className="text-sm font-mono text-slate-400">
            Commitment to Zero Unauthorized Tracking, Cryptographic Storage &amp; Complete Account Isolation
          </p>
        </div>

        {/* Detailed Sections */}
        <div className="space-y-6 text-sm text-slate-300 leading-relaxed font-sans">
          <section className="rounded-2xl border border-slate-800 bg-[#061521]/60 p-6 space-y-3">
            <h2 className="text-lg font-bold text-white font-mono flex items-center gap-2">
              <ShieldCheck className="h-5 w-5 text-cyan-400" />
              <span>1. Information We Collect</span>
            </h2>
            <p>
              INVEST IQ collects minimal operational data necessary to deliver authenticated investment terminal
              capabilities. This includes your account registration email, full name, hashed credentials, user-created
              watchlists, simulated portfolio transactions, and user price alert configurations.
            </p>
            <p>
              We do NOT collect real bank account numbers, debit/credit card credentials, government identification
              numbers, or live brokerage access tokens. All financial trading is strictly simulated.
            </p>
          </section>

          <section className="rounded-2xl border border-slate-800 bg-[#061521]/60 p-6 space-y-3">
            <h2 className="text-lg font-bold text-white font-mono flex items-center gap-2">
              <Lock className="h-5 w-5 text-cyan-400" />
              <span>2. Cryptographic Security &amp; Password Storage</span>
            </h2>
            <p>
              All user passwords are encrypted using memory-hard Argon2id hashing with cryptographic salt before being
              persisted to the PostgreSQL database. Cleartext passwords never touch logs, telemetry, or third-party
              microservices.
            </p>
            <p>
              Authentication tokens utilize short-lived JWT access tokens coupled with rotatable, server-blacklisted
              refresh tokens protected by HttpOnly SameSite=Strict cookies.
            </p>
          </section>

          <section className="rounded-2xl border border-slate-800 bg-[#061521]/60 p-6 space-y-3">
            <h2 className="text-lg font-bold text-white font-mono flex items-center gap-2">
              <EyeOff className="h-5 w-5 text-cyan-400" />
              <span>3. Account Isolation &amp; Zero Data Sharing</span>
            </h2>
            <p>
              Portfolios, transactions, watchlists, alerts, and notifications are strictly isolated by unique user UUIDs
              enforced at the domain repository layer. Ordinary users cannot view or mutate another user&apos;s financial records.
            </p>
            <p>
              INVEST IQ does not sell, monetize, broker, or transmit user activity data to marketing trackers or
              advertising networks.
            </p>
          </section>

          <section className="rounded-2xl border border-slate-800 bg-[#061521]/60 p-6 space-y-3">
            <h2 className="text-lg font-bold text-white font-mono">4. Rights to Erasure &amp; Export</h2>
            <p>
              Users retain full sovereignty over their simulated trading history. You may delete portfolios, watchlists,
              or purge active alerts at any time through the terminal interface. Account deletion purges associated
              transaction records and invalidates existing sessions.
            </p>
          </section>
        </div>

        {/* Footer */}
        <div className="border-t border-cyan-500/20 pt-6 text-center text-xs font-mono text-slate-500">
          © {new Date().getFullYear()} {APP_BRAND_TERMINAL_LABEL}. All rights reserved. Built for institutional quantitative intelligence.
        </div>
      </div>
    </main>
  );
}

