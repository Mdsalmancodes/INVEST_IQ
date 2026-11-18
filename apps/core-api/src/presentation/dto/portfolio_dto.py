"""Pydantic request/response DTOs for portfolio endpoints.

Per Document 2 §5.3: presentation-layer concern, distinct from domain
entities/value objects. All monetary/quantity fields are serialized as
strings (not float) to avoid IEEE-754 precision loss over JSON — the client
is responsible for parsing them back into a decimal type, matching the
same Decimal-never-float discipline Document 3 §3.4 rule #2 requires
server-side.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from pydantic import BaseModel, Field, model_validator


class CreatePortfolioRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    base_currency: str = Field(default="USD", min_length=3, max_length=3)
    is_paper: bool = Field(default=True)


class UpdatePortfolioRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    base_currency: str | None = Field(default=None, min_length=3, max_length=3)


class PortfolioResponse(BaseModel):
    id: str
    user_id: str
    name: str
    base_currency: str
    is_paper: bool
    created_at: str
    updated_at: str


class PortfolioListResponse(BaseModel):
    items: list[PortfolioResponse]
    total_count: int
    page: int
    page_size: int


class AddTransactionRequest(BaseModel):
    type: str = Field(
        ...,
        description="buy|sell|dividend|split|transfer_in|transfer_out|deposit|withdrawal",
    )
    executed_at: str = Field(..., description="ISO-8601 datetime")
    instrument_id: str | None = Field(default=None)
    quantity: str | None = Field(default=None, description="Decimal string")
    price: str | None = Field(default=None, description="Decimal string")
    fees: str = Field(default="0", description="Decimal string")
    split_ratio: float | None = Field(default=None, gt=0)
    related_portfolio_id: str | None = Field(default=None)
    cash_amount: str | None = Field(default=None, description="Decimal string")

    @model_validator(mode="after")
    def validate_accounting_invariants(self) -> "AddTransactionRequest":
        def _parse_dec(raw: str | None, field_name: str) -> Decimal | None:
            if raw is None:
                return None
            try:
                val = Decimal(raw)
            except (InvalidOperation, TypeError, ValueError) as exc:
                raise ValueError(f"{field_name} must be a valid decimal number") from exc
            if not val.is_finite():
                raise ValueError(f"{field_name} must be finite")
            return val

        fees_val = _parse_dec(self.fees, "fees")
        if fees_val is not None and fees_val < Decimal("0"):
            raise ValueError("Fees cannot be negative")

        qty_val = _parse_dec(self.quantity, "quantity")
        price_val = _parse_dec(self.price, "price")
        cash_val = _parse_dec(self.cash_amount, "cash_amount")

        tx_type = self.type.lower().strip()
        if tx_type in {"buy", "sell"}:
            if qty_val is None or qty_val <= Decimal("0"):
                raise ValueError("Quantity must be greater than zero")
            if price_val is None or price_val <= Decimal("0"):
                raise ValueError("Price must be greater than zero")
        elif tx_type in {"transfer_in", "transfer_out"}:
            if qty_val is not None and qty_val <= Decimal("0"):
                raise ValueError("Transfer quantity must be greater than zero")
            if price_val is not None and price_val < Decimal("0"):
                raise ValueError("Transfer price cannot be negative")
        elif tx_type in {"deposit", "withdrawal"}:
            eff_cash = cash_val if cash_val is not None else price_val
            if eff_cash is None or eff_cash <= Decimal("0"):
                raise ValueError("Cash movement amount must be greater than zero")
        elif tx_type == "dividend":
            if price_val is not None and price_val < Decimal("0"):
                raise ValueError("Dividend amount cannot be negative")
            if qty_val is not None and qty_val < Decimal("0"):
                raise ValueError("Dividend quantity cannot be negative")

        return self


class CashMovementRequest(BaseModel):
    amount: str = Field(..., description="Decimal string for deposit or withdrawal amount")

    @model_validator(mode="after")
    def validate_positive_amount(self) -> "CashMovementRequest":
        try:
            val = Decimal(self.amount)
        except (InvalidOperation, TypeError, ValueError) as exc:
            raise ValueError("Amount must be a valid decimal number") from exc
        if not val.is_finite() or val <= Decimal("0"):
            raise ValueError("Amount must be greater than zero")
        return self


class TransactionResponse(BaseModel):
    id: str
    portfolio_id: str
    instrument_id: str | None = None
    symbol: str | None = None
    name: str | None = None
    type: str
    quantity: str | None = None
    price: str | None = None
    fees: str
    split_ratio: float | None = None
    related_portfolio_id: str | None = None
    cash_amount: str | None = None
    executed_at: str
    created_at: str
    realized_gain: str | None = None


class TransactionListResponse(BaseModel):
    items: list[TransactionResponse]
    total_count: int
    page: int
    page_size: int


class HoldingResponse(BaseModel):
    id: str
    instrument_id: str
    symbol: str | None = None
    name: str | None = None
    quantity: str
    average_cost: str


class HoldingListResponse(BaseModel):
    items: list[HoldingResponse]


class HoldingSummaryResponse(BaseModel):
    instrument_id: str
    symbol: str | None = None
    name: str | None = None
    sector: str | None = None
    asset_type: str | None = None
    quantity: str
    average_buy_price: str
    current_price: str | None
    market_value: str | None
    unrealized_gain: str | None
    allocation_pct: str | None
    daily_gain: str | None


class SectorAllocationResponse(BaseModel):
    sector: str
    market_value: str
    allocation_pct: str


class PortfolioSummaryResponse(BaseModel):
    portfolio_id: str
    total_investment: str
    current_value: str
    profit_loss: str
    profit_loss_pct: str
    realized_gain: str
    unrealized_gain: str
    dividend_income: str
    daily_gain: str
    cash_balance: str = "0.00"
    total_portfolio_value: str = "0.00"
    holdings: list[HoldingSummaryResponse]
    holdings_missing_price: list[str]
    sector_allocation: list[SectorAllocationResponse] = []


class HoldingAllocationItemResponse(BaseModel):
    instrument_id: str
    symbol: str
    name: str
    sector: str
    market_value: str
    allocation_pct: str
    quantity: str


class PortfolioAllocationResponse(BaseModel):
    portfolio_id: str
    total_value: str
    cash_balance: str
    cash_allocation_pct: str
    holdings: list[HoldingAllocationItemResponse]
    sectors: list[SectorAllocationResponse]
    top_holdings_concentration_pct: str
    top_sector_concentration_pct: str
    number_of_sectors: int
    number_of_holdings: int


class PerformancePointResponse(BaseModel):
    date: str
    portfolio_value: str
    invested_capital: str
    profit_loss: str


class PortfolioPerformanceResponse(BaseModel):
    portfolio_id: str
    total_invested: str
    current_value: str
    cash_balance: str
    total_portfolio_value: str
    total_profit_loss: str
    total_return_pct: str
    daily_gain: str
    daily_return_pct: str
    history: list[PerformancePointResponse] = []


class RiskMetricsSummaryResponse(BaseModel):
    sharpe_ratio: float | None = None
    beta: float | None = None
    alpha_pct: float | None = None
    treynor_ratio: float | None = None
    volatility_pct: float | None = None
    max_drawdown_pct: float | None = None
    var_95_pct: float | None = None
    cvar_95_pct: float | None = None
    parametric_var_95_pct: float | None = None
    var_95_monetary: float | None = None
    cvar_95_monetary: float | None = None
    parametric_var_95_monetary: float | None = None


class PortfolioAnalyticsResponse(BaseModel):
    portfolio_id: str
    status: str  # "ready" | "partial" | "unavailable" | "empty"
    health_score: float | None = None
    diversification_score: float | None = None
    risk_score: float | None = None
    risk_profile: str | None = None
    risk_metrics: RiskMetricsSummaryResponse = RiskMetricsSummaryResponse()
    message: str | None = None


class RebalancingTargetResponse(BaseModel):
    symbol: str
    current_weight_pct: float
    suggested_weight_pct: float
    weight_delta_pct: float


class RecommendationItemResponse(BaseModel):
    type: str
    reason: str
    risk_impact: str
    expected_improvement: str
    confidence: float
    affected_assets: list[str] = []


class PortfolioRecommendationResponse(BaseModel):
    portfolio_id: str
    status: str  # "ready" | "unavailable" | "empty"
    overall_verdict: str | None = None  # "buy" | "sell" | "hold" | "rebalance"
    user_risk_profile: str | None = None
    recommendations: list[RecommendationItemResponse] = []
    suggested_rebalancing: list[RebalancingTargetResponse] = []
    message: str | None = None


class AssetRiskContributionResponse(BaseModel):
    symbol: str
    weight_pct: float
    market_value: str
    quantity: str


class PortfolioRiskResponse(BaseModel):
    portfolio_id: str
    status: str  # "ready" | "insufficient_data" | "empty"
    confidence_level: float = 0.95
    historical_var_95_pct: float | None = None
    parametric_var_95_pct: float | None = None
    historical_cvar_95_pct: float | None = None
    daily_volatility_pct: float | None = None
    portfolio_volatility_pct: float | None = None  # Annualized volatility
    annualized_volatility_pct: float | None = None
    historical_var_95_monetary: str | None = None
    parametric_var_95_monetary: str | None = None
    historical_cvar_95_monetary: str | None = None
    hhi_index: float | None = None
    hhi_status: str | None = None  # "diversified" | "moderately_concentrated" | "highly_concentrated"
    max_drawdown_pct: float | None = None
    correlation_matrix: dict[str, dict[str, float]] | None = None
    total_portfolio_value: str = "0.00"
    base_currency: str = "INR"
    assets: list[AssetRiskContributionResponse] = []
    message: str | None = None


