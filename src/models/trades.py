from datetime import datetime
from typing import Optional

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, TimestampMixin

class Position(Base, TimestampMixin):
    """
    Rastreia a posição aberta gerada por uma Decision.
    """
    __tablename__ = "positions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("market.instruments.id", ondelete="CASCADE"), index=True)
    setup_version_id: Mapped[int] = mapped_column(ForeignKey("quant.setup_versions.id"), nullable=True)
    origin_decision_id: Mapped[int] = mapped_column(ForeignKey("ops.decisions.id", ondelete="SET NULL"), nullable=True)
    
    opened_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    entry_price: Mapped[float] = mapped_column(Float)
    stop_price: Mapped[Optional[float]] = mapped_column(Float)
    target_json: Mapped[Optional[dict]] = mapped_column(JSON)
    
    current_state: Mapped[str] = mapped_column(String(50)) # e.g. "PROFIT", "DRAWDOWN"
    trade_status: Mapped[str] = mapped_column(String(50)) # ABERTO, EM_MONITORAMENTO, PARCIAL, ENCERRADO, CANCELADO, BLOQUEADO

class ClosedTrade(Base, TimestampMixin):
    """
    Status final consolidado após encerramento da Position.
    """
    __tablename__ = "closed_trades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    position_id: Mapped[int] = mapped_column(ForeignKey("positions.id", ondelete="CASCADE"), index=True, unique=True)
    
    closed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    exit_price: Mapped[float] = mapped_column(Float)
    pnl: Mapped[float] = mapped_column(Float)
    pnl_r: Mapped[Optional[float]] = mapped_column(Float)
    hold_time: Mapped[Optional[str]] = mapped_column(String(50))
    close_reason: Mapped[str] = mapped_column(String(100))

class ExecutionQuality(Base, TimestampMixin):
    """
    Métricas de slippage e notas sobre a execução no broker.
    """
    __tablename__ = "execution_quality"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    position_id: Mapped[int] = mapped_column(ForeignKey("positions.id", ondelete="CASCADE"), index=True, unique=True)
    
    execution_score: Mapped[Optional[float]] = mapped_column(Float)
    slippage_realized: Mapped[Optional[float]] = mapped_column(Float)
    execution_notes: Mapped[Optional[str]] = mapped_column(String(1000))
