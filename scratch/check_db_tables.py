import asyncio
from src.infrastructure.persistence.postgres.session import get_engine
from sqlalchemy import text

async def run():
    engine = get_engine()
    async with engine.connect() as conn:
        res = await conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name"))
        print("=== TABLES IN PUBLIC SCHEMA ===")
        for row in res.fetchall():
            print(row[0])

if __name__ == "__main__":
    asyncio.run(run())
