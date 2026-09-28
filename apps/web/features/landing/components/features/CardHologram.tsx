"use client";

import React from "react";

interface CardHologramProps {
  index: number;
}

/**
 * CardHologram — renders animated cybernetic MP4 visuals for the 6 INVEST IQ features:
 *
 * 01 — Portfolio Intelligence (/public/card1.mp4)
 * 02 — AI-Powered Insights (/public/card2.mp4)
 * 03 — Explainable AI (/public/card3.mp4)
 * 04 — Real-Time Streaming (/public/card4.mp4)
 * 05 — Smart Alerts (/public/card5.mp4)
 * 06 — Sentiment Analysis (/public/card6.mp4)
 */
export function CardHologram({ index }: CardHologramProps) {
  switch (index) {
    case 0:
      return <PortfolioIntelligenceHologram />;
    case 1:
      return <MLModelsHologram />;
    case 2:
      return <ExplainableAIHologram />;
    case 3:
      return <RealTimeStreamingHologram />;
    case 4:
      return <SmartAlertsHologram />;
    case 5:
      return <SentimentAnalysisHologram />;
    default:
      return null;
  }
}

/** 01 — Portfolio Intelligence */
function PortfolioIntelligenceHologram() {
  return (
    <div className="relative h-44 w-full flex items-center justify-center overflow-hidden rounded-lg">
      <video
        autoPlay
        loop
        muted
        playsInline
        preload="auto"
        poster="/card1.png"
        aria-label="Portfolio Intelligence Animation"
        className="w-full h-full object-contain drop-shadow-[0_0_20px_rgba(0,240,255,0.3)] transition-transform duration-500 group-hover:scale-105 pointer-events-none select-none"
      >
        <source src="/public/card1.mp4" type="video/mp4" />
        <source src="/card1.mp4" type="video/mp4" />
        Your browser does not support the video tag.
      </video>
    </div>
  );
}

/** 02 — AI-Powered Insights */
function MLModelsHologram() {
  return (
    <div className="relative h-44 w-full flex items-center justify-center overflow-hidden rounded-lg">
      <video
        autoPlay
        loop
        muted
        playsInline
        preload="auto"
        aria-label="AI-Powered Insights Animation"
        className="w-full h-full object-contain drop-shadow-[0_0_20px_rgba(0,240,255,0.3)] transition-transform duration-500 group-hover:scale-105 pointer-events-none select-none"
      >
        <source src="/public/card2.mp4" type="video/mp4" />
        <source src="/card2.mp4" type="video/mp4" />
        Your browser does not support the video tag.
      </video>
    </div>
  );
}

/** 03 — Explainable AI */
function ExplainableAIHologram() {
  return (
    <div className="relative h-44 w-full flex items-center justify-center overflow-hidden rounded-lg">
      <video
        autoPlay
        loop
        muted
        playsInline
        preload="auto"
        aria-label="Explainable AI Animation"
        className="w-full h-full object-contain drop-shadow-[0_0_20px_rgba(0,240,255,0.3)] transition-transform duration-500 group-hover:scale-105 pointer-events-none select-none"
      >
        <source src="/public/card3.mp4" type="video/mp4" />
        <source src="/card3.mp4" type="video/mp4" />
        Your browser does not support the video tag.
      </video>
    </div>
  );
}

/** 04 — Real-Time Streaming */
function RealTimeStreamingHologram() {
  return (
    <div className="relative h-44 w-full flex items-center justify-center overflow-hidden rounded-lg">
      <video
        autoPlay
        loop
        muted
        playsInline
        preload="auto"
        aria-label="Real-Time Streaming Animation"
        className="w-full h-full object-contain drop-shadow-[0_0_20px_rgba(0,240,255,0.3)] transition-transform duration-500 group-hover:scale-105 pointer-events-none select-none"
      >
        <source src="/public/card4.mp4" type="video/mp4" />
        <source src="/card4.mp4" type="video/mp4" />
        Your browser does not support the video tag.
      </video>
    </div>
  );
}

/** 05 — Smart Alerts */
function SmartAlertsHologram() {
  return (
    <div className="relative h-44 w-full flex items-center justify-center overflow-hidden rounded-lg">
      <video
        autoPlay
        loop
        muted
        playsInline
        preload="auto"
        aria-label="Smart Alerts Animation"
        className="w-full h-full object-contain drop-shadow-[0_0_20px_rgba(0,240,255,0.3)] transition-transform duration-500 group-hover:scale-105 pointer-events-none select-none"
      >
        <source src="/public/card5.mp4" type="video/mp4" />
        <source src="/card5.mp4" type="video/mp4" />
        Your browser does not support the video tag.
      </video>
    </div>
  );
}

/** 06 — Sentiment Analysis */
function SentimentAnalysisHologram() {
  return (
    <div className="relative h-44 w-full flex items-center justify-center overflow-hidden rounded-lg">
      <video
        autoPlay
        loop
        muted
        playsInline
        preload="auto"
        aria-label="Sentiment Analysis Animation"
        className="w-full h-full object-contain drop-shadow-[0_0_20px_rgba(0,240,255,0.3)] transition-transform duration-500 group-hover:scale-105 pointer-events-none select-none"
      >
        <source src="/public/card6.mp4" type="video/mp4" />
        <source src="/card6.mp4" type="video/mp4" />
        Your browser does not support the video tag.
      </video>
    </div>
  );
}
