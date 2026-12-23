"""Stock Universe — comprehensive directory of US and Indian stock symbols.

Provides provider-backed symbol metadata, search matching, and exchange resolution
for scalable stock discovery and auto-persistence in INVEST IQ.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class StockDefinition:
    symbol: str
    name: str
    exchange: str
    currency: str
    asset_type: str = "equity"


# Curated universe covering major US and Indian equities
STOCK_UNIVERSE: tuple[StockDefinition, ...] = (
    # --- US Tech Giants & Leaders ---
    StockDefinition("AAPL", "Apple Inc.", "NASDAQ", "USD"),
    StockDefinition("MSFT", "Microsoft Corporation", "NASDAQ", "USD"),
    StockDefinition("NVDA", "NVIDIA Corporation", "NASDAQ", "USD"),
    StockDefinition("GOOGL", "Alphabet Inc. (Class A)", "NASDAQ", "USD"),
    StockDefinition("GOOG", "Alphabet Inc. (Class C)", "NASDAQ", "USD"),
    StockDefinition("AMZN", "Amazon.com Inc.", "NASDAQ", "USD"),
    StockDefinition("META", "Meta Platforms Inc.", "NASDAQ", "USD"),
    StockDefinition("TSLA", "Tesla Inc.", "NASDAQ", "USD"),
    StockDefinition("NFLX", "Netflix Inc.", "NASDAQ", "USD"),
    StockDefinition("ORCL", "Oracle Corporation", "NYSE", "USD"),
    StockDefinition("CRM", "Salesforce Inc.", "NYSE", "USD"),
    StockDefinition("ADBE", "Adobe Inc.", "NASDAQ", "USD"),
    StockDefinition("INTC", "Intel Corporation", "NASDAQ", "USD"),
    StockDefinition("AMD", "Advanced Micro Devices Inc.", "NASDAQ", "USD"),
    StockDefinition("PYPL", "PayPal Holdings Inc.", "NASDAQ", "USD"),
    StockDefinition("UBER", "Uber Technologies Inc.", "NYSE", "USD"),
    StockDefinition("SPOT", "Spotify Technology S.A.", "NYSE", "USD"),
    StockDefinition("SQ", "Block Inc.", "NYSE", "USD"),
    StockDefinition("SHOP", "Shopify Inc.", "NYSE", "USD"),
    StockDefinition("SNOW", "Snowflake Inc.", "NYSE", "USD"),
    StockDefinition("PLTR", "Palantir Technologies Inc.", "NYSE", "USD"),
    StockDefinition("COIN", "Coinbase Global Inc.", "NASDAQ", "USD"),
    StockDefinition("CRWD", "CrowdStrike Holdings Inc.", "NASDAQ", "USD"),
    StockDefinition("QCOM", "Qualcomm Inc.", "NASDAQ", "USD"),
    StockDefinition("AVGO", "Broadcom Inc.", "NASDAQ", "USD"),
    StockDefinition("CSCO", "Cisco Systems Inc.", "NASDAQ", "USD"),
    # --- US Finance & Banking ---
    StockDefinition("JPM", "JPMorgan Chase & Co.", "NYSE", "USD"),
    StockDefinition("BAC", "Bank of America Corp.", "NYSE", "USD"),
    StockDefinition("WFC", "Wells Fargo & Company", "NYSE", "USD"),
    StockDefinition("C", "Citigroup Inc.", "NYSE", "USD"),
    StockDefinition("GS", "Goldman Sachs Group Inc.", "NYSE", "USD"),
    StockDefinition("MS", "Morgan Stanley", "NYSE", "USD"),
    StockDefinition("V", "Visa Inc.", "NYSE", "USD"),
    StockDefinition("MA", "Mastercard Inc.", "NYSE", "USD"),
    # --- US Healthcare & Consumer ---
    StockDefinition("JNJ", "Johnson & Johnson", "NYSE", "USD"),
    StockDefinition("PFE", "Pfizer Inc.", "NYSE", "USD"),
    StockDefinition("UNH", "UnitedHealth Group Inc.", "NYSE", "USD"),
    StockDefinition("LLY", "Eli Lilly and Company", "NYSE", "USD"),
    StockDefinition("WMT", "Walmart Inc.", "NYSE", "USD"),
    StockDefinition("PG", "Procter & Gamble Co.", "NYSE", "USD"),
    StockDefinition("KO", "The Coca-Cola Company", "NYSE", "USD"),
    StockDefinition("PEP", "PepsiCo Inc.", "NASDAQ", "USD"),
    StockDefinition("COST", "Costco Wholesale Corp.", "NASDAQ", "USD"),
    StockDefinition("DIS", "The Walt Disney Company", "NYSE", "USD"),
    StockDefinition("NKE", "Nike Inc.", "NYSE", "USD"),
    StockDefinition("XOM", "Exxon Mobil Corp.", "NYSE", "USD"),
    StockDefinition("CVX", "Chevron Corporation", "NYSE", "USD"),
    StockDefinition("CAT", "Caterpillar Inc.", "NYSE", "USD"),
    StockDefinition("BA", "The Boeing Company", "NYSE", "USD"),
    StockDefinition("GE", "General Electric Company", "NYSE", "USD"),
    # --- Indian Stocks (NSE) ---
    StockDefinition("RELIANCE.NS", "Reliance Industries Limited", "NSE", "INR"),
    StockDefinition("TCS.NS", "Tata Consultancy Services Limited", "NSE", "INR"),
    StockDefinition("INFY.NS", "Infosys Limited", "NSE", "INR"),
    StockDefinition("HDFCBANK.NS", "HDFC Bank Limited", "NSE", "INR"),
    StockDefinition("ICICIBANK.NS", "ICICI Bank Limited", "NSE", "INR"),
    StockDefinition("SBIN.NS", "State Bank of India", "NSE", "INR"),
    StockDefinition("BHARTIARTL.NS", "Bharti Airtel Limited", "NSE", "INR"),
    StockDefinition("ITC.NS", "ITC Limited", "NSE", "INR"),
    StockDefinition("KOTAKBANK.NS", "Kotak Mahindra Bank Limited", "NSE", "INR"),
    StockDefinition("LT.NS", "Larsen & Toubro Limited", "NSE", "INR"),
    StockDefinition("HINDUNILVR.NS", "Hindustan Unilever Limited", "NSE", "INR"),
    StockDefinition("TATAMOTORS.NS", "Tata Motors Limited", "NSE", "INR"),
    StockDefinition("WIPRO.NS", "Wipro Limited", "NSE", "INR"),
    StockDefinition("MARUTI.NS", "Maruti Suzuki India Limited", "NSE", "INR"),
    StockDefinition("SUNPHARMA.NS", "Sun Pharmaceutical Industries Ltd.", "NSE", "INR"),
    StockDefinition("TITAN.NS", "Titan Company Limited", "NSE", "INR"),
    StockDefinition("BAJFINANCE.NS", "Bajaj Finance Limited", "NSE", "INR"),
    StockDefinition("AXISBANK.NS", "Axis Bank Limited", "NSE", "INR"),
    StockDefinition("HCLTECH.NS", "HCL Technologies Limited", "NSE", "INR"),
    StockDefinition("ASIANPAINT.NS", "Asian Paints Limited", "NSE", "INR"),
    StockDefinition("ULTRACEMCO.NS", "UltraTech Cement Limited", "NSE", "INR"),
    StockDefinition("NTPC.NS", "NTPC Limited", "NSE", "INR"),
    StockDefinition("POWERGRID.NS", "Power Grid Corporation of India", "NSE", "INR"),
    StockDefinition("TATASTEEL.NS", "Tata Steel Limited", "NSE", "INR"),
    StockDefinition("ONGC.NS", "Oil and Natural Gas Corporation", "NSE", "INR"),
    StockDefinition("M&M.NS", "Mahindra & Mahindra Limited", "NSE", "INR"),
    # --- Indian Stocks (BSE) ---
    StockDefinition("RELIANCE.BO", "Reliance Industries (BSE)", "BSE", "INR"),
    StockDefinition("TCS.BO", "Tata Consultancy Services (BSE)", "BSE", "INR"),
    StockDefinition("INFY.BO", "Infosys Limited (BSE)", "BSE", "INR"),
    StockDefinition("HDFCBANK.BO", "HDFC Bank Limited (BSE)", "BSE", "INR"),
    StockDefinition("ICICIBANK.BO", "ICICI Bank Limited (BSE)", "BSE", "INR"),
)

STOCK_INDEX: dict[str, StockDefinition] = {s.symbol.upper(): s for s in STOCK_UNIVERSE}


def lookup_stock(symbol: str) -> StockDefinition | None:
    """Find stock definition by exact symbol or suffix-normalized canonical symbol."""
    clean = symbol.strip().upper()
    if clean in STOCK_INDEX:
        return STOCK_INDEX[clean]

    # Suffix-normalization for Indian equities (e.g. RELIANCE -> RELIANCE.NS)
    if f"{clean}.NS" in STOCK_INDEX:
        return STOCK_INDEX[f"{clean}.NS"]
    if f"{clean}.BO" in STOCK_INDEX:
        return STOCK_INDEX[f"{clean}.BO"]

    # In case a suffixed query is stripped
    base = clean.split(".")[0]
    if base in STOCK_INDEX:
        return STOCK_INDEX[base]

    return None


def search_universe(query: str, limit: int = 20) -> list[StockDefinition]:
    """Search stock universe by symbol prefix/substring or company name."""
    clean_q = query.strip().upper()
    if not clean_q:
        return list(STOCK_UNIVERSE[:limit])

    matches: list[StockDefinition] = []
    # Priority 1: Exact symbol match
    if clean_q in STOCK_INDEX:
        matches.append(STOCK_INDEX[clean_q])

    # Priority 2: Symbol starts with query
    for stock in STOCK_UNIVERSE:
        if stock.symbol.startswith(clean_q) and stock not in matches:
            matches.append(stock)
            if len(matches) >= limit:
                return matches

    # Priority 3: Name or symbol substring match
    for stock in STOCK_UNIVERSE:
        if (clean_q in stock.symbol or clean_q.lower() in stock.name.lower()) and stock not in matches:
            matches.append(stock)
            if len(matches) >= limit:
                return matches

    return matches
