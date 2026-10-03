import asyncio
import os
import pandas as pd
import yfinance as yf
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/investiq")

# Map docker service host if running in docker
if "investiq-postgres" in os.environ.get("HOSTNAME", "") or os.path.exists("/.dockerenv"):
    DATABASE_URL = DATABASE_URL.replace("localhost", "investiq-postgres")

BENCHMARKS = [
    {
        "symbol": "^NSEI",
        "name": "NIFTY 50",
        "exchange": "NSE",
        "asset_type": "index",
        "currency": "INR",
    },
    {
        "symbol": "^GSPC",
        "name": "S&P 500",
        "exchange": "INDEX",
        "asset_type": "index",
        "currency": "USD",
    }
]

async def insert_benchmark_instrument(conn, item: dict):
    result = await conn.execute(
        text("SELECT id FROM instruments WHERE symbol = :symbol"),
        {"symbol": item["symbol"]},
    )
    row = result.fetchone()
    if row:
        print(f"Found existing benchmark: {item['symbol']}")
        return row[0]

    result = await conn.execute(
        text("""
        INSERT INTO instruments (
            symbol,
            name,
            exchange,
            asset_type,
            currency,
            is_active
        )
        VALUES (
            :symbol,
            :name,
            :exchange,
            :asset_type,
            :currency,
            true
        )
        RETURNING id
        """),
        item,
    )
    new_id = result.fetchone()[0]
    print(f"Inserted benchmark instrument: {item['symbol']}")
    return new_id

async def insert_bars(conn, instrument_id, df):
    inserted = 0
    for _, row in df.iterrows():
        if pd.isna(row["Close"]):
            continue
        bar_time = row["Date"]
        if hasattr(bar_time, "to_pydatetime"):
            bar_time = bar_time.to_pydatetime()

        await conn.execute(
            text("""
            INSERT INTO ohlcv_bars (
                instrument_id,
                interval,
                source,
                bar_time,
                open,
                high,
                low,
                close,
                adjusted_close,
                volume
            )
            VALUES (
                :instrument_id,
                '1d',
                'yfinance',
                :bar_time,
                :open,
                :high,
                :low,
                :close,
                :adj_close,
                :volume
            )
            ON CONFLICT DO NOTHING
            """),
            {
                "instrument_id": instrument_id,
                "bar_time": bar_time,
                "open": float(row["Open"]),
                "high": float(row["High"]),
                "low": float(row["Low"]),
                "close": float(row["Close"]),
                "adj_close": float(row.get("Adj Close", row["Close"])),
                "volume": int(row["Volume"]) if not pd.isna(row["Volume"]) else 0,
            },
        )
        inserted += 1
    return inserted

async def ingest_benchmark(engine, item: dict):
    symbol = item["symbol"]
    print(f"Downloading real benchmark history for {symbol}...")
    df = yf.download(symbol, period="2y", interval="1d", progress=False)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    if df.empty:
        print(f"Error: No data returned from yfinance for {symbol}")
        return

    df = df.reset_index()
    async with engine.begin() as conn:
        inst_id = await insert_benchmark_instrument(conn, item)
        count = await insert_bars(conn, inst_id, df)
        print(f"Ingested {count} real bars for {symbol} (id: {inst_id})")

async def main():
    engine = create_async_engine(DATABASE_URL, echo=False)
    for b in BENCHMARKS:
        await ingest_benchmark(engine, b)
    await engine.dispose()
    print("Benchmark ingestion completed successfully.")

if __name__ == "__main__":
    asyncio.run(main())
