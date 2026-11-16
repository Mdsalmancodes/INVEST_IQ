/**
 * Typed API client for portfolio endpoints — follows lib/auth-api.ts's
 * request<T>() pattern (Document 2 §5.2). Unlike auth, portfolio endpoints
 * always require a bearer access token, obtained from useAuthStore
 * (Document 3 §7.5 — every portfolio_id path is scoped server-side by the
 * authenticated user, this client never needs to pass a user id).
 */

import { authorizedRequest, buildQueryString } from "./api-client-helpers";

export interface PortfolioResponse {
  id: string;
  user_id: string;
  name: string;
  base_currency: string;
  is_paper: boolean;
  created_at: string;
  updated_at: string;
}

export interface PortfolioListResponse {
  items: PortfolioResponse[];
  total_count: number;
  page: number;
  page_size: number;
}

export interface TransactionResponse {
  id: string;
  portfolio_id: string;
  instrument_id: string | null;
  symbol?: string | null;
  name?: string | null;
  type: string;
  quantity: string | null;
  price: string | null;
  fees: string;
  split_ratio: number | null;
  related_portfolio_id: string | null;
  cash_amount: string | null;
  executed_at: string;
  created_at: string;
  realized_gain?: string | null;
}

export interface TransactionListResponse {
  items: TransactionResponse[];
  total_count: number;
  page: number;
  page_size: number;
}

export interface HoldingResponse {
  id: string;
  instrument_id: string;
  symbol?: string | null;
  name?: string | null;
  quantity: string;
  average_cost: string;
}

export interface HoldingListResponse {
  items: HoldingResponse[];
}

export interface HoldingSummaryResponse {
  instrument_id: string;
  symbol?: string | null;
  name?: string | null;
  sector?: string | null;
  asset_type?: string | null;
  quantity: string;
  average_buy_price: string;
  current_price: string | null;
  market_value: string | null;
  unrealized_gain: string | null;
  allocation_pct: string | null;
  daily_gain: string | null;
}

export interface SectorAllocationItem {
  sector: string;
  market_value: string;
  allocation_pct: string;
}

export interface PortfolioSummaryResponse {
  portfolio_id: string;
  total_investment: string;
  current_value: string;
  profit_loss: string;
  profit_loss_pct: string;
  realized_gain: string;
  unrealized_gain: string;
  dividend_income: string;
  daily_gain: string;
  cash_balance?: string;
  total_portfolio_value?: string;
  holdings: HoldingSummaryResponse[];
  holdings_missing_price: string[];
  sector_allocation?: SectorAllocationItem[];
}

export interface HoldingAllocationItem {
  instrument_id: string;
  symbol: string;
  name: string;
  sector: string;
  market_value: string;
  allocation_pct: string;
  quantity: string;
}

export interface PortfolioAllocationResponse {
  portfolio_id: string;
  total_value: string;
  cash_balance: string;
  cash_allocation_pct: string;
  holdings: HoldingAllocationItem[];
  sectors: SectorAllocationItem[];
  top_holdings_concentration_pct: string;
  top_sector_concentration_pct: string;
  number_of_sectors: number;
  number_of_holdings: number;
}

export interface PerformancePoint {
  date: string;
  portfolio_value: string;
  invested_capital: string;
  profit_loss: string;
}

export interface PortfolioPerformanceResponse {
  portfolio_id: string;
  total_invested: string;
  current_value: string;
  cash_balance: string;
  total_portfolio_value: string;
  total_profit_loss: string;
  total_return_pct: string;
  daily_gain: string;
  daily_return_pct: string;
  history: PerformancePoint[];
}

export interface RiskMetricsSummary {
  sharpe_ratio: number | null;
  beta: number | null;
  alpha_pct?: number | null;
  treynor_ratio?: number | null;
  volatility_pct: number | null;
  max_drawdown_pct: number | null;
  var_95_pct: number | null;
  cvar_95_pct: number | null;
  parametric_var_95_pct?: number | null;
  var_95_monetary?: number | null;
  cvar_95_monetary?: number | null;
  parametric_var_95_monetary?: number | null;
}

export interface AssetRiskContribution {
  symbol: string;
  weight_pct: number;
  market_value: string;
  quantity: string;
}

export interface PortfolioRiskResponse {
  portfolio_id: string;
  status: "ready" | "insufficient_data" | "empty";
  confidence_level: number;
  historical_var_95_pct: number | null;
  parametric_var_95_pct: number | null;
  historical_cvar_95_pct: number | null;
  portfolio_volatility_pct: number | null;
  daily_volatility_pct?: number | null;
  annualized_volatility_pct?: number | null;
  historical_var_95_monetary: string | null;
  parametric_var_95_monetary: string | null;
  historical_cvar_95_monetary: string | null;
  hhi_index?: number | null;
  hhi_status?: "diversified" | "moderately_concentrated" | "highly_concentrated" | null;
  max_drawdown_pct?: number | null;
  correlation_matrix?: Record<string, Record<string, number>> | null;
  total_portfolio_value: string;
  base_currency: string;
  assets: AssetRiskContribution[];
  message?: string | null;
}

export interface PortfolioAnalyticsResponse {
  portfolio_id: string;
  status: "ready" | "partial" | "unavailable" | "empty";
  health_score: number | null;
  diversification_score: number | null;
  risk_score: number | null;
  risk_profile: string | null;
  risk_metrics: RiskMetricsSummary;
  message?: string | null;
}

export interface RebalancingTarget {
  symbol: string;
  current_weight_pct: number;
  suggested_weight_pct: number;
  weight_delta_pct: number;
}

export interface RecommendationItem {
  type: string;
  reason: string;
  risk_impact: string;
  expected_improvement: string;
  confidence: number;
  affected_assets: string[];
}

export interface PortfolioRecommendationResponse {
  portfolio_id: string;
  status: "ready" | "unavailable" | "empty";
  overall_verdict: "buy" | "sell" | "hold" | "rebalance" | null;
  user_risk_profile?: string | null;
  recommendations: RecommendationItem[];
  suggested_rebalancing: RebalancingTarget[];
  message?: string | null;
}

export interface CreatePortfolioPayload {
  name: string;
  base_currency: string;
  is_paper: boolean;
}

export interface UpdatePortfolioPayload {
  name?: string;
  base_currency?: string;
}

export interface AddTransactionPayload {
  type: string;
  executed_at: string;
  instrument_id?: string;
  quantity?: string;
  price?: string;
  fees?: string;
  split_ratio?: number;
  related_portfolio_id?: string;
  cash_amount?: string;
}

export interface ListTransactionsParams {
  page?: number;
  pageSize?: number;
  instrumentId?: string;
  types?: string[];
  executedAfter?: string;
  executedBefore?: string;
}

export const portfolioApi = {
  createPortfolio: (payload: CreatePortfolioPayload) =>
    authorizedRequest<PortfolioResponse>("/api/v1/portfolios", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  listPortfolios: (params: { isPaper?: boolean; page?: number; pageSize?: number } = {}) =>
    authorizedRequest<PortfolioListResponse>(
      `/api/v1/portfolios${buildQueryString({
        is_paper: params.isPaper !== undefined ? String(params.isPaper) : undefined,
        page: params.page,
        page_size: params.pageSize,
      })}`
    ),

  getPortfolio: (portfolioId: string) =>
    authorizedRequest<PortfolioResponse>(`/api/v1/portfolios/${portfolioId}`),

  updatePortfolio: (portfolioId: string, payload: UpdatePortfolioPayload) =>
    authorizedRequest<PortfolioResponse>(`/api/v1/portfolios/${portfolioId}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),

  deletePortfolio: (portfolioId: string) =>
    authorizedRequest<undefined>(`/api/v1/portfolios/${portfolioId}`, { method: "DELETE" }),

  addTransaction: (portfolioId: string, payload: AddTransactionPayload) =>
    authorizedRequest<TransactionResponse>(`/api/v1/portfolios/${portfolioId}/transactions`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  listTransactions: (portfolioId: string, params: ListTransactionsParams = {}) =>
    authorizedRequest<TransactionListResponse>(
      `/api/v1/portfolios/${portfolioId}/transactions${buildQueryString({
        page: params.page,
        page_size: params.pageSize,
        instrument_id: params.instrumentId,
        type: params.types,
        executed_after: params.executedAfter,
        executed_before: params.executedBefore,
      })}`
    ),

  getHoldings: (portfolioId: string) =>
    authorizedRequest<HoldingListResponse>(`/api/v1/portfolios/${portfolioId}/holdings`),

  getSummary: (portfolioId: string) =>
    authorizedRequest<PortfolioSummaryResponse>(`/api/v1/portfolios/${portfolioId}/summary`),

  getAllocation: (portfolioId: string) =>
    authorizedRequest<PortfolioAllocationResponse>(`/api/v1/portfolios/${portfolioId}/allocation`),

  getPerformance: (portfolioId: string) =>
    authorizedRequest<PortfolioPerformanceResponse>(`/api/v1/portfolios/${portfolioId}/performance`),

  getAnalytics: (portfolioId: string) =>
    authorizedRequest<PortfolioAnalyticsResponse>(`/api/v1/portfolios/${portfolioId}/analytics`),

  getRisk: (portfolioId: string) =>
    authorizedRequest<PortfolioRiskResponse>(`/api/v1/portfolios/${portfolioId}/risk`),

  getRecommendations: (portfolioId: string) =>
    authorizedRequest<PortfolioRecommendationResponse>(
      `/api/v1/portfolios/${portfolioId}/recommendations`
    ),
};
