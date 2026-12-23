"""SqlAlchemyInstrumentRepository — implements
src.domain.market_data.repositories.InstrumentRepository.

Enhanced with scalable provider-backed stock universe discovery and auto-persistence,
allowing any supported US or Indian stock to be discovered and tracked seamlessly.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.market_data.entities import AssetType, Instrument
from src.domain.market_data.value_objects import InstrumentId
from src.infrastructure.market_data.stock_universe import lookup_stock, search_universe
from src.infrastructure.persistence.postgres.portfolio_models import InstrumentModel
from src.infrastructure.persistence.postgres.repositories.market_data_mappers import (
    instrument_to_domain,
    instrument_to_model,
)


class SqlAlchemyInstrumentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, instrument: Instrument) -> None:
        existing = await self._session.get(InstrumentModel, instrument.id.value)
        model = instrument_to_model(instrument, existing=existing)
        if existing is None:
            self._session.add(model)
        await self._session.flush()

    async def get_by_id(self, instrument_id: InstrumentId) -> Instrument | None:
        model = await self._session.get(InstrumentModel, instrument_id.value)
        return instrument_to_domain(model) if model is not None else None

    async def get_by_symbol(self, symbol: str) -> Instrument | None:
        stmt = select(InstrumentModel).where(
            InstrumentModel.symbol == symbol, InstrumentModel.is_active.is_(True)
        )
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()
        if model is not None:
            return instrument_to_domain(model)

        # If not yet seeded in DB, check if it's a known stock in our universe
        known = lookup_stock(symbol)
        if known is not None:
            return await self.get_or_create_by_symbol(symbol)

        return None

    async def get_or_create_by_symbol(
        self,
        symbol: str,
        name: str | None = None,
        exchange: str | None = None,
        currency: str | None = None,
        asset_type: AssetType = AssetType.EQUITY,
    ) -> Instrument:
        normalized = symbol.strip().upper()

        # Check if already present in DB
        stmt = select(InstrumentModel).where(
            InstrumentModel.symbol == normalized, InstrumentModel.is_active.is_(True)
        )
        result = await self._session.execute(stmt)
        existing_model = result.scalar_one_or_none()
        if existing_model is not None:
            return instrument_to_domain(existing_model)

        # Resolve metadata from universe or reasonable defaults
        known = lookup_stock(normalized)
        resolved_name = name or (known.name if known else f"{normalized} Stock")
        resolved_exchange = exchange or (
            known.exchange
            if known
            else ("NSE" if normalized.endswith(".NS") else ("BSE" if normalized.endswith(".BO") else "NASDAQ"))
        )
        resolved_currency = currency or (
            known.currency
            if known
            else ("INR" if normalized.endswith(".NS") or normalized.endswith(".BO") else "USD")
        )

        instrument = Instrument(
            id=InstrumentId(uuid.uuid4()),
            symbol=normalized,
            exchange=resolved_exchange,
            name=resolved_name,
            asset_type=asset_type,
            currency=resolved_currency,
            sector=None,
            industry=None,
            ipo_date=None,
            is_active=True,
            created_at=datetime.now(UTC),
        )
        await self.save(instrument)
        return instrument

    async def list_active(self) -> tuple[Instrument, ...]:
        stmt = (
            select(InstrumentModel)
            .where(InstrumentModel.is_active.is_(True))
            .order_by(InstrumentModel.symbol)
        )
        result = await self._session.execute(stmt)
        models = result.scalars().all()
        return tuple(instrument_to_domain(model) for model in models)

    async def search(self, query: str, limit: int = 20) -> tuple[Instrument, ...]:
        clean_q = query.strip()
        pattern = f"%{clean_q}%"
        stmt = (
            select(InstrumentModel)
            .where(
                InstrumentModel.is_active.is_(True),
                or_(
                    InstrumentModel.symbol.ilike(pattern),
                    InstrumentModel.name.ilike(pattern),
                ),
            )
            .order_by(InstrumentModel.symbol)
            .limit(limit)
        )
        result = await self._session.execute(stmt)
        models = result.scalars().all()
        db_instruments = [instrument_to_domain(model) for model in models]
        found_symbols = {inst.symbol for inst in db_instruments}

        # If we have space for more results, search stock universe directory
        if len(db_instruments) < limit:
            universe_matches = search_universe(clean_q, limit=limit)
            for stock_def in universe_matches:
                if stock_def.symbol not in found_symbols:
                    # Auto-persist newly discovered symbol so foreign keys work
                    new_inst = await self.get_or_create_by_symbol(stock_def.symbol)
                    db_instruments.append(new_inst)
                    found_symbols.add(stock_def.symbol)
                    if len(db_instruments) >= limit:
                        break

        return tuple(db_instruments[:limit])
