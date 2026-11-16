"use client";

import React, { useState } from "react";
import Image from "next/image";
import type { StockData } from "./types";

export interface CompanyLogoProps {
  symbol: string;
  name?: string;
  branding?: StockData["branding"];
  size?: "sm" | "md" | "lg" | "xl";
  className?: string;
  logoUrl?: string | null;
}

interface CorporateLogoConfig {
  src: string;
  label: string;
  bg?: string;
  padding?: string;
}

/**
 * Genuine corporate logo registry mapped to authentic static assets in /symbols/.
 * Matches official Indian blue-chip equities verified in apps/web/public/symbols/.
 */
const VERIFIED_COMPANY_LOGOS: Record<string, CorporateLogoConfig> = {
  RELIANCE: {
    src: "/symbols/Screenshot 2026-11-08 103328.png",
    label: "Reliance Industries Limited Official Logo",
    bg: "bg-[#0b1626]",
    padding: "p-0.5",
  },
  TCS: {
    src: "/symbols/Screenshot 2026-11-08 103552.png",
    label: "Tata Consultancy Services Official Logo",
    bg: "bg-[#050f1d]",
    padding: "p-1",
  },
  HDFCBANK: {
    src: "/symbols/hdfc.jpeg",
    label: "HDFC Bank Official Logo",
    bg: "bg-[#004C8F]",
    padding: "p-0.5",
  },
  INFY: {
    src: "/symbols/Screenshot 2026-11-08 105137.png",
    label: "Infosys Limited Official Logo",
    bg: "bg-[#002244]",
    padding: "p-0.5",
  },
  ICICIBANK: {
    src: "/symbols/icicibank-com-logo.png",
    label: "ICICI Bank Official Logo",
    bg: "bg-[#081a2e]",
    padding: "p-0.5",
  },
  HINDUNILVR: {
    src: "/symbols/Hindustan_Unilever_Logo.svg",
    label: "Hindustan Unilever Limited Official Logo",
    bg: "bg-[#001744]",
    padding: "p-0.5",
  },
};

/**
 * Proprietary INVEST IQ Neural Composite Vector Badge
 */
function InvestIqNeuralLogo({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 100 100"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-label="Invest IQ Neural Composite Engine Official Logo"
    >
      <rect width="100" height="100" rx="22" fill="#020E1C" />
      <rect x="2" y="2" width="96" height="96" rx="20" stroke="#00F0FF" strokeWidth="2" opacity="0.6" />
      {/* Neural node cluster */}
      <circle cx="50" cy="50" r="14" fill="#00F0FF" opacity="0.25" />
      <circle cx="50" cy="50" r="8" fill="#00F0FF" />
      <circle cx="28" cy="32" r="5" fill="#10B981" />
      <circle cx="72" cy="32" r="5" fill="#818CF8" />
      <circle cx="28" cy="68" r="5" fill="#F59E0B" />
      <circle cx="72" cy="68" r="5" fill="#00F0FF" />
      {/* Synapses */}
      <line x1="50" y1="50" x2="28" y2="32" stroke="#00F0FF" strokeWidth="2" opacity="0.7" />
      <line x1="50" y1="50" x2="72" y2="32" stroke="#818CF8" strokeWidth="2" opacity="0.7" />
      <line x1="50" y1="50" x2="28" y2="68" stroke="#10B981" strokeWidth="2" opacity="0.7" />
      <line x1="50" y1="50" x2="72" y2="68" stroke="#00F0FF" strokeWidth="2" opacity="0.7" />
    </svg>
  );
}

export const CompanyLogo: React.FC<CompanyLogoProps> = ({
  symbol,
  name,
  branding,
  size = "md",
  className = "",
  logoUrl = null,
}) => {
  const [imageError, setImageError] = useState(false);

  const cleanSymbol = symbol
    .replace(".NS", "")
    .replace(".BO", "")
    .toUpperCase()
    .trim();

  // Dimensions
  const sizeClasses = {
    sm: "h-7 w-7 rounded-lg",
    md: "h-10 w-10 rounded-xl",
    lg: "h-12 w-12 rounded-xl",
    xl: "h-14 w-14 rounded-2xl",
  }[size];

  const dim = size === "sm" ? 28 : size === "md" ? 40 : size === "lg" ? 48 : 56;

  // 1. If a verified genuine company logo exists in /symbols/
  const verifiedLogo = VERIFIED_COMPANY_LOGOS[cleanSymbol];
  if (verifiedLogo && !imageError) {
    return (
      <div
        className={`relative overflow-hidden border border-slate-200 dark:border-cyan-500/25 flex items-center justify-center shadow-md select-none shrink-0 ${
          verifiedLogo.bg ?? "bg-[#04121d]"
        } ${sizeClasses} ${className}`}
        title={name || `${cleanSymbol} (${symbol})`}
        aria-label={verifiedLogo.label}
      >
        <Image
          src={verifiedLogo.src}
          alt={verifiedLogo.label}
          width={dim}
          height={dim}
          unoptimized
          className={`h-full w-full object-contain ${verifiedLogo.padding ?? "p-1"}`}
          onError={() => setImageError(true)}
        />
      </div>
    );
  }

  // 2. Proprietary Invest IQ neural composite branding
  if (cleanSymbol === "IIQ" || cleanSymbol === "IIQ-AI" || cleanSymbol === "IIQ COMPOSITE") {
    return (
      <div
        className={`relative overflow-hidden select-none shrink-0 shadow-[0_4px_16px_rgba(0,0,0,0.5)] flex items-center justify-center ${sizeClasses} ${className}`}
        title={name || "INVEST IQ Neural Composite"}
        aria-label="Invest IQ Neural Composite Engine Official Logo"
      >
        <InvestIqNeuralLogo className="h-full w-full object-contain" />
      </div>
    );
  }

  // 3. Remote or custom logo URL if provided and not failed
  if (logoUrl && !imageError) {
    return (
      <div
        className={`relative overflow-hidden border border-cyan-500/30 bg-[#04121d] flex items-center justify-center shadow-lg select-none shrink-0 ${sizeClasses} ${className}`}
        title={name || `${cleanSymbol} (${symbol})`}
        aria-label={name || `${cleanSymbol} official company logo`}
      >
        <Image
          src={logoUrl}
          alt={name || `${cleanSymbol} official company logo`}
          width={dim}
          height={dim}
          unoptimized
          className="h-full w-full object-contain p-1"
          onError={() => setImageError(true)}
        />
      </div>
    );
  }

  // 4. Graceful Fallback for unknown instruments: High-contrast Ticker Monogram
  const bgGradient =
    branding?.monogramBg || "bg-gradient-to-br from-cyan-950 via-[#061e33] to-[#020b14]";
  const textColor = branding?.monogramText || "text-cyan-300";
  const borderColor = branding?.accentBorder || "border-cyan-500/30";

  return (
    <div
      className={`relative overflow-hidden border flex items-center justify-center font-mono font-black shadow-[0_4px_16px_rgba(0,0,0,0.5)] select-none shrink-0 ${sizeClasses} ${bgGradient} ${borderColor} ${textColor} ${className}`}
      title={name || `${cleanSymbol} (${symbol})`}
      aria-label={`${cleanSymbol} company badge`}
    >
      <div className="absolute inset-0 bg-white/5 opacity-50 pointer-events-none" />
      <span className="relative z-10 tracking-tight font-extrabold uppercase text-xs">
        {cleanSymbol.length <= 4 ? cleanSymbol : cleanSymbol.slice(0, 3)}
      </span>
    </div>
  );
};
