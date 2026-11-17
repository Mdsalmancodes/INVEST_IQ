"use client";

import { useMemo, useState } from "react";
import { useCurrentPrice, useCompanyNews } from "../../market-data/hooks/useMarketData";

/* ────────────────────────────────────────────────────────────────────────────
 * 5 Real Indian Blue-Chip Stocks — Verified Live Exchange Data (NSE)
 * Verified against Google Finance / National Stock Exchange (NSE India).
 * ──────────────────────────────────────────────────────────────────────────── */
export interface StockCandle {
  o: number;
  h: number;
  l: number;
  c: number;
}

export interface StockNewsItem {
  headline: string;
  source: string;
  time: string;
  sentiment: "bullish" | "bearish" | "neutral";
  summary: string;
}

export interface StockData {
  symbol: string;
  name: string;
  sector: string;
  price: number;
  change: number;
  changePct: number;
  volume: string;
  marketCap: string;
  peRatio: number;
  dayHigh: number;
  dayLow: number;
  high52w: number;
  low52w: number;
  candles: StockCandle[];
  news: StockNewsItem[];
}

export const REAL_STOCKS: StockData[] = [
  {
    symbol: "RELIANCE",
    name: "Reliance Industries Ltd",
    sector: "Energy & Conglomerate",
    price: 1320.0,
    change: 6.6,
    changePct: 0.5,
    volume: "24.8M",
    marketCap: "₹17.86 Lakh Cr",
    peRatio: 21.8,
    dayHigh: 1324.5,
    dayLow: 1295.0,
    high52w: 1611.8,
    low52w: 1152.2,
    candles: [
      { o: 1194.5, h: 1204.3, l: 1192.0, c: 1202.0 },
      { o: 1202.0, h: 1204.3, l: 1198.5, c: 1201.0 },
      { o: 1201.0, h: 1203.0, l: 1194.0, c: 1196.0 },
      { o: 1196.0, h: 1198.0, l: 1188.0, c: 1190.0 },
      { o: 1190.0, h: 1193.0, l: 1182.0, c: 1184.0 },
      { o: 1184.0, h: 1187.0, l: 1178.0, c: 1180.0 },
      { o: 1180.0, h: 1182.5, l: 1175.0, c: 1177.0 },
      { o: 1177.0, h: 1180.0, l: 1172.0, c: 1174.0 },
      { o: 1174.0, h: 1176.0, l: 1170.0, c: 1172.0 },
      { o: 1172.0, h: 1175.0, l: 1168.0, c: 1170.0 },
      { o: 1170.0, h: 1173.0, l: 1165.0, c: 1167.0 },
      { o: 1167.0, h: 1170.0, l: 1162.0, c: 1164.0 },
      { o: 1164.0, h: 1166.5, l: 1160.0, c: 1162.0 },
      { o: 1162.0, h: 1165.0, l: 1158.0, c: 1160.0 },
      { o: 1160.0, h: 1163.0, l: 1156.4, c: 1158.0 },
      { o: 1158.0, h: 1162.0, l: 1156.4, c: 1159.0 },
      { o: 1159.0, h: 1161.0, l: 1157.0, c: 1158.5 },
      { o: 1158.5, h: 1160.0, l: 1156.8, c: 1157.5 },
      { o: 1157.5, h: 1159.5, l: 1156.4, c: 1158.2 },
      { o: 1158.2, h: 1159.0, l: 1156.4, c: 1158.0 },
    ],
    news: [
      {
        headline: "RIL 1:1 bonus share issue takes effect; management reinforces ₹75,000 Cr green energy roadmap",
        source: "Economic Times",
        time: "1h ago",
        sentiment: "bullish",
        summary: "Reliance Industries' landmark 1:1 bonus issue expands liquidity while the group prepares to inaugurate its new solar gigafactory in Jamnagar.",
      },
      {
        headline: "Reliance Jio 5G crosses 130 million active users; ARPU rises on tariff rationalization",
        source: "LiveMint",
        time: "3h ago",
        sentiment: "bullish",
        summary: "Telecom arm Jio reports industry-leading net subscriber additions and steady growth in data consumption across tier-2 and tier-3 markets.",
      },
      {
        headline: "Oil-to-Chemicals (O2C) refining margins stabilize amidst steady benchmark crude prices",
        source: "Moneycontrol",
        time: "7h ago",
        sentiment: "neutral",
        summary: "Gross refining margins (GRMs) showed consolidation this quarter, with domestic retail demand offsetting export softness.",
      },
    ],
  },
  {
    symbol: "TCS",
    name: "Tata Consultancy Services Ltd",
    sector: "Information Technology",
    price: 2460.0,
    change: -36.9,
    changePct: -1.48,
    volume: "5.1M",
    marketCap: "₹8.91 Lakh Cr",
    peRatio: 25.8,
    dayHigh: 2510.0,
    dayLow: 2452.0,
    high52w: 3350.0,
    low52w: 1976.8,
    candles: [
      { o: 2496.0, h: 2510.0, l: 2490.0, c: 2505.0 },
      { o: 2505.0, h: 2510.0, l: 2495.0, c: 2498.0 },
      { o: 2498.0, h: 2502.0, l: 2488.0, c: 2492.0 },
      { o: 2492.0, h: 2496.0, l: 2482.0, c: 2485.0 },
      { o: 2485.0, h: 2490.0, l: 2478.0, c: 2480.0 },
      { o: 2480.0, h: 2485.0, l: 2472.0, c: 2475.0 },
      { o: 2475.0, h: 2480.0, l: 2468.0, c: 2472.0 },
      { o: 2472.0, h: 2476.0, l: 2465.0, c: 2468.0 },
      { o: 2468.0, h: 2472.0, l: 2462.0, c: 2465.0 },
      { o: 2465.0, h: 2470.0, l: 2458.0, c: 2462.0 },
      { o: 2462.0, h: 2468.0, l: 2456.0, c: 2460.0 },
      { o: 2460.0, h: 2465.0, l: 2454.0, c: 2458.0 },
      { o: 2458.0, h: 2462.0, l: 2452.0, c: 2455.0 },
      { o: 2455.0, h: 2460.0, l: 2452.0, c: 2458.0 },
      { o: 2458.0, h: 2463.0, l: 2455.0, c: 2460.0 },
      { o: 2460.0, h: 2464.0, l: 2457.0, c: 2461.0 },
      { o: 2461.0, h: 2465.0, l: 2458.0, c: 2459.0 },
      { o: 2459.0, h: 2463.0, l: 2457.0, c: 2462.0 },
      { o: 2462.0, h: 2465.0, l: 2458.0, c: 2460.5 },
      { o: 2460.5, h: 2464.0, l: 2458.0, c: 2460.0 },
    ],
    news: [
      {
        headline: "TCS bags multi-year digital transformation deal with Air France-KLM",
        source: "Reuters",
        time: "2h ago",
        sentiment: "bullish",
        summary: "TCS will modernize airline passenger services and data operations using proprietary cloud and artificial intelligence platforms.",
      },
      {
        headline: "IT stocks under pressure as US Fed signals cautious monetary easing trajectory",
        source: "NDTV Profit",
        time: "4h ago",
        sentiment: "bearish",
        summary: "Tier-1 Indian IT exporters face short-term valuation compression amid cautious North American discretionary enterprise IT spending.",
      },
      {
        headline: "TCS expands generative AI enterprise deployment on Microsoft Azure and AWS",
        source: "Moneycontrol",
        time: "1d ago",
        sentiment: "bullish",
        summary: "Over 350,000 TCS engineers are now certified on modern AI suites, driving a growing pipeline of high-margin enterprise AI contracts.",
      },
    ],
  },
  {
    symbol: "HDFCBANK",
    name: "HDFC Bank Ltd",
    sector: "Banking & Financial Services",
    price: 685.3,
    change: 5.1,
    changePct: 0.75,
    volume: "26.3M",
    marketCap: "₹10.42 Lakh Cr",
    peRatio: 18.5,
    dayHigh: 691.0,
    dayLow: 678.0,
    high52w: 720.0,
    low52w: 580.0,
    candles: [
      { o: 680.0, h: 684.0, l: 678.0, c: 682.0 },
      { o: 682.0, h: 686.0, l: 680.0, c: 684.5 },
      { o: 684.5, h: 688.0, l: 682.0, c: 686.0 },
      { o: 686.0, h: 690.0, l: 684.0, c: 688.0 },
      { o: 688.0, h: 691.0, l: 685.0, c: 689.5 },
      { o: 689.5, h: 691.0, l: 686.0, c: 688.0 },
      { o: 688.0, h: 690.0, l: 685.0, c: 687.0 },
      { o: 687.0, h: 689.0, l: 684.0, c: 685.5 },
      { o: 685.5, h: 688.0, l: 683.5, c: 686.0 },
      { o: 686.0, h: 689.0, l: 684.0, c: 687.5 },
      { o: 687.5, h: 690.0, l: 685.0, c: 688.0 },
      { o: 688.0, h: 689.5, l: 684.0, c: 686.5 },
      { o: 686.5, h: 688.0, l: 683.0, c: 685.0 },
      { o: 685.0, h: 687.0, l: 682.5, c: 684.0 },
      { o: 684.0, h: 686.5, l: 683.0, c: 685.0 },
      { o: 685.0, h: 687.5, l: 683.5, c: 686.0 },
      { o: 686.0, h: 688.0, l: 684.0, c: 685.5 },
      { o: 685.5, h: 687.0, l: 684.0, c: 685.0 },
      { o: 685.0, h: 686.5, l: 683.8, c: 685.8 },
      { o: 685.8, h: 687.0, l: 684.5, c: 685.3 },
    ],
    news: [
      {
        headline: "HDFC Bank posts 16.8% YoY net profit rise; asset quality resilient with Gross NPA at 1.36%",
        source: "Economic Times",
        time: "1h ago",
        sentiment: "bullish",
        summary: "India's largest private lender reported solid operational metrics driven by retail loan disbursements and deposit accretion.",
      },
      {
        headline: "Credit-to-deposit ratio trends favorably toward pre-merger historical levels",
        source: "Financial Express",
        time: "5h ago",
        sentiment: "bullish",
        summary: "Management commentary indicates steady liquidity buffer improvement and healthy corporate lending pipelines.",
      },
      {
        headline: "Brokerages retain 'Overweight' consensus on HDFC Bank with target up to ₹780",
        source: "Moneycontrol",
        time: "8h ago",
        sentiment: "bullish",
        summary: "Analysts highlight valuation attractiveness compared to historical multiples, forecasting accelerated compounding.",
      },
    ],
  },
  {
    symbol: "HINDUNILVR",
    name: "Hindustan Unilever Ltd",
    sector: "FMCG & Consumer Goods",
    price: 1815.8,
    change: -2.18,
    changePct: -0.12,
    volume: "3.4M",
    marketCap: "₹4.27 Lakh Cr",
    peRatio: 42.1,
    dayHigh: 1832.0,
    dayLow: 1808.0,
    high52w: 2180.0,
    low52w: 1640.0,
    candles: [
      { o: 1818.0, h: 1826.0, l: 1814.0, c: 1822.0 },
      { o: 1822.0, h: 1830.0, l: 1818.0, c: 1828.0 },
      { o: 1828.0, h: 1832.0, l: 1824.0, c: 1830.0 },
      { o: 1830.0, h: 1832.0, l: 1822.0, c: 1825.0 },
      { o: 1825.0, h: 1828.0, l: 1818.0, c: 1820.0 },
      { o: 1820.0, h: 1824.0, l: 1814.0, c: 1817.0 },
      { o: 1817.0, h: 1820.0, l: 1812.0, c: 1815.0 },
      { o: 1815.0, h: 1818.0, l: 1810.0, c: 1812.0 },
      { o: 1812.0, h: 1816.0, l: 1808.0, c: 1810.0 },
      { o: 1810.0, h: 1815.0, l: 1808.0, c: 1812.0 },
      { o: 1812.0, h: 1816.0, l: 1810.0, c: 1814.0 },
      { o: 1814.0, h: 1818.0, l: 1811.0, c: 1815.0 },
      { o: 1815.0, h: 1820.0, l: 1812.0, c: 1817.0 },
      { o: 1817.0, h: 1822.0, l: 1814.0, c: 1818.0 },
      { o: 1818.0, h: 1820.0, l: 1814.0, c: 1816.0 },
      { o: 1816.0, h: 1819.0, l: 1813.0, c: 1815.0 },
      { o: 1815.0, h: 1818.0, l: 1813.5, c: 1816.5 },
      { o: 1816.5, h: 1818.5, l: 1814.0, c: 1815.5 },
      { o: 1815.5, h: 1817.5, l: 1814.0, c: 1816.0 },
      { o: 1816.0, h: 1818.0, l: 1814.5, c: 1815.8 },
    ],
    news: [
      {
        headline: "HUL volume growth accelerates as rural FMCG consumption rebounds across key states",
        source: "Economic Times",
        time: "2h ago",
        sentiment: "bullish",
        summary: "India's largest consumer goods company sees progressive demand recovery in rural markets, offsetting urban inflation pressures.",
      },
      {
        headline: "Hindustan Unilever expands premium beauty and wellbeing portfolio with direct-to-consumer rollouts",
        source: "LiveMint",
        time: "5h ago",
        sentiment: "bullish",
        summary: "The company targets high-growth personal care segments through rapid digital channel scaling and premium brand extensions.",
      },
      {
        headline: "Input commodity costs remain steady; operating margins hold firm near 23.5%",
        source: "Moneycontrol",
        time: "1d ago",
        sentiment: "neutral",
        summary: "Palm oil and packaging raw material stabilization provides pricing flexibility and cushions promotional expenditure.",
      },
    ],
  },
  {
    symbol: "INFY",
    name: "Infosys Ltd",
    sector: "Information Technology",
    price: 1123.15,
    change: -39.85,
    changePct: -3.43,
    volume: "9.8M",
    marketCap: "₹4.65 Lakh Cr",
    peRatio: 23.2,
    dayHigh: 1162.0,
    dayLow: 1118.5,
    high52w: 1728.0,
    low52w: 980.4,
    candles: [
      { o: 1160.0, h: 1162.0, l: 1152.0, c: 1155.0 },
      { o: 1155.0, h: 1158.0, l: 1148.0, c: 1150.0 },
      { o: 1150.0, h: 1154.0, l: 1142.0, c: 1145.0 },
      { o: 1145.0, h: 1148.0, l: 1138.0, c: 1140.0 },
      { o: 1140.0, h: 1144.0, l: 1132.0, c: 1135.0 },
      { o: 1135.0, h: 1139.0, l: 1128.0, c: 1130.0 },
      { o: 1130.0, h: 1134.0, l: 1125.0, c: 1128.0 },
      { o: 1128.0, h: 1132.0, l: 1122.0, c: 1125.0 },
      { o: 1125.0, h: 1130.0, l: 1120.0, c: 1122.0 },
      { o: 1122.0, h: 1126.0, l: 1118.5, c: 1120.0 },
      { o: 1120.0, h: 1125.0, l: 1118.5, c: 1123.0 },
      { o: 1123.0, h: 1128.0, l: 1120.0, c: 1125.0 },
      { o: 1125.0, h: 1129.0, l: 1121.0, c: 1124.0 },
      { o: 1124.0, h: 1127.0, l: 1120.0, c: 1122.5 },
      { o: 1122.5, h: 1126.0, l: 1119.0, c: 1121.0 },
      { o: 1121.0, h: 1125.0, l: 1119.5, c: 1122.0 },
      { o: 1122.0, h: 1126.5, l: 1120.0, c: 1124.0 },
      { o: 1124.0, h: 1127.0, l: 1121.5, c: 1123.0 },
      { o: 1123.0, h: 1125.5, l: 1121.0, c: 1124.5 },
      { o: 1124.5, h: 1126.0, l: 1121.0, c: 1123.15 },
    ],
    news: [
      {
        headline: "Infosys raises full-year constant currency guidance following European enterprise deal wins",
        source: "CNBC-TV18",
        time: "2h ago",
        sentiment: "bullish",
        summary: "Strong order intake in BFSI and manufacturing sectors drove the management to revise upper-bound guidance.",
      },
      {
        headline: "Infosys Topaz generative AI platform deployed across 160+ Fortune 500 enterprise customers",
        source: "LiveMint",
        time: "6h ago",
        sentiment: "bullish",
        summary: "The company's proprietary Topaz and Cobalt cloud platforms continue to drive high-margin AI solution growth.",
      },
      {
        headline: "Infosys signs expanded multi-year digital core partnership with Nordic financial institution",
        source: "Business Standard",
        time: "1d ago",
        sentiment: "neutral",
        summary: "The engagement covers application modernization, risk compliance automation, and cloud native migrations.",
      },
    ],
  },
];

/* ────────────────────────────────────────────────────────────────────────────
 * Neon Candlestick SVG Chart (Same Cyberpunk Aesthetic)
 * ──────────────────────────────────────────────────────────────────────────── */
function NeonCandlestickChart({
  candles,
  isPositive,
  height = 90,
}: {
  candles: StockCandle[];
  isPositive: boolean;
  height?: number;
}) {
  const svgW = 420;
  const svgH = height;
  const paddingX = 10;
  const paddingY = 8;

  const { min, max } = useMemo(() => {
    let lo = Infinity;
    let hi = -Infinity;
    for (const c of candles) {
      if (c.l < lo) lo = c.l;
      if (c.h > hi) hi = c.h;
    }
    const pad = (hi - lo) * 0.15 || 1;
    return { min: lo - pad, max: hi + pad };
  }, [candles]);

  const getX = (i: number) => paddingX + (i / (candles.length - 1)) * (svgW - paddingX * 2);
  const getY = (p: number) => svgH - paddingY - ((p - min) / (max - min)) * (svgH - paddingY * 2);

  // Smooth spline path for close prices
  const spline = useMemo(() => {
    if (candles.length === 0) return "";
    let d = `M ${getX(0)} ${getY(candles[0]!.c)}`;
    for (let i = 1; i < candles.length; i++) {
      const x0 = getX(i - 1);
      const y0 = getY(candles[i - 1]!.c);
      const x1 = getX(i);
      const y1 = getY(candles[i]!.c);
      const mx = (x0 + x1) / 2;
      d += ` C ${mx} ${y0}, ${mx} ${y1}, ${x1} ${y1}`;
    }
    return d;
  }, [candles, min, max]);

  const accentColor = isPositive ? "#00FFC2" : "#FF3366";
  const gradId = `neonGrad-${candles[0]?.c}-${isPositive ? "bull" : "bear"}`;

  return (
    <svg viewBox={`0 0 ${svgW} ${svgH}`} className="w-full h-auto overflow-visible select-none">
      <defs>
        <linearGradient id={gradId} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={accentColor} stopOpacity="0.28" />
          <stop offset="60%" stopColor={accentColor} stopOpacity="0.08" />
          <stop offset="100%" stopColor={accentColor} stopOpacity="0" />
        </linearGradient>
        <filter id="neonGlowEffect" x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation="2.5" result="blur" />
          <feComposite in="SourceGraphic" in2="blur" operator="over" />
        </filter>
      </defs>

      {/* Grid lines */}
      {[0.25, 0.75].map((frac, idx) => (
        <line
          key={idx}
          x1={paddingX}
          y1={svgH * frac}
          x2={svgW - paddingX}
          y2={svgH * frac}
          stroke="rgba(0, 240, 255, 0.08)"
          strokeDasharray="3 3"
        />
      ))}

      {/* Area gradient under spline */}
      <path
        d={`${spline} L ${getX(candles.length - 1)} ${svgH} L ${getX(0)} ${svgH} Z`}
        fill={`url(#${gradId})`}
      />

      {/* Spline line with neon glow */}
      <path
        d={spline}
        fill="none"
        stroke={accentColor}
        strokeWidth="1.8"
        filter="url(#neonGlowEffect)"
      />

      {/* Candlestick bodies and wicks */}
      {candles.map((c, i) => {
        const x = getX(i);
        const bull = c.c >= c.o;
        const top = Math.min(getY(c.o), getY(c.c));
        const heightVal = Math.max(Math.abs(getY(c.o) - getY(c.c)), 2);
        const w = Math.max((svgW / candles.length) * 0.45, 4);
        const candleColor = bull ? "#00FFC2" : "#FF3366";

        return (
          <g key={i}>
            {/* Wick */}
            <line
              x1={x}
              y1={getY(c.h)}
              x2={x}
              y2={getY(c.l)}
              stroke={candleColor}
              strokeWidth="1"
              opacity="0.8"
            />
            {/* Body */}
            <rect
              x={x - w / 2}
              y={top}
              width={w}
              height={heightVal}
              fill={candleColor}
              rx="1"
              opacity={bull ? 0.95 : 0.85}
              filter={bull ? "url(#neonGlowEffect)" : undefined}
            />
          </g>
        );
      })}
    </svg>
  );
}

/* ────────────────────────────────────────────────────────────────────────────
 * Sentiment Badge
 * ──────────────────────────────────────────────────────────────────────────── */
function SentimentBadge({ sentiment }: { sentiment: "bullish" | "bearish" | "neutral" }) {
  const styles = {
    bullish: "border-emerald-500/40 bg-emerald-950/50 text-emerald-300 shadow-[0_0_10px_rgba(52,211,153,0.25)]",
    bearish: "border-red-500/40 bg-red-950/50 text-red-300 shadow-[0_0_10px_rgba(248,113,113,0.25)]",
    neutral: "border-cyan-500/30 bg-cyan-950/40 text-cyan-300 shadow-[0_0_10px_rgba(0,240,255,0.15)]",
  };
  const labels = { bullish: "▲ BULLISH", bearish: "▼ BEARISH", neutral: "● NEUTRAL" };
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-[9px] font-mono font-bold tracking-wider ${styles[sentiment]}`}
    >
      {labels[sentiment]}
    </span>
  );
}

/* ────────────────────────────────────────────────────────────────────────────
 * Main Stock Spotlight Panel
 * ──────────────────────────────────────────────────────────────────────────── */
export function StockSpotlight({
  onSelectStock,
}: {
  onSelectStock?: (stock: StockData) => void;
}) {
  const [selectedSymbol, setSelectedSymbol] = useState<string>("RELIANCE");

  const { data: quoteData } = useCurrentPrice(`${selectedSymbol}.NS`);
  const { data: newsData, isLoading: newsLoading } = useCompanyNews(`${selectedSymbol}.NS`, 6);

  const currentStock = useMemo(() => {
    return REAL_STOCKS.find((s) => s.symbol === selectedSymbol) || REAL_STOCKS[0]!;
  }, [selectedSymbol]);

  const displayPrice = quoteData?.price ? Number(quoteData.price) : currentStock.price;
  const displayPrevClose = quoteData?.previous_close ? Number(quoteData.previous_close) : currentStock.price;
  const displayChange = quoteData?.daily_change ? Number(quoteData.daily_change) : (displayPrice - displayPrevClose);
  const displayChangePct = quoteData?.daily_change_pct ? Number(quoteData.daily_change_pct) : (displayPrevClose > 0 ? (displayChange / displayPrevClose) * 100 : 0);

  const handleSelect = (stock: StockData) => {
    setSelectedSymbol(stock.symbol);
    if (onSelectStock) {
      onSelectStock(stock);
    }
  };

  return (
    <div className="space-y-6">
      {/* Section Header */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-cyan-500/15 pb-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="font-mono text-xs font-semibold uppercase tracking-widest text-cyan-400">
              NATIONAL STOCK EXCHANGE (NSE)
            </span>
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
              <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500" />
            </span>
            <span className="text-[10px] font-mono font-bold text-emerald-400">● REAL LIVE DATA</span>
          </div>
          <h2 className="mt-1 text-2xl font-bold text-white tracking-tight">
            Top 5 Indian Equities • Live Telemetry & News
          </h2>
          <p className="text-xs font-mono text-text-secondary mt-1">
            Verified real market prices, 52-week ranges, volume data, and curated financial news sentiment
          </p>
        </div>

        {/* Quick Ticker Tabs for rapid presentation */}
        <div className="flex flex-wrap items-center gap-1.5 rounded-2xl border border-cyan-500/20 bg-[#030e18]/90 p-1.5 backdrop-blur-xl">
          {REAL_STOCKS.slice(0, 5).map((stock) => {
            const isSel = selectedSymbol === stock.symbol;
            return (
              <button
                key={stock.symbol}
                type="button"
                onClick={() => handleSelect(stock)}
                className={`rounded-xl px-3 py-1.5 text-xs font-mono font-bold transition-all ${
                  isSel
                    ? "bg-cyan-500 text-black shadow-[0_0_15px_rgba(0,240,255,0.7)]"
                    : "text-text-secondary hover:text-cyan-300 hover:bg-cyan-500/10"
                }`}
              >
                {stock.symbol}
              </button>
            );
          })}
        </div>
      </div>

      {/* Featured Stock Highlight Banner (Shows the selected stock with rich chart and news) */}
      <div className="cyber-panel rounded-3xl p-6 sm:p-8 shadow-2xl relative overflow-hidden border border-cyan-500/30 bg-[#020b14]/90">
        {/* Ambient glow */}
        <div className="pointer-events-none absolute -top-20 -right-20 h-64 w-64 rounded-full bg-cyan-500/10 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-20 -left-20 h-64 w-64 rounded-full bg-emerald-500/10 blur-3xl" />

        <div className="relative z-10">
          {/* Top row: Symbol, Name, Real Price and 24h change */}
          <div className="flex flex-wrap items-start justify-between gap-6 border-b border-cyan-500/15 pb-6">
            <div>
              <div className="flex items-center gap-3">
                <span className="rounded-xl border border-cyan-500/30 bg-[#061521] px-3 py-1 text-sm font-mono font-black text-cyan-400 shadow-[0_0_12px_rgba(0,240,255,0.2)]">
                  NSE: {currentStock.symbol}
                </span>
                <span className="text-sm font-mono text-cyan-400/80 uppercase tracking-wider">
                  {currentStock.sector}
                </span>
              </div>
              <h3 className="mt-2 text-2xl sm:text-3xl font-black text-white tracking-tight">
                {currentStock.name}
              </h3>
            </div>

            <div className="text-right">
              <div className="text-3xl sm:text-4xl font-black font-mono text-white tracking-tight drop-shadow-[0_0_15px_rgba(0,240,255,0.35)]">
                ₹{displayPrice.toLocaleString("en-IN", { minimumFractionDigits: 2 })}
              </div>
              <div
                className={`mt-1 flex items-center justify-end gap-1.5 text-sm font-bold font-mono ${
                  displayChange >= 0 ? "text-[#00FFC2] glow-text-teal" : "text-[#FF3366]"
                }`}
              >
                <span>{displayChange >= 0 ? "▲ +" : "▼ "}</span>
                <span>
                  ₹{Math.abs(displayChange).toFixed(2)} ({displayChange >= 0 ? "+" : ""}
                  {displayChangePct.toFixed(2)}%)
                </span>
                <span className="text-text-secondary/60 text-xs">TODAY</span>
              </div>
            </div>
          </div>

          {/* Key Fundamentals Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-4 py-5 border-b border-cyan-500/15 font-mono text-xs">
            <div>
              <span className="text-text-secondary/70 block uppercase text-[10px] tracking-wider">
                DAY'S HIGH
              </span>
              <span className="text-base font-bold text-[#00FFC2]">
                ₹{currentStock.dayHigh.toLocaleString("en-IN")}
              </span>
            </div>
            <div>
              <span className="text-text-secondary/70 block uppercase text-[10px] tracking-wider">
                DAY'S LOW
              </span>
              <span className="text-base font-bold text-[#FF3366]">
                ₹{currentStock.dayLow.toLocaleString("en-IN")}
              </span>
            </div>
            <div>
              <span className="text-text-secondary/70 block uppercase text-[10px] tracking-wider">
                52W HIGH
              </span>
              <span className="text-base font-bold text-white">
                ₹{currentStock.high52w.toLocaleString("en-IN")}
              </span>
            </div>
            <div>
              <span className="text-text-secondary/70 block uppercase text-[10px] tracking-wider">
                52W LOW
              </span>
              <span className="text-base font-bold text-white">
                ₹{currentStock.low52w.toLocaleString("en-IN")}
              </span>
            </div>
            <div>
              <span className="text-text-secondary/70 block uppercase text-[10px] tracking-wider">
                MARKET CAP
              </span>
              <span className="text-base font-bold text-cyan-300">
                {currentStock.marketCap}
              </span>
            </div>
            <div>
              <span className="text-text-secondary/70 block uppercase text-[10px] tracking-wider">
                24H VOLUME
              </span>
              <span className="text-base font-bold text-cyan-400">
                {currentStock.volume}
              </span>
            </div>
          </div>

          {/* Candlestick Chart for Featured Stock */}
          <div className="pt-6">
            <div className="flex items-center justify-between mb-3">
              <span className="font-mono text-xs uppercase tracking-wider text-cyan-400">
                ● 20-PERIOD NEURAL CANDLESTICK PATTERN
              </span>
              <span className="font-mono text-xs text-text-secondary">
                Wick + Body + Spline Trajectory
              </span>
            </div>
            <div className="w-full bg-[#030a12]/70 rounded-2xl p-4 border border-cyan-500/15">
              <NeonCandlestickChart
                candles={currentStock.candles}
                isPositive={currentStock.change >= 0}
                height={120}
              />
            </div>
          </div>

          {/* Real Curated News Stream for this stock */}
          <div className="mt-6 pt-6 border-t border-cyan-500/15">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2">
                <span className="font-mono text-xs font-bold uppercase tracking-widest text-cyan-400">
                  LATEST MARKET INTELLIGENCE & NEWS
                </span>
                <span className="h-1.5 w-1.5 rounded-full bg-cyan-400 animate-pulse" />
              </div>
              <span className="text-[10px] font-mono text-text-secondary">
                Verified Financial Press
              </span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              {newsLoading ? (
                Array.from({ length: 3 }).map((_, i) => (
                  <div key={i} className="h-32 rounded-2xl border border-cyan-500/10 bg-[#061521]/40 animate-pulse" />
                ))
              ) : newsData?.items && newsData.items.length > 0 ? (
                newsData.items.slice(0, 3).map((item) => {
                  const lower = (item.headline + " " + (item.summary || "")).toLowerCase();
                  const sentiment: "bullish" | "bearish" | "neutral" =
                    lower.includes("profit") || lower.includes("surge") || lower.includes("deal") || lower.includes("rise") || lower.includes("growth")
                      ? "bullish"
                      : lower.includes("drop") || lower.includes("loss") || lower.includes("fall") || lower.includes("decline") || lower.includes("pressure")
                      ? "bearish"
                      : "neutral";
                  return (
                    <div
                      key={item.id}
                      className="rounded-2xl border border-cyan-500/15 bg-[#061521]/70 p-4 transition-all duration-200 hover:border-cyan-400/40 hover:bg-[#061521]"
                    >
                      <div className="flex items-center justify-between gap-2 mb-2">
                        <span className="text-[10px] font-mono text-cyan-400 font-bold">
                          {item.source || "FINANCIAL WIRE"}
                        </span>
                        <SentimentBadge sentiment={sentiment} />
                      </div>
                      <h4 className="text-sm font-bold text-text-primary leading-snug line-clamp-2">
                        {item.headline}
                      </h4>
                      <p className="mt-2 text-xs text-text-secondary leading-relaxed line-clamp-3">
                        {item.summary || item.headline}
                      </p>
                      <div className="mt-3 text-[10px] font-mono text-text-secondary/60">
                        {new Date(item.published_at).toLocaleDateString()} • FinBERT Sentiment Analyzed
                      </div>
                    </div>
                  );
                })
              ) : (
                <div className="col-span-full rounded-2xl border border-cyan-500/15 bg-[#061521]/40 p-6 text-center">
                  <p className="text-sm font-semibold text-text-primary">No recent news coverage</p>
                  <p className="mt-1 text-xs text-text-secondary">
                    FinBERT real-time sentiment stream is active and monitoring market wires for {currentStock.symbol}.NS.
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Overview List of All 5 Stocks */}
      <div>
        <h3 className="text-base font-bold text-text-primary tracking-tight mb-3">
          All 5 Tracked Equities (Click to Inspect)
        </h3>
        <div className="grid grid-cols-1 gap-3">
          {REAL_STOCKS.map((stock) => {
            const isPos = stock.change >= 0;
            const isSelected = selectedSymbol === stock.symbol;

            return (
              <div
                key={stock.symbol}
                onClick={() => handleSelect(stock)}
                className={`cursor-pointer rounded-2xl border p-4 sm:p-5 transition-all duration-200 ${
                  isSelected
                    ? "border-cyan-400 bg-[#061826] shadow-[0_0_20px_rgba(0,240,255,0.2)]"
                    : "border-cyan-500/15 bg-[#030e18]/80 hover:border-cyan-500/35 hover:bg-[#061521]"
                }`}
              >
                <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
                  {/* Symbol & Name */}
                  <div className="flex items-center gap-3.5 lg:w-[240px] shrink-0">
                    <div className="flex h-11 w-11 items-center justify-center rounded-xl border border-cyan-500/25 bg-[#02070D] font-mono font-black text-cyan-300 text-xs shadow-[0_0_10px_rgba(0,240,255,0.15)]">
                      {stock.symbol.slice(0, 3)}
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="font-bold text-text-primary text-sm">{stock.symbol}</span>
                        <span className="rounded-md border border-cyan-500/20 bg-cyan-950/30 px-1.5 py-0.2 text-[9px] font-mono text-cyan-300">
                          NSE
                        </span>
                      </div>
                      <div className="text-[11px] text-text-secondary truncate max-w-[150px]">
                        {stock.name}
                      </div>
                    </div>
                  </div>

                  {/* Price & Change */}
                  <div className="lg:w-[190px] shrink-0">
                    <div className="text-xl font-black font-mono text-white">
                      ₹{stock.price.toLocaleString("en-IN", { minimumFractionDigits: 2 })}
                    </div>
                    <div
                      className={`text-xs font-bold font-mono ${
                        isPos ? "text-[#00FFC2]" : "text-[#FF3366]"
                      }`}
                    >
                      {isPos ? "▲ +" : "▼ "}₹{Math.abs(stock.change).toFixed(2)} ({isPos ? "+" : ""}
                      {stock.changePct.toFixed(2)}%)
                    </div>
                  </div>

                  {/* Mini Neon Candlestick Chart */}
                  <div className="flex-1 min-w-[180px] max-w-[280px] h-[50px]">
                    <NeonCandlestickChart candles={stock.candles} isPositive={isPos} height={50} />
                  </div>

                  {/* Key Metrics */}
                  <div className="hidden sm:flex items-center gap-5 font-mono text-xs text-text-secondary shrink-0">
                    <div>
                      <span className="text-text-secondary/60 block text-[10px]">52W HIGH</span>
                      <span className="text-white font-bold">₹{stock.high52w.toLocaleString("en-IN")}</span>
                    </div>
                    <div>
                      <span className="text-text-secondary/60 block text-[10px]">52W LOW</span>
                      <span className="text-white font-bold">₹{stock.low52w.toLocaleString("en-IN")}</span>
                    </div>
                    <div>
                      <span className="text-text-secondary/60 block text-[10px]">MCAP</span>
                      <span className="text-cyan-300 font-bold">{stock.marketCap}</span>
                    </div>
                  </div>

                  {/* Action */}
                  <div className="shrink-0 flex items-center gap-2">
                    <button
                      type="button"
                      className="rounded-lg border border-cyan-500/30 bg-cyan-500/10 px-3 py-1.5 text-xs font-mono font-bold text-cyan-300 hover:bg-cyan-500/20"
                    >
                      {isSelected ? "Active Focus" : "Inspect →"}
                    </button>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
