from datetime import datetime

from sqlalchemy import BigInteger, Integer, DateTime, ForeignKey, Index, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, GovernanceMixin, TimestampMixin


class MarketBar(Base, TimestampMixin, GovernanceMixin):
    """
    Historical and Intraday candles (OHLCV).
    Designed for future TimescaleDB hypertable conversion.
    """
    __tablename__ = "market_bars"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("market.instruments.id"), index=True)
    time: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    timeframe: Mapped[str] = mapped_column(String(10), index=True) # 1m, 15m, 1h, D

    open: Mapped[float] = mapped_column(Numeric(18, 8))
    high: Mapped[float] = mapped_column(Numeric(18, 8))
    low: Mapped[float] = mapped_column(Numeric(18, 8))
    close: Mapped[float] = mapped_column(Numeric(18, 8))
    volume: Mapped[float] = mapped_column(Numeric(18, 8))

    # Source tracking
    source: Mapped[str] = mapped_column(String(20), index=True) # yfinance, cedro, etc.

    __table_args__ = (
        # Logical partitioning index for performance and Timescale readiness
        Index("ix_market_bars_instr_time_tf", "instrument_id", "time", "timeframe", unique=True),
        {"schema": "market", "extend_existing": True}
    )
