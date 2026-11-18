"use client";

import Link from "next/link";
import { motion } from "motion/react";

import { APP_TERMINAL_LABEL } from "../../../lib/app-version";

/**
 * Hero — primary landing page opener.
 * Faithfully matches the user's panoramic INVEST IQ visual mockup:
 * - Top navigation bar with logo, links, Sign In, and Get Started CTA
 * - Left-aligned high-impact typography with "AI-driven" in electric cyan
 * - Seamless cinematic background composition using invest-iq-banner.png
 *   and animated INVEST_IQ.mp4 overlay
 * - Right-side vertical tracking slogan ("SMARTER INSIGHTS BRIGHTER INVESTMENTS")
 * - Bottom row featuring 4 circular technical feature badges and "SAME MARKETS A SMARTER YOU"
 */

const container = {
  hidden: {},
  visible: { transition: { staggerChildren: 0.1 } },
};

const item = {
  hidden: { opacity: 0, y: 14 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.5, ease: "easeOut" as const } },
};

export function Hero() {
  return (
    <section className="relative w-full overflow-hidden bg-[#02070D] min-h-[640px] lg:min-h-[700px] xl:h-[90vh] xl:max-h-[850px] flex flex-col justify-between select-none">
      {/* =========================================================================
          CINEMATIC VIDEO BACKGROUND
          ========================================================================= */}
      <div className="pointer-events-none absolute inset-0 z-0 overflow-hidden">
        {/* Full-bleed background video */}
        <video
          autoPlay
          muted
          loop
          playsInline
          preload="auto"
          aria-label="INVEST IQ AI Financial Intelligence Animation"
          className="absolute inset-0 h-full w-full object-cover object-center select-none"
          style={{
            imageRendering: "-webkit-optimize-contrast",
            transform: "translateZ(0)",
            willChange: "transform",
          }}
        >
          <source src="/invest_iq.mp4" type="video/mp4" />
          <source src="/INVEST_IQ.mp4" type="video/mp4" />
          Your browser does not support the video tag.
        </video>

        {/* Subtle dark gradient overlay to ensure text contrast without hiding video */}
        <div className="absolute inset-y-0 left-0 w-full max-w-2xl bg-gradient-to-r from-[#02070D]/85 via-[#02070D]/40 to-transparent pointer-events-none" />

        {/* Top bar subtle vignette */}
        <div className="absolute inset-x-0 top-0 h-24 bg-gradient-to-b from-[#02070D]/70 to-transparent pointer-events-none" />

        {/* Bottom edge transition into next section */}
        <div className="absolute inset-x-0 bottom-0 h-20 bg-gradient-to-t from-[#02070D] to-transparent pointer-events-none" />
      </div>

      {/* =========================================================================
          TOP NAVIGATION BAR
          ========================================================================= */}
      <header className="relative z-30 w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-4 pb-2 sm:pt-6 sm:pb-3">
        <nav className="flex items-center justify-between">
          {/* Brand Identity */}
          <Link href="/" className="flex items-center gap-2.5 group">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src="/invest-iq-logo.png"
              alt="INVEST IQ Logo"
              className="h-8 w-8 rounded-full object-cover border border-cyan-500/40 shadow-[0_0_12px_rgba(0,240,255,0.35)]"
            />
            <div className="flex flex-col leading-tight">
              <span className="font-extrabold text-xl tracking-tight text-white flex items-center">
                INVEST <span className="text-[#00F0FF] ml-1.5">IQ</span>
              </span>
              <span className="text-[10px] font-mono tracking-widest text-cyan-300/75 uppercase">
                {APP_TERMINAL_LABEL}
              </span>
            </div>
          </Link>

          {/* Navigation Links */}
          <div className="hidden md:flex items-center gap-8 text-sm font-medium">
            <Link
              href="/"
              className="text-[#00F0FF] border-b-2 border-[#00F0FF] pb-1 font-semibold transition-colors"
            >
              Home
            </Link>
            <Link
              href="#features"
              className="text-gray-300 hover:text-white transition-colors pb-1 border-b-2 border-transparent"
            >
              Features
            </Link>
            <Link
              href="#ml-models"
              className="text-gray-300 hover:text-white transition-colors pb-1 border-b-2 border-transparent"
            >
              Models
            </Link>
            <Link
              href="#why"
              className="text-gray-300 hover:text-white transition-colors pb-1 border-b-2 border-transparent"
            >
              About
            </Link>
            <Link
              href="#faq"
              className="text-gray-300 hover:text-white transition-colors pb-1 border-b-2 border-transparent"
            >
              FAQ
            </Link>
          </div>

          {/* Auth CTA Actions */}
          <div className="flex items-center gap-3 sm:gap-4">
            <Link
              href="/login"
              className="px-5 py-2 rounded-lg border border-gray-700/80 bg-black/50 text-white hover:border-cyan-500/50 hover:text-cyan-300 text-sm font-medium transition-all"
            >
              Sign In
            </Link>
            <Link
              href="/register"
              className="px-5 py-2 rounded-lg bg-[#00FFC2] hover:bg-[#15ffc9] text-black text-sm font-bold shadow-[0_0_20px_rgba(0,255,194,0.35)] transition-all"
            >
              Get Started
            </Link>
          </div>
        </nav>
      </header>

      {/* =========================================================================
          HERO MAIN CONTENT & RIGHT SLOGAN
          ========================================================================= */}
      <div className="relative z-20 w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-2 sm:py-3 lg:py-4 flex items-center justify-between">
        {/* Left Column: Typography, Copy, CTAs */}
        <motion.div
          initial="hidden"
          animate="visible"
          variants={container}
          className="max-w-xl text-left flex flex-col items-start"
        >
          {/* Technical Eyebrow */}
          <motion.span
            variants={item}
            className="text-[#00F0FF] text-xs font-semibold tracking-wider uppercase mb-2 font-mono"
          >
            AI-POWERED INVESTMENT INTELLIGENCE
          </motion.span>

          {/* Main Headline */}
          <motion.h1
            variants={item}
            className="text-4xl sm:text-5xl lg:text-[50px] font-black tracking-tight text-white leading-[1.12]"
          >
            Invest smarter with{" "}
            <br className="hidden sm:inline" />
            <span className="text-[#00F0FF] drop-shadow-[0_0_24px_rgba(0,240,255,0.4)]">
              AI-driven
            </span>{" "}
            insight
          </motion.h1>

          {/* Supporting Description */}
          <motion.p
            variants={item}
            className="text-sm sm:text-base text-gray-300 leading-relaxed mt-3 max-w-lg"
          >
            INVEST IQ is an advanced investment research and simulated paper-trading platform combining hybrid machine learning, market telemetry, and FinBERT sentiment analysis for data-driven decision support.
          </motion.p>

          {/* CTA Buttons */}
          <motion.div
            variants={item}
            className="flex flex-wrap items-center gap-4 pt-4"
          >
            <Link
              href="/register"
              className="h-11 px-7 flex items-center justify-center rounded-lg bg-[#00FFC2] text-black font-bold text-sm tracking-wide shadow-[0_0_25px_rgba(0,255,194,0.45)] hover:bg-[#15ffc9] hover:shadow-[0_0_35px_rgba(0,255,194,0.65)] hover:scale-[1.02] active:scale-[0.98] transition-all"
            >
              Get Started Free
            </Link>
            <Link
              href="/login"
              className="h-11 px-7 flex items-center justify-center rounded-lg border border-cyan-500/40 bg-black/60 text-white font-medium text-sm hover:border-cyan-400 hover:bg-cyan-950/40 hover:text-cyan-200 hover:scale-[1.02] active:scale-[0.98] transition-all"
            >
              Sign In
            </Link>
          </motion.div>
        </motion.div>

        {/* Far Right Side: Vertical Typography Slogan */}
        <div className="hidden xl:flex flex-col items-end text-right font-mono text-xs font-semibold tracking-[0.35em] text-cyan-200/80 space-y-2 uppercase select-none pr-2">
          <span>S M A R T E R</span>
          <span>I N S I G H T S</span>
          <span>B R I G H T E R</span>
          <span>I N V E S T M E N T S</span>
        </div>
      </div>

      {/* =========================================================================
          BOTTOM TECHNICAL FEATURES & BOTTOM-RIGHT SLOGAN
          ========================================================================= */}
      <div className="relative z-20 w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-4 pt-1 sm:pb-6">
        <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-6 border-t border-cyan-500/10 pt-6">
          {/* 4 Circular Feature Badges */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-6 sm:gap-8 w-full lg:w-auto">
            {/* 1. Real-Time Market Data */}
            <div className="flex items-center gap-3">
              <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full border border-cyan-500/40 bg-[#02131D]/80 shadow-[0_0_12px_rgba(0,240,255,0.25)] text-[#00F0FF]">
                <svg className="h-5 w-5" viewBox="0 0 24 24" fill="currentColor">
                  <rect x="4" y="13" width="3.5" height="7" rx="1" />
                  <rect x="10.25" y="8" width="3.5" height="12" rx="1" />
                  <rect x="16.5" y="4" width="3.5" height="16" rx="1" />
                </svg>
              </div>
              <div className="text-xs font-medium text-gray-200 leading-tight">
                Real-Time<br />Market Data
              </div>
            </div>

            {/* 2. AI-Powered Insights */}
            <div className="flex items-center gap-3">
              <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full border border-cyan-500/40 bg-[#02131D]/80 shadow-[0_0_12px_rgba(0,240,255,0.25)] text-[#00F0FF]">
                <svg className="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M12 2a4.5 4.5 0 0 0-4.5 4.5c0 1.25.5 2.38 1.3 3.2A4.5 4.5 0 0 0 7 13.5c0 .8.2 1.55.57 2.2A4.5 4.5 0 0 0 12 22a4.5 4.5 0 0 0 4.43-6.3c.37-.65.57-1.4.57-2.2a4.5 4.5 0 0 0-1.8-3.8c.8-.82 1.3-1.95 1.3-3.2A4.5 4.5 0 0 0 12 2z" />
                  <path d="M12 2v20" />
                </svg>
              </div>
              <div className="text-xs font-medium text-gray-200 leading-tight">
                AI-Powered<br />Insights
              </div>
            </div>

            {/* 3. Sentiment Analysis */}
            <div className="flex items-center gap-3">
              <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full border border-cyan-500/40 bg-[#02131D]/80 shadow-[0_0_12px_rgba(0,240,255,0.25)] text-[#00F0FF]">
                <svg className="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
                  <circle cx="8.5" cy="10" r="1" fill="currentColor" />
                  <circle cx="12" cy="10" r="1" fill="currentColor" />
                  <circle cx="15.5" cy="10" r="1" fill="currentColor" />
                </svg>
              </div>
              <div className="text-xs font-medium text-gray-200 leading-tight">
                Sentiment<br />Analysis
              </div>
            </div>

            {/* 4. Explainable AI */}
            <div className="flex items-center gap-3">
              <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full border border-cyan-500/40 bg-[#02131D]/80 shadow-[0_0_12px_rgba(0,240,255,0.25)] text-[#00F0FF]">
                <svg className="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
                  <path d="m9 12 2 2 4-4" />
                </svg>
              </div>
              <div className="text-xs font-medium text-gray-200 leading-tight">
                Explainable<br />AI
              </div>
            </div>
          </div>

          {/* Far Right Bottom Slogan */}
          <div className="hidden lg:flex items-center gap-3 font-mono text-[11px] tracking-[0.25em] text-cyan-300 uppercase">
            <span className="h-[1px] w-8 bg-cyan-400/60" />
            <div className="flex flex-col text-left leading-tight">
              <span>SAME MARKETS</span>
              <span>A SMARTER YOU</span>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}