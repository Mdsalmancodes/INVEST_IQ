"use client";

import React, { useEffect, useState } from "react";
import Image from "next/image";
import { getClientApiBaseUrl } from "../../../lib/api-client-helpers";
import verifiedLogoManifest from "../../../public/symbols/manifest.json";
import type { StockData } from "./types";

export interface CompanyLogoProps {
  symbol: string;
  name?: string;
  branding?: StockData["branding"];
  size?: "sm" | "md" | "lg" | "xl";
  className?: string;
  logoUrl?: string | null;
  logoBg?: string | null;
  logoPadding?: string | null;
}

interface CorporateLogoConfig {
  src: string;
  label: string;
  bg?: string;
  padding?: string;
}

interface ManifestLogoEntry {
  symbol: string;
  company_name?: string;
  logo_url: string;
  bg?: string;
  padding?: string;
  label?: string;
  verified?: boolean;
}

/**
 * Manifest-backed verified corporate logo registry loaded from /symbols/manifest.json.
 * Future stocks with backend-resolved `logo_url` render automatically without editing this file.
 */
const VERIFIED_COMPANY_LOGOS: Record<string, CorporateLogoConfig> = Object.entries(
  verifiedLogoManifest as Record<string, ManifestLogoEntry>
).reduce<Record<string, CorporateLogoConfig>>((acc, [canonicalSymbol, entry]) => {
  if (entry?.verified && entry.logo_url) {
    const baseKey = canonicalSymbol
      .replace(".NS", "")
      .replace(".BO", "")
      .toUpperCase()
      .trim();
    const config: CorporateLogoConfig = {
      src: entry.logo_url,
      label: entry.label || `${entry.company_name || baseKey} Official Logo`,
      bg: entry.bg || "bg-white",
      padding: entry.padding || "p-0.5",
    };
    acc[canonicalSymbol.toUpperCase().trim()] = config;
    acc[baseKey] = config;
  }
  return acc;
}, {});

function resolveLogoSrc(rawUrl: string): string {
  if (rawUrl.startsWith("/api/")) {
    return `${getClientApiBaseUrl()}${rawUrl}`;
  }
  return rawUrl;
}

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
  logoBg = null,
  logoPadding = null,
}) => {
  const [imageError, setImageError] = useState(false);

  const canonicalKey = symbol.toUpperCase().trim();
  const cleanSymbol = canonicalKey
    .replace(".NS", "")
    .replace(".BO", "")
    .trim();

  useEffect(() => {
    setImageError(false);
  }, [canonicalKey, logoUrl]);

  // Dimensions
  const sizeClasses = {
    sm: "h-7 w-7 rounded-lg",
    md: "h-10 w-10 rounded-xl",
    lg: "h-12 w-12 rounded-xl",
    xl: "h-14 w-14 rounded-2xl",
  }[size];

  const dim = size === "sm" ? 28 : size === "md" ? 40 : size === "lg" ? 48 : 56;

  // 1. Dynamic backend-verified logo URL (supports future stocks with zero code changes)
  const verifiedLogo = VERIFIED_COMPANY_LOGOS[canonicalKey] ?? VERIFIED_COMPANY_LOGOS[cleanSymbol];
  const resolvedDynamicSrc = logoUrl ? resolveLogoSrc(logoUrl) : null;
  if (resolvedDynamicSrc && !imageError) {
    const label = verifiedLogo?.label || `${name || cleanSymbol} Official Logo`;
    const bgClass = logoBg ?? verifiedLogo?.bg ?? "bg-white";
    const padClass = logoPadding ?? verifiedLogo?.padding ?? "p-0.5";
    return (
      <div
        className={`relative overflow-hidden border border-slate-200 dark:border-cyan-500/25 flex items-center justify-center shadow-md select-none shrink-0 ${bgClass} ${sizeClasses} ${className}`}
        title={name || `${cleanSymbol} (${symbol})`}
        aria-label={label}
      >
        <Image
          src={resolvedDynamicSrc}
          alt={label}
          width={dim}
          height={dim}
          unoptimized
          className={`h-full w-full object-contain ${padClass}`}
          onError={() => setImageError(true)}
        />
      </div>
    );
  }

  // 2. If a verified genuine company logo exists in /symbols/manifest.json
  if (verifiedLogo && !imageError) {
    return (
      <div
        className={`relative overflow-hidden border border-slate-200 dark:border-cyan-500/25 flex items-center justify-center shadow-md select-none shrink-0 ${
          verifiedLogo.bg ?? "bg-white"
        } ${sizeClasses} ${className}`}
        title={name || `${cleanSymbol} (${symbol})`}
        aria-label={verifiedLogo.label}
      >
        <Image
          src={resolveLogoSrc(verifiedLogo.src)}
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

  // 3. Proprietary Invest IQ neural composite branding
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
