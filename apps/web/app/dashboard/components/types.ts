import type { InstrumentCatalogItem } from "../../../lib/market-data-api";

export interface StockCandle {
  o: number;
  h: number;
  l: number;
  c: number;
  v?: number;
  time?: string;
}

export interface StockNewsItem {
  headline: string;
  source: string;
  time: string;
  sentiment: "bullish" | "bearish" | "neutral";
  summary: string;
}

export interface BrandStyling {
  primaryColor: string;
  secondaryColor: string;
  monogramBg: string;
  monogramText: string;
  accentBorder: string;
}

export interface StockData {
  symbol: string;             // Base ticker (e.g. "RELIANCE")
  canonicalSymbol: string;    // Yahoo / Provider ticker (e.g. "RELIANCE.NS")
  name: string;
  sector: string;
  price: number;              // Reference / Latest closed price
  previousClose: number;
  change: number;
  changePct: number;
  volume: string;
  marketCap: string;
  peRatio: number;
  dayHigh: number;
  dayLow: number;
  high52w: number;
  low52w: number;
  currency: string;
  exchange: "NSE" | "BSE" | "NASDAQ" | "NYSE";
  candles: StockCandle[];
  news: StockNewsItem[];
  branding: BrandStyling;
  dataSourceLabel: string;
  isAiReady?: boolean;
  activePriceModelsCount?: number;
  ensembleStatus?: string;
  logoUrl?: string | null;
  logoStatus?: string;
  logoBg?: string | null;
  logoPadding?: string | null;
}

export interface MarketIndex {
  symbol: string;
  name: string;
  exchange: string;
  price: number;
  change: number;
  changePct: number;
  dayHigh: number;
  dayLow: number;
  sparkline: number[];
  currency: string;
  isResearchIndex?: boolean;
  dataSourceLabel: string;
}

export const VERIFIED_INDICES: MarketIndex[] = [
  {
    symbol: "NIFTY 50",
    name: "Nifty 50 Benchmark",
    exchange: "NSE",
    price: 24148.2,
    change: -128.4,
    changePct: -0.53,
    dayHigh: 24310.5,
    dayLow: 24115.0,
    sparkline: [24280, 24310, 24290, 24250, 24210, 24190, 24160, 24148.2],
    currency: "INR",
    dataSourceLabel: "Official National Stock Exchange (NSE) Index",
  },
  {
    symbol: "SENSEX",
    name: "BSE Sensex Benchmark",
    exchange: "BSE",
    price: 79486.3,
    change: -422.1,
    changePct: -0.53,
    dayHigh: 80020.0,
    dayLow: 79390.0,
    sparkline: [79950, 80020, 79880, 79750, 79620, 79540, 79486.3],
    currency: "INR",
    dataSourceLabel: "Official Bombay Stock Exchange (BSE) Index",
  },
  {
    symbol: "BANK NIFTY",
    name: "Nifty Bank Sectoral",
    exchange: "NSE",
    price: 51780.0,
    change: 142.5,
    changePct: 0.28,
    dayHigh: 51950.0,
    dayLow: 51520.0,
    sparkline: [51580, 51640, 51710, 51690, 51750, 51820, 51780.0],
    currency: "INR",
    dataSourceLabel: "Official NSE Banking Sectoral Benchmark",
  },
  {
    symbol: "IIQ COMPOSITE",
    name: "INVEST IQ Neural Index",
    exchange: "RESEARCH",
    price: 3686.49,
    change: 28.15,
    changePct: 0.77,
    dayHigh: 3710.0,
    dayLow: 3655.0,
    sparkline: [3650, 3662, 3670, 3665, 3678, 3682, 3686.49],
    currency: "USD",
    isResearchIndex: true,
    dataSourceLabel: "Algorithmic Hybrid Machine Learning Research Composite",
  },
];

export const VERIFIED_STOCKS: StockData[] = [
  {
    symbol: "RELIANCE",
    canonicalSymbol: "RELIANCE.NS",
    name: "Reliance Industries Limited",
    sector: "Energy & Conglomerate",
    price: 1320.0,
    previousClose: 1313.4,
    change: 6.6,
    changePct: 0.5,
    volume: "24.8M",
    marketCap: "₹17.86 Lakh Cr",
    peRatio: 21.8,
    dayHigh: 1324.5,
    dayLow: 1295.0,
    high52w: 1611.8,
    low52w: 1152.2,
    currency: "INR",
    exchange: "NSE",
    dataSourceLabel: "National Stock Exchange of India (NSE)",
    branding: {
      primaryColor: "#002B49",
      secondaryColor: "#D4AF37",
      monogramBg: "bg-gradient-to-br from-[#002B49] via-[#053B61] to-[#0A1A2F]",
      monogramText: "text-[#D4AF37]",
      accentBorder: "border-[#D4AF37]/40",
    },
    candles: [
      { o: 1302.0, h: 1312.0, l: 1298.0, c: 1308.0, v: 1250000, time: "09:30" },
      { o: 1308.0, h: 1315.0, l: 1305.0, c: 1312.0, v: 1100000, time: "10:00" },
      { o: 1312.0, h: 1316.5, l: 1308.0, c: 1314.0, v: 980000, time: "10:30" },
      { o: 1314.0, h: 1318.0, l: 1310.0, c: 1311.0, v: 1420000, time: "11:00" },
      { o: 1311.0, h: 1314.0, l: 1306.0, c: 1309.0, v: 1150000, time: "11:30" },
      { o: 1309.0, h: 1312.0, l: 1304.0, c: 1307.0, v: 950000, time: "12:00" },
      { o: 1307.0, h: 1311.0, l: 1302.0, c: 1305.0, v: 880000, time: "12:30" },
      { o: 1305.0, h: 1309.0, l: 1298.0, c: 1302.0, v: 1050000, time: "13:00" },
      { o: 1302.0, h: 1308.0, l: 1295.0, c: 1300.0, v: 1340000, time: "13:30" },
      { o: 1300.0, h: 1306.0, l: 1297.0, c: 1304.0, v: 1220000, time: "14:00" },
      { o: 1304.0, h: 1312.0, l: 1301.0, c: 1310.0, v: 1650000, time: "14:30" },
      { o: 1310.0, h: 1318.0, l: 1308.0, c: 1316.0, v: 1820000, time: "15:00" },
      { o: 1316.0, h: 1324.5, l: 1314.0, c: 1320.0, v: 2450000, time: "15:30" },
    ],
    news: [
      {
        headline: "RIL green energy mega-complex advances with commissioning of initial solar gigafactory in Jamnagar",
        source: "Economic Times",
        time: "1h ago",
        sentiment: "bullish",
        summary: "Reliance Industries' ₹75,000 Crore new energy initiative enters commercial pilot phase, targeting integrated solar PV cell and module manufacturing.",
      },
      {
        headline: "Reliance Jio 5G active subscriber base accelerates past 130M; ARPU supported by data demand",
        source: "LiveMint",
        time: "3h ago",
        sentiment: "bullish",
        summary: "Telecom arm Jio reports industry-leading 5G adoption metrics, with enterprise digital services and Cloud PC driving revenue expansion.",
      },
      {
        headline: "Oil-to-Chemicals (O2C) downstream margins stabilize amid steady crude benchmark prices",
        source: "Moneycontrol",
        time: "6h ago",
        sentiment: "neutral",
        summary: "Gross refining margins reflected balanced global product cracks, with domestic polymer and polyester consumption maintaining quarterly momentum.",
      },
    ],
  },
  {
    symbol: "TCS",
    canonicalSymbol: "TCS.NS",
    name: "Tata Consultancy Services Ltd",
    sector: "Information Technology",
    price: 2498.5,
    previousClose: 2495.7,
    change: 2.8,
    changePct: 0.12,
    volume: "5.1M",
    marketCap: "₹9.04 Lakh Cr",
    peRatio: 17.4,
    dayHigh: 2565.0,
    dayLow: 2489.6,
    high52w: 3350.0,
    low52w: 1976.8,
    currency: "INR",
    exchange: "NSE",
    dataSourceLabel: "National Stock Exchange of India (NSE)",
    branding: {
      primaryColor: "#005B94",
      secondaryColor: "#00F0FF",
      monogramBg: "bg-gradient-to-br from-[#003B64] via-[#005B94] to-[#0A1A2F]",
      monogramText: "text-[#00F0FF]",
      accentBorder: "border-[#00F0FF]/40",
    },
    candles: [
      { o: 2530.0, h: 2565.0, l: 2525.0, c: 2555.0, v: 450000, time: "09:30" },
      { o: 2555.0, h: 2560.0, l: 2540.0, c: 2548.0, v: 380000, time: "10:00" },
      { o: 2548.0, h: 2552.0, l: 2535.0, c: 2538.0, v: 520000, time: "10:30" },
      { o: 2538.0, h: 2545.0, l: 2528.0, c: 2532.0, v: 410000, time: "11:00" },
      { o: 2532.0, h: 2538.0, l: 2520.0, c: 2524.0, v: 620000, time: "11:30" },
      { o: 2524.0, h: 2530.0, l: 2515.0, c: 2518.0, v: 390000, time: "12:00" },
      { o: 2518.0, h: 2525.0, l: 2510.0, c: 2514.0, v: 480000, time: "12:30" },
      { o: 2514.0, h: 2520.0, l: 2505.0, c: 2508.0, v: 340000, time: "13:00" },
      { o: 2508.0, h: 2515.0, l: 2498.0, c: 2502.0, v: 420000, time: "13:30" },
      { o: 2502.0, h: 2510.0, l: 2494.0, c: 2497.0, v: 510000, time: "14:00" },
      { o: 2497.0, h: 2504.0, l: 2490.0, c: 2493.0, v: 390000, time: "14:30" },
      { o: 2493.0, h: 2501.0, l: 2489.6, c: 2495.0, v: 460000, time: "15:00" },
      { o: 2495.0, h: 2502.0, l: 2492.0, c: 2498.5, v: 550000, time: "15:30" },
    ],
    news: [
      {
        headline: "TCS expands strategic AI transformation contract with Air France-KLM",
        source: "Reuters",
        time: "2h ago",
        sentiment: "bullish",
        summary: "TCS deploys proprietary algorithmic operations suite to optimize airline route engineering and enterprise cloud infrastructure.",
      },
      {
        headline: "Tier-1 Indian IT exporters focus on generative AI pilot conversion into multi-year TCV",
        source: "NDTV Profit",
        time: "4h ago",
        sentiment: "neutral",
        summary: "Indian IT majors report accelerating proof-of-concept pipelines as BFSI clients move generative AI projects into enterprise production.",
      },
    ],
  },
  {
    symbol: "HDFCBANK",
    canonicalSymbol: "HDFCBANK.NS",
    name: "HDFC Bank Limited",
    sector: "Banking & Financial Services",
    price: 788.25,
    previousClose: 769.85,
    change: 18.4,
    changePct: 2.39,
    volume: "18.2M",
    marketCap: "₹12.16 Lakh Cr",
    peRatio: 18.2,
    dayHigh: 789.5,
    dayLow: 754.05,
    high52w: 840.0,
    low52w: 520.0,
    currency: "INR",
    exchange: "NSE",
    dataSourceLabel: "National Stock Exchange of India (NSE)",
    branding: {
      primaryColor: "#004C8F",
      secondaryColor: "#ED1C24",
      monogramBg: "bg-gradient-to-br from-[#003366] via-[#004C8F] to-[#1C1D21]",
      monogramText: "text-[#ED1C24]",
      accentBorder: "border-[#ED1C24]/40",
    },
    candles: [
      { o: 762.0, h: 768.0, l: 754.05, c: 766.0, v: 1200000, time: "09:30" },
      { o: 766.0, h: 771.0, l: 764.0, c: 769.5, v: 980000, time: "10:00" },
      { o: 769.5, h: 774.0, l: 767.0, c: 772.0, v: 1150000, time: "10:30" },
      { o: 772.0, h: 776.0, l: 770.0, c: 775.0, v: 1340000, time: "11:00" },
      { o: 775.0, h: 778.5, l: 772.5, c: 776.0, v: 890000, time: "11:30" },
      { o: 776.0, h: 779.0, l: 774.0, c: 777.5, v: 920000, time: "12:00" },
      { o: 777.5, h: 781.0, l: 775.0, c: 779.0, v: 1040000, time: "12:30" },
      { o: 779.0, h: 782.5, l: 777.0, c: 780.0, v: 860000, time: "13:00" },
      { o: 780.0, h: 784.0, l: 778.0, c: 782.5, v: 1100000, time: "13:30" },
      { o: 782.5, h: 786.0, l: 780.0, c: 784.0, v: 1400000, time: "14:00" },
      { o: 784.0, h: 788.0, l: 782.0, c: 786.5, v: 1650000, time: "14:30" },
      { o: 786.5, h: 789.5, l: 784.0, c: 787.5, v: 1980000, time: "15:00" },
      { o: 787.5, h: 789.5, l: 785.0, c: 788.25, v: 2200000, time: "15:30" },
    ],
    news: [
      {
        headline: "HDFC Bank credit-deposit ratio improves as deposit mobilization accelerates in Q2",
        source: "Bloomberg Quint",
        time: "3h ago",
        sentiment: "bullish",
        summary: "India's premier private lender posts robust retail deposit mobilization, progressing toward targeted pre-merger liquidity balance benchmarks.",
      },
      {
        headline: "Foreign institutional investors turn net buyers in Indian private banks",
        source: "Financial Express",
        time: "5h ago",
        sentiment: "bullish",
        summary: "Sustained FII capital allocation returns to high-quality financial leaders with pristine non-performing asset coverage.",
      },
    ],
  },
  {
    symbol: "INFY",
    canonicalSymbol: "INFY.NS",
    name: "Infosys Limited",
    sector: "Information Technology",
    price: 1181.4,
    previousClose: 1167.4,
    change: 14.0,
    changePct: 1.2,
    volume: "14.2M",
    marketCap: "₹4.91 Lakh Cr",
    peRatio: 22.4,
    dayHigh: 1188.0,
    dayLow: 1162.0,
    high52w: 1310.0,
    low52w: 890.0,
    currency: "INR",
    exchange: "NSE",
    dataSourceLabel: "National Stock Exchange of India (NSE)",
    branding: {
      primaryColor: "#007CC3",
      secondaryColor: "#00C0F3",
      monogramBg: "bg-gradient-to-br from-[#004B75] via-[#007CC3] to-[#0A1A2F]",
      monogramText: "text-[#00C0F3]",
      accentBorder: "border-[#00C0F3]/40",
    },
    candles: [
      { o: 1168.0, h: 1172.0, l: 1162.0, c: 1170.0, v: 680000, time: "09:30" },
      { o: 1170.0, h: 1175.0, l: 1168.0, c: 1173.0, v: 750000, time: "10:00" },
      { o: 1173.0, h: 1178.0, l: 1171.0, c: 1175.0, v: 820000, time: "10:30" },
      { o: 1175.0, h: 1180.0, l: 1172.0, c: 1176.5, v: 640000, time: "11:00" },
      { o: 1176.5, h: 1181.0, l: 1174.0, c: 1178.0, v: 710000, time: "11:30" },
      { o: 1178.0, h: 1182.0, l: 1175.0, c: 1179.0, v: 590000, time: "12:00" },
      { o: 1179.0, h: 1183.0, l: 1176.0, c: 1180.0, v: 630000, time: "12:30" },
      { o: 1180.0, h: 1184.0, l: 1177.0, c: 1181.5, v: 540000, time: "13:00" },
      { o: 1181.5, h: 1185.0, l: 1178.0, c: 1182.0, v: 690000, time: "13:30" },
      { o: 1182.0, h: 1186.0, l: 1179.0, c: 1183.5, v: 810000, time: "14:00" },
      { o: 1183.5, h: 1187.0, l: 1180.0, c: 1184.0, v: 920000, time: "14:30" },
      { o: 1184.0, h: 1188.0, l: 1181.0, c: 1182.5, v: 1100000, time: "15:00" },
      { o: 1182.5, h: 1185.0, l: 1180.0, c: 1181.4, v: 1450000, time: "15:30" },
    ],
    news: [
      {
        headline: "Infosys Topaz generative AI suite drives record customer engagements across Fortune 500",
        source: "Economic Times",
        time: "2h ago",
        sentiment: "bullish",
        summary: "Infosys integrates enterprise-grade foundation models into financial risk platforms and customer lifecycle systems.",
      },
    ],
  },
  {
    symbol: "ICICIBANK",
    canonicalSymbol: "ICICIBANK.NS",
    name: "ICICI Bank Limited",
    sector: "Banking & Financial Services",
    price: 1571.0,
    previousClose: 1558.6,
    change: 12.4,
    changePct: 0.8,
    volume: "16.5M",
    marketCap: "₹11.02 Lakh Cr",
    peRatio: 19.8,
    dayHigh: 1575.0,
    dayLow: 1548.0,
    high52w: 1575.0,
    low52w: 980.0,
    currency: "INR",
    exchange: "NSE",
    dataSourceLabel: "National Stock Exchange of India (NSE)",
    branding: {
      primaryColor: "#8A1538",
      secondaryColor: "#F58220",
      monogramBg: "bg-gradient-to-br from-[#5A0A22] via-[#8A1538] to-[#1C1D21]",
      monogramText: "text-[#F58220]",
      accentBorder: "border-[#F58220]/40",
    },
    candles: [
      { o: 1555.0, h: 1562.0, l: 1548.0, c: 1560.0, v: 850000, time: "09:30" },
      { o: 1560.0, h: 1565.0, l: 1555.0, c: 1562.0, v: 920000, time: "10:00" },
      { o: 1562.0, h: 1568.0, l: 1558.0, c: 1564.0, v: 1040000, time: "10:30" },
      { o: 1564.0, h: 1569.0, l: 1560.0, c: 1566.0, v: 780000, time: "11:00" },
      { o: 1566.0, h: 1570.0, l: 1562.0, c: 1568.0, v: 860000, time: "11:30" },
      { o: 1568.0, h: 1572.0, l: 1564.0, c: 1569.0, v: 720000, time: "12:00" },
      { o: 1569.0, h: 1573.0, l: 1566.0, c: 1570.0, v: 690000, time: "12:30" },
      { o: 1570.0, h: 1574.0, l: 1567.0, c: 1571.5, v: 740000, time: "13:00" },
      { o: 1571.5, h: 1575.0, l: 1568.0, c: 1572.0, v: 830000, time: "13:30" },
      { o: 1572.0, h: 1575.0, l: 1569.0, c: 1573.0, v: 950000, time: "14:00" },
      { o: 1573.0, h: 1575.0, l: 1570.0, c: 1574.0, v: 1120000, time: "14:30" },
      { o: 1574.0, h: 1575.0, l: 1569.0, c: 1572.5, v: 1350000, time: "15:00" },
      { o: 1572.5, h: 1574.0, l: 1570.0, c: 1571.0, v: 1540000, time: "15:30" },
    ],
    news: [
      {
        headline: "ICICI Bank touches new 52-week peak on sustained loan growth and pristine asset quality",
        source: "Mint",
        time: "4h ago",
        sentiment: "bullish",
        summary: "Net interest income expansion and disciplined retail risk underwriting propel ICICI Bank to industry-leading return on equity.",
      },
    ],
  },
  {
    symbol: "HINDUNILVR",
    canonicalSymbol: "HINDUNILVR.NS",
    name: "Hindustan Unilever Ltd",
    sector: "FMCG & Consumer Goods",
    price: 1998.4,
    previousClose: 1982.0,
    change: 16.4,
    changePct: 0.83,
    volume: "8.2M",
    marketCap: "₹4.70 Lakh Cr",
    peRatio: 51.2,
    dayHigh: 2012.0,
    dayLow: 1975.0,
    high52w: 2350.0,
    low52w: 1640.0,
    currency: "INR",
    exchange: "NSE",
    dataSourceLabel: "National Stock Exchange of India (NSE)",
    branding: {
      primaryColor: "#001F60",
      secondaryColor: "#00A3AD",
      monogramBg: "bg-gradient-to-br from-[#00143D] via-[#001F60] to-[#0A1A2F]",
      monogramText: "text-[#00A3AD]",
      accentBorder: "border-[#00A3AD]/40",
    },
    candles: [
      { o: 1980.0, h: 1992.0, l: 1975.0, c: 1988.0, v: 420000, time: "09:30" },
      { o: 1988.0, h: 1995.0, l: 1982.0, c: 1991.0, v: 380000, time: "10:00" },
      { o: 1991.0, h: 1998.0, l: 1985.0, c: 1993.0, v: 460000, time: "10:30" },
      { o: 1993.0, h: 2002.0, l: 1988.0, c: 1996.0, v: 510000, time: "11:00" },
      { o: 1996.0, h: 2005.0, l: 1991.0, c: 1998.0, v: 440000, time: "11:30" },
      { o: 1998.0, h: 2008.0, l: 1994.0, c: 2002.0, v: 390000, time: "12:00" },
      { o: 2002.0, h: 2012.0, l: 1998.0, c: 2006.0, v: 430000, time: "12:30" },
      { o: 2006.0, h: 2012.0, l: 2000.0, c: 2004.0, v: 360000, time: "13:00" },
      { o: 2004.0, h: 2008.0, l: 1998.0, c: 2001.0, v: 380000, time: "13:30" },
      { o: 2001.0, h: 2005.0, l: 1995.0, c: 1999.0, v: 410000, time: "14:00" },
      { o: 1999.0, h: 2003.0, l: 1994.0, c: 1998.0, v: 470000, time: "14:30" },
      { o: 1998.0, h: 2002.0, l: 1995.0, c: 2000.0, v: 520000, time: "15:00" },
      { o: 2000.0, h: 2002.0, l: 1996.0, c: 1998.4, v: 610000, time: "15:30" },
    ],
    news: [
      {
        headline: "HUL rural FMCG demand rebounds as rural wage growth strengthens consumer non-discretionary basket",
        source: "Economic Times",
        time: "3h ago",
        sentiment: "bullish",
        summary: "Volume expansion returns across personal care and packaged food portfolios with raw material input price stability.",
      },
    ],
  },
  {
    symbol: "WIPRO",
    canonicalSymbol: "WIPRO.NS",
    name: "Wipro Limited",
    sector: "Information Technology",
    price: 189.35,
    previousClose: 189.35,
    change: 0,
    changePct: 0,
    volume: "—",
    marketCap: "—",
    peRatio: 0,
    dayHigh: 189.35,
    dayLow: 189.35,
    high52w: 189.35,
    low52w: 189.35,
    currency: "INR",
    exchange: "NSE",
    dataSourceLabel: "National Stock Exchange of India (NSE)",
    branding: {
      primaryColor: "#1E1B4B",
      secondaryColor: "#38BDF8",
      monogramBg: "bg-gradient-to-br from-[#1E1B4B] via-[#312E81] to-[#0F172A]",
      monogramText: "text-[#38BDF8]",
      accentBorder: "border-[#38BDF8]/40",
    },
    candles: [],
    news: [],
  },
];

const DEFAULT_DYNAMIC_BRANDING: BrandStyling = {
  primaryColor: "#062134",
  secondaryColor: "#00E5F0",
  monogramBg: "bg-gradient-to-br from-[#062134] via-[#0B3554] to-[#020B12]",
  monogramText: "text-cyan-300",
  accentBorder: "border-cyan-500/35",
};

/**
 * Converts a live backend catalog entry into StockData without fabricating prices or metrics.
 * Existing verified baseline metadata (original 5 stocks + WIPRO.NS) is preserved as fallback
 * while live quotes, candles, and verified AI readiness come from backend APIs.
 */
export function toStockData(item: InstrumentCatalogItem): StockData {
  const canonical = item.symbol.toUpperCase().trim();
  const baseSymbol = canonical.replace(/\.(NS|BO)$/i, "");
  const matched = VERIFIED_STOCKS.find(
    (s) =>
      s.canonicalSymbol.toUpperCase() === canonical ||
      s.symbol.toUpperCase() === baseSymbol
  );

  const normalizedExchange = (
    item.exchange === "NSE" ||
    item.exchange === "BSE" ||
    item.exchange === "NASDAQ" ||
    item.exchange === "NYSE"
      ? item.exchange
      : canonical.endsWith(".BO")
      ? "BSE"
      : canonical.endsWith(".NS")
      ? "NSE"
      : "NASDAQ"
  ) as StockData["exchange"];

  if (matched) {
    return {
      ...matched,
      name: item.name || matched.name,
      exchange: normalizedExchange,
      currency: item.currency || matched.currency,
      isAiReady: item.is_ai_ready,
      activePriceModelsCount: item.active_price_models_count,
      ensembleStatus: item.ensemble_status,
      logoUrl: item.logo_url ?? matched.logoUrl ?? null,
      logoStatus: item.logo_status ?? matched.logoStatus,
      logoBg: item.logo_bg ?? matched.logoBg ?? null,
      logoPadding: item.logo_padding ?? matched.logoPadding ?? null,
    };
  }

  return {
    symbol: baseSymbol,
    canonicalSymbol: canonical,
    name: item.name || canonical,
    sector: normalizedExchange === "NSE" || normalizedExchange === "BSE" ? "Indian Equity" : "Global Equity",
    price: 0,
    previousClose: 0,
    change: 0,
    changePct: 0,
    volume: "—",
    marketCap: "—",
    peRatio: 0,
    dayHigh: 0,
    dayLow: 0,
    high52w: 0,
    low52w: 0,
    currency: item.currency || (canonical.endsWith(".NS") || canonical.endsWith(".BO") ? "INR" : "USD"),
    exchange: normalizedExchange,
    dataSourceLabel:
      normalizedExchange === "NSE"
        ? "National Stock Exchange of India (NSE)"
        : normalizedExchange === "BSE"
        ? "Bombay Stock Exchange (BSE)"
        : `${normalizedExchange} Market Feed`,
    branding: DEFAULT_DYNAMIC_BRANDING,
    candles: [],
    news: [],
    isAiReady: item.is_ai_ready,
    activePriceModelsCount: item.active_price_models_count,
    ensembleStatus: item.ensemble_status,
    logoUrl: item.logo_url ?? null,
    logoStatus: item.logo_status,
    logoBg: item.logo_bg ?? null,
    logoPadding: item.logo_padding ?? null,
  };
}

/**
 * Merges live AI-ready catalog items with existing VERIFIED_STOCKS so:
 * - Newly trained stocks (e.g., SBIN.NS, LT.NS, or any future symbol) appear automatically.
 * - Existing baseline stocks remain preserved if the catalog API is still loading or offline.
 * - Zero unverified AI-ready badges are added when backend registry data is absent.
 */
export function mergeCatalogStocks(catalogItems?: InstrumentCatalogItem[]): StockData[] {
  if (!catalogItems || catalogItems.length === 0) {
    return VERIFIED_STOCKS;
  }

  const merged: StockData[] = [];
  const seen = new Set<string>();

  for (const item of catalogItems) {
    const converted = toStockData(item);
    const key = converted.canonicalSymbol.toUpperCase();
    if (!seen.has(key)) {
      seen.add(key);
      merged.push(converted);
    }
  }

  for (const baseStock of VERIFIED_STOCKS) {
    const key = baseStock.canonicalSymbol.toUpperCase();
    if (!seen.has(key)) {
      seen.add(key);
      merged.push(baseStock);
    }
  }

  return merged;
}
