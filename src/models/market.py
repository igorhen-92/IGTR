from typing import List, Optional

from sqlalchemy import Boolean, ForeignKey, String, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin


class Market(Base, TimestampMixin):
    """
    Market entity (e.g., B3, NASDAQ).
    """
    __tablename__ = "markets"
    __table_args__ = {"schema": "market", "extend_existing": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    code: Mapped[str] = mapped_column(String(10), unique=True, index=True) # e.g., 'BVMF'
    timezone: Mapped[str] = mapped_column(String(50), default="America/Sao_Paulo")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    instruments: Mapped[List["Instrument"]] = relationship(back_populates="market")

class Instrument(Base, TimestampMixin):
    """
    Tradeable asset (e.g., PETR4, WIN$).
    """
    __tablename__ = "instruments"
    __table_args__ = {"schema": "market", "extend_existing": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    name: Mapped[Optional[str]] = mapped_column(String(100))
    asset_class: Mapped[str] = mapped_column(String(20), index=True) # STOCKS, FUTURES, etc.
    
    # Metadados de Instrumento (Rule 1)
    sector: Mapped[Optional[str]] = mapped_column(String(50), index=True)
    industry: Mapped[Optional[str]] = mapped_column(String(50), index=True)
    index_weight: Mapped[Optional[float]] = mapped_column(Numeric(10, 4), default=0.0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    market_id: Mapped[int] = mapped_column(ForeignKey("market.markets.id"), index=True)

    market: Mapped["Market"] = relationship(back_populates="instruments")
    universes: Mapped[List["UniverseInstrument"]] = relationship(back_populates="instrument")

class Universe(Base, TimestampMixin):
    """
    Group of instruments for specific scanning/scanning logic.
    """
    __tablename__ = "universes"
    __table_args__ = {"schema": "market", "extend_existing": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    description: Mapped[Optional[str]] = mapped_column(String(255))

    instruments: Mapped[List["UniverseInstrument"]] = relationship(back_populates="universe")

class UniverseInstrument(Base, TimestampMixin):
    """
    Association table between Universe and Instrument.
    """
    __tablename__ = "universe_instruments"
    __table_args__ = {"schema": "market", "extend_existing": True}

    universe_id: Mapped[int] = mapped_column(ForeignKey("market.universes.id"), primary_key=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("market.instruments.id"), primary_key=True)

    universe: Mapped["Universe"] = relationship(back_populates="instruments")
    instrument: Mapped["Instrument"] = relationship(back_populates="universes")
