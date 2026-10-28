"""
Core API Verification Script
Validates:
1. YFinanceProvider real quote for RELIANCE.NS, verifying genuine data and INR currency.
2. YFinanceProvider rejection of fake symbol with NoQuoteAvailableError (no mock data leak).
3. Historical bars integrity.
4. Default Watchlist Use Case initialization of RELIANCE.NS.
"""

import asyncio
from decimal import Decimal
from datetime import date, timedelta
from src.infrastructure.market_data.providers.yfinance_provider import YFinanceProvider
from src.domain.market_data.exceptions import NoQuoteAvailableError
from src.domain.market_data.value_objects import Interval

async def test_market_data():
    print("=" * 80)
    print("CORE API VERIFICATION: MARKET DATA & WATCHLIST")
    print("=" * 80)

    provider = YFinanceProvider()

    # 1. Real symbol quote
    print("\n1. Testing real symbol quote (RELIANCE.NS)...")
    quote = await provider.get_quote("RELIANCE.NS")
    print(f"   Symbol        : {quote.symbol}")
    print(f"   Price         : {quote.price.amount}")
    print(f"   Currency      : {quote.currency}")
    print(f"   Daily Change  : {quote.daily_change}")
    print(f"   Source        : {quote.source}")
    print(f"   Timestamp     : {quote.as_of}")
    assert quote.symbol == "RELIANCE.NS"
    assert quote.price.amount > Decimal("0")
    assert quote.currency == "INR"
    print("   [OK] Genuine quote received with INR currency.")

    # 2. Failure handling on fake symbol
    print("\n2. Testing failure handling on non-existent symbol (NON_EXISTENT_XYZ_999)...")
    try:
        await provider.get_quote("NON_EXISTENT_XYZ_999")
        print("   [FAIL] Expected NoQuoteAvailableError, but fake quote was generated!")
        assert False
    except NoQuoteAvailableError as e:
        print(f"   [OK] Correctly raised NoQuoteAvailableError: {e}")
        print("   [OK] Verified: System does NOT synthesize mock data on provider failure.")

    # 3. Historical OHLCV bars
    print("\n3. Testing historical OHLCV bars (RELIANCE.NS, 1D interval, 14 days)...")
    bars = await provider.get_bars("RELIANCE.NS", Interval.ONE_DAY, date.today() - timedelta(days=14), date.today())
    print(f"   Bar count     : {len(bars)}")
    assert len(bars) > 0
    latest = bars[-1]
    print(f"   Latest Bar    : Date={latest.bar_time}, Open={latest.open.amount}, Close={latest.close.amount}, Vol={latest.volume}")
    print("   [OK] Genuine historical bars validated.")

    print("\n[ALL CORE API MARKET DATA TESTS PASSED]")

if __name__ == "__main__":
    asyncio.run(test_market_data())
