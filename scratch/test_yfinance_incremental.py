import yfinance as yf
from datetime import date

symbol = "RELIANCE.NS"
start = date(2026, 8, 14)
end = date(2026, 9, 26)

ticker = yf.Ticker(symbol)
df = ticker.history(start=start.isoformat(), end=end.isoformat(), interval="1d", auto_adjust=False)
print("Fetched rows:", len(df))
if not df.empty:
    print("First date:", df.index[0])
    print("Last date:", df.index[-1])
    print("Columns:", list(df.columns))
    print(df.tail(3))
