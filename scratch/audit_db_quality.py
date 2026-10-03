import subprocess
import json

def run_psql(query):
    cmd = [
        "docker", "exec", "investiq-postgres",
        "psql", "-U", "postgres", "-d", "investiq", "-t", "-A", "-F", "|",
        "-c", query
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("SQL Error:", res.stderr)
        return []
    lines = [line.strip() for line in res.stdout.strip().split("\n") if line.strip()]
    return lines

print("=== 1. INSTRUMENTS IN DATABASE ===")
rows = run_psql("SELECT id, symbol, exchange, name, currency, is_active FROM instruments ORDER BY symbol;")
for r in rows:
    print(r)

print("\n=== 2. OHLCV BARS STATS PER INSTRUMENT ===")
sql_stats = """
SELECT 
    i.symbol,
    COUNT(b.bar_time) as total_bars,
    MIN(b.bar_time) as earliest,
    MAX(b.bar_time) as latest,
    COUNT(DISTINCT b.bar_time) as unique_bars
FROM instruments i
LEFT JOIN ohlcv_bars b ON b.instrument_id = i.id
GROUP BY i.symbol
ORDER BY i.symbol;
"""
rows = run_psql(sql_stats)
for r in rows:
    print(r)

print("\n=== 3. DATA INTEGRITY CHECKS (VIOLATIONS SHOULD BE ZERO) ===")
sql_integrity = """
SELECT 
    i.symbol,
    COUNT(*) FILTER (WHERE b.low > b.open) as low_gt_open,
    COUNT(*) FILTER (WHERE b.low > b.close) as low_gt_close,
    COUNT(*) FILTER (WHERE b.high < b.open) as high_lt_open,
    COUNT(*) FILTER (WHERE b.high < b.close) as high_lt_close,
    COUNT(*) FILTER (WHERE b.volume < 0) as negative_volume,
    COUNT(*) FILTER (WHERE b.open <= 0 OR b.high <= 0 OR b.low <= 0 OR b.close <= 0) as non_positive_price,
    COUNT(*) FILTER (WHERE b.high < b.low) as high_lt_low
FROM instruments i
JOIN ohlcv_bars b ON b.instrument_id = i.id
GROUP BY i.symbol;
"""
rows = run_psql(sql_integrity)
print("symbol|low_gt_open|low_gt_close|high_lt_open|high_lt_close|negative_volume|non_positive_price|high_lt_low")
for r in rows:
    print(r)

print("\n=== 4. CHECK DUPLICATE TIMESTAMPS ===")
sql_dupes = """
SELECT instrument_id, bar_time, interval, COUNT(*)
FROM ohlcv_bars
GROUP BY instrument_id, bar_time, interval
HAVING COUNT(*) > 1;
"""
rows = run_psql(sql_dupes)
print(f"Duplicate bars found: {len(rows)}")
for r in rows:
    print(r)

print("\n=== 5. CHECK CORPORATE ACTIONS ===")
sql_corp = """
SELECT i.symbol, c.action_type, c.ratio, c.cash_amount, c.ex_date
FROM corporate_actions c
JOIN instruments i ON i.id = c.instrument_id
ORDER BY c.ex_date DESC;
"""
rows = run_psql(sql_corp)
print(f"Corporate actions found: {len(rows)}")
for r in rows:
    print(r)

print("\n=== 6. CHECK REDIS CACHE KEYS ===")
cmd = ["docker", "exec", "investiq-redis", "redis-cli", "KEYS", "*"]
res = subprocess.run(cmd, capture_output=True, text=True)
print("Redis keys:\n", res.stdout.strip())
