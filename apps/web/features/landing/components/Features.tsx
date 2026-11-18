"use client";

import { motion } from "motion/react";

import { AmbientCandlesticks } from "./features/AmbientCandlesticks";
import { CardHologram } from "./features/CardHologram";

/**
 * Features — 6-card grid summarizing INVEST IQ's core capabilities.
 * Upgraded to match the cybernetic neon fintech aesthetic with glassmorphism,
 * 3D holographic illustrations, glowing cyan borders, and ambient candlestick background
 * while strictly preserving all original copy, exact ordering, titles, and descriptions.
 */
const FEATURES = [
  {
    title: "Portfolio Intelligence",
    description:
      "Track holdings, cash-ledger transactions, HHI concentration, and VaR/CVaR across simulated paper portfolios.",
  },
  {
    title: "Hybrid ML Architecture",
    description:
      "XGBoost (35%), Random Forest (30%), LSTM (20%), and ARIMA (15%) drive directional consensus alongside independent Prophet forecasts and auxiliary FinBERT sentiment.",
  },
  {
    title: "Explainable AI",
    description:
      "Single-tree XGBoost TreeSHAP attributions and expected base values accompany every recommendation for transparent model inspection.",
  },
  {
    title: "WebSocket Telemetry",
    description:
      "Market quote updates, watchlist changes, and threshold alerts sync over WebSocket during active trading sessions.",
  },
  {
    title: "Smart Alerts",
    description:
      "Price, percentage-change, and RSI-threshold alerts evaluate automatically with cooldown controls and in-app notifications.",
  },
  {
    title: "Sentiment Analysis",
    description:
      "Pretrained FinBERT scores verified financial headlines and custom text as positive, neutral, or negative with softmax probabilities.",
  },
] as const;

const cardVariants = {
  hidden: { opacity: 0, y: 28 },
  visible: (i: number) => ({
    opacity: 1,
    y: 0,
    transition: { duration: 0.55, delay: i * 0.08, ease: [0.16, 1, 0.3, 1] },
  }),
};

export function Features() {
  return (
    <section id="features" className="relative px-4 py-24 sm:px-6 lg:px-8 overflow-hidden">
      {/* Cybernetic Ambient Candlesticks & Particle Glows */}
      <AmbientCandlesticks />

      <div className="relative mx-auto max-w-7xl z-10">
        {/* Section Header */}
        <div className="mb-16 text-center">
          <h2 className="text-3xl font-extrabold text-white sm:text-4xl lg:text-5xl tracking-tight">
            <span className="sr-only">Everything you need to invest with confidence</span>
            <span aria-hidden="true">
              Everything you need to{" "}
              <span className="bg-gradient-to-r from-[#00F0FF] via-[#00E5FF] to-[#00FFC2] bg-clip-text text-transparent drop-shadow-[0_0_24px_rgba(0,240,255,0.45)]">
                invest with confidence
              </span>
            </span>
          </h2>
          <p className="mx-auto mt-4 max-w-2xl text-base sm:text-lg text-[#7EA2B6] font-normal tracking-wide">
            Four directional models, auxiliary FinBERT sentiment, and transparent quantitative risk analytics in Research / Shadow Mode.
          </p>
        </div>

        {/* 3x2 Feature Cards Grid */}
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map((feature, i) => {
            const indexStr = `0${i + 1}`;
            return (
              <motion.div
                key={feature.title}
                custom={i}
                initial="hidden"
                whileInView="visible"
                viewport={{ once: true, margin: "-60px" }}
                variants={cardVariants}
                className="h-full"
              >
                <div className="neon-card group relative h-full rounded-2xl p-6 flex flex-col justify-between overflow-hidden">
                  {/* Top Row: Index Badge & Ambient Corner Accent */}
                  <div className="flex items-center justify-between w-full mb-1">
                    {/* Subtle HUD Status Dot */}
                    <div className="flex items-center gap-1.5 opacity-60 group-hover:opacity-100 transition-opacity">
                      <span className="w-1.5 h-1.5 rounded-full bg-[#00F0FF] shadow-[0_0_6px_#00F0FF]" />
                      <span className="text-[10px] font-mono tracking-widest text-[#7EA2B6]">INVEST IQ</span>
                    </div>

                    {/* Futuristic Index Number */}
                    <span className="text-sm font-mono font-bold tracking-widest text-[#00F0FF] drop-shadow-[0_0_8px_rgba(0,240,255,0.5)]">
                      {indexStr}
                    </span>
                  </div>

                  {/* 3D Holographic Illustration Container */}
                  <div className="my-2 transition-transform duration-500 group-hover:scale-[1.02]">
                    <CardHologram index={i} />
                  </div>

                  {/* Bottom Area: Real HTML Typography & Interaction */}
                  <div className="mt-4 pt-3 border-t border-[#00F0FF]/15">
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <h3 className="text-lg font-bold text-white tracking-wide group-hover:text-[#00F0FF] transition-colors duration-300">
                          {feature.title}
                        </h3>
                        <p className="mt-2 text-sm text-[#8BAAC1] leading-relaxed font-normal">
                          {feature.description}
                        </p>
                      </div>

                      {/* Circular Action Indicator */}
                      <div className="shrink-0 mt-1">
                        <div
                          aria-hidden="true"
                          className="w-8 h-8 rounded-full border border-[#00F0FF]/35 bg-[#00F0FF]/10 flex items-center justify-center text-[#00F0FF] text-sm group-hover:border-[#00FFC2] group-hover:bg-[#00FFC2] group-hover:text-[#02070D] transition-all duration-300 shadow-[0_0_10px_rgba(0,240,255,0.15)] group-hover:shadow-[0_0_15px_rgba(0,255,194,0.4)]"
                        >
                          →
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Subtle Inner Corner Cyber Accents */}
                  <div className="absolute top-0 left-0 w-3 h-3 border-t border-l border-[#00F0FF]/40 rounded-tl-2xl pointer-events-none" />
                  <div className="absolute top-0 right-0 w-3 h-3 border-t border-r border-[#00F0FF]/40 rounded-tr-2xl pointer-events-none" />
                  <div className="absolute bottom-0 left-0 w-3 h-3 border-b border-l border-[#00F0FF]/40 rounded-bl-2xl pointer-events-none" />
                  <div className="absolute bottom-0 right-0 w-3 h-3 border-b border-r border-[#00F0FF]/40 rounded-br-2xl pointer-events-none" />
                </div>
              </motion.div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
