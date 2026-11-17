/**
 * Typed API client for market_data and news endpoints.
 * Public reference data endpoints that require no user token.
 */

import { buildQueryString, publicRequest } from "./api-client-helpers";

export interface CurrentPriceResponse {
  symbol: string;
  price: string;
  previous_close: string | null;
  source: string;
  is_stale_fallback: boolean;
  open?: string | null;
  high?: string | null;
  low?: string | null;
  volume?: number | null;
  daily_change?: string | null;
  daily_change_pct?: string | null;
  currency?: string;
  timestamp?: string | null;
  quoted_at?: string | null;
}

export interface PricePointResponse {
  as_of: string;
  price: string;
}

export interface HistoricalPricesResponse {
  symbol: string;
  interval: string;
  points: PricePointResponse[];
  data_completeness: string;
}

export interface OhlcvBarResponse {
  bar_time: string;
  open: string;
  high: string;
  low: string;
  close: string;
  adjusted_close: string;
  volume: number;
  is_closed: boolean;
  source: string;
}

export interface OhlcvBarsResponse {
  symbol: string;
  interval: string;
  bars: OhlcvBarResponse[];
  data_completeness: string;
}

export interface CorporateActionResponse {
  id: string;
  action_type: string;
  ratio: string | null;
  cash_amount: string | null;
  ex_date: string;
  announced_at: string | null;
}

export interface CorporateActionListResponse {
  items: CorporateActionResponse[];
}

export interface MarketStatusResponse {
  is_open: boolean;
  session: string;
  as_of: string;
  next_open: string | null;
}

export interface InstrumentSearchResult {
  id: string;
  symbol: string;
  exchange: string;
  name: string;
  asset_type: string;
  currency: string;
}

export interface InstrumentSearchResponse {
  items: InstrumentSearchResult[];
}

export interface NewsArticleItem {
  id: string;
  headline: string;
  summary: string;
  source: string;
  url: string;
  published_at: string;
  category: string;
  image_url: string | null;
  symbols: string[];
}

export interface NewsListResponse {
  items: NewsArticleItem[];
  symbol: string | null;
  total: number;
}

export interface ArticleSentimentItem {
  headline: string;
  sentiment: string;
  confidence: number;
  source: string;
  published_at: string;
  url?: string | null;
}

export interface NewsSentimentResponse {
  symbol: string;
  sentiment_score: number;
  verdict: string;
  confidence: number;
  articles_analyzed_count: number;
  time_period: string;
  articles: ArticleSentimentItem[];
  evaluated_at?: string | null;
  aggregation_methodology?: string;
  sentiment_scale: string;
}

export const marketDataApi = {
  getCurrentPrice: (symbol: string) =>
    publicRequest<CurrentPriceResponse>(`/api/v1/instruments/${symbol}/quote`),

  getHistoricalPrices: (
    symbol: string,
    params: { interval?: string; start?: string; end?: string } = {}
  ) =>
    publicRequest<HistoricalPricesResponse>(
      `/api/v1/instruments/${symbol}/prices${buildQueryString(params)}`
    ),

  getOhlcvBars: (
    symbol: string,
    params: { interval?: string; start?: string; end?: string } = {}
  ) =>
    publicRequest<OhlcvBarsResponse>(
      `/api/v1/instruments/${symbol}/bars${buildQueryString(params)}`
    ),

  getCorporateActions: (symbol: string) =>
    publicRequest<CorporateActionListResponse>(
      `/api/v1/instruments/${symbol}/corporate-actions`
    ),

  getMarketStatus: (exchange = "NSE") =>
    publicRequest<MarketStatusResponse>(
      `/api/v1/market/status${buildQueryString({ exchange })}`
    ),

  searchInstruments: (query: string, limit = 20) =>
    publicRequest<InstrumentSearchResponse>(
      `/api/v1/instruments/search${buildQueryString({ q: query, limit: String(limit) })}`
    ),

  getGeneralNews: (limit = 15) =>
    publicRequest<NewsListResponse>(`/api/v1/news${buildQueryString({ limit: String(limit) })}`),

  getCompanyNews: (symbol: string, limit = 15) =>
    publicRequest<NewsListResponse>(
      `/api/v1/news/${symbol}${buildQueryString({ limit: String(limit) })}`
    ),

  getNewsSentiment: (symbol: string) =>
    publicRequest<NewsSentimentResponse>(`/api/v1/news/${symbol}/sentiment`),
};
