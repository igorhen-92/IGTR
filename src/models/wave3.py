from datetime import datetime
from typing import Optional
from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column
from src.models.base import Base
import uuid
import hashlib

def generate_uuid():
    return str(uuid.uuid4())

class ExecutionSignal(Base):
    """
    Sinal recebido de uma fonte externa (TradingView, Webhook, Manual).
    Este é o ponto de ENTRADA na camada de execução.
    """
    __tablename__ = "execution_signals"
    __table_args__ = {"schema": "igtr"}

    signal_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    
    # Linhagem (de onde veio)
    source: Mapped[str] = mapped_column(String(50), index=True)  # TRADINGVIEW, MANUAL, PAPER
    instrument_ticker: Mapped[str] = mapped_column(String(20), index=True)
    direction: Mapped[str] = mapped_column(String(10))  # BUY, SELL
    signal_type: Mapped[str] = mapped_column(String(20))  # ENTRY, EXIT, REVERSAL
    
    # Payload bruto recebido
    raw_payload: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Idempotência: hash do sinal para prevenir duplicatas
    signal_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    
    # Timestamps de cadeia
    signal_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True))  # Quando o sinal foi gerado na origem
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    
    # Status
    status: Mapped[str] = mapped_column(String(20), default="RECEIVED")  # RECEIVED, RISK_APPROVED, RISK_REJECTED, EXECUTED, STALE, DUPLICATE

class ExecutionOrder(Base):
    """
    Ordem gerada após aprovação do Risk Engine.
    """
    __tablename__ = "execution_orders"
    __table_args__ = {"schema": "igtr"}

    order_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    signal_id: Mapped[str] = mapped_column(ForeignKey("igtr.execution_signals.signal_id"), index=True)
    
    instrument_ticker: Mapped[str] = mapped_column(String(20), index=True)
    direction: Mapped[str] = mapped_column(String(10))  # BUY, SELL
    order_type: Mapped[str] = mapped_column(String(20))  # MARKET, LIMIT
    
    # Sizing governado pelo Risk Engine
    quantity: Mapped[float] = mapped_column(Float)
    intended_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # Broker interaction
    broker_order_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    broker_adapter: Mapped[str] = mapped_column(String(50))  # PAPER, TRADINGVIEW, B3_DMA
    
    # Status
    status: Mapped[str] = mapped_column(String(20), default="PENDING")  # PENDING, SUBMITTED, FILLED, PARTIAL, REJECTED, CANCELLED, TIMEOUT
    
    submitted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

class ExecutionFill(Base):
    """
    Resultado de execução real (ou paper) de uma ordem.
    """
    __tablename__ = "execution_fills"
    __table_args__ = {"schema": "igtr"}

    fill_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    order_id: Mapped[str] = mapped_column(ForeignKey("igtr.execution_orders.order_id"), index=True)
    
    fill_price: Mapped[float] = mapped_column(Float)
    fill_quantity: Mapped[float] = mapped_column(Float)
    
    # Forensics
    slippage_bps: Mapped[float] = mapped_column(Float, default=0.0)  # Basis points
    latency_ms: Mapped[float] = mapped_column(Float, default=0.0)  # Milissegundos entre submit e fill
    
    broker_fill_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    broker_timestamp: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    filled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

class RiskCheckLog(Base):
    """
    Registro forense de cada verificação do Risk Engine.
    """
    __tablename__ = "risk_check_logs"
    __table_args__ = {"schema": "igtr"}

    check_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    signal_id: Mapped[str] = mapped_column(ForeignKey("igtr.execution_signals.signal_id"), index=True)
    
    # Resultado
    verdict: Mapped[str] = mapped_column(String(20))  # APPROVED, REJECTED, KILL_SWITCH
    rejection_reason: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    
    # Checks individuais
    max_loss_trade_ok: Mapped[bool] = mapped_column(Boolean, default=True)
    max_loss_day_ok: Mapped[bool] = mapped_column(Boolean, default=True)
    correlated_exposure_ok: Mapped[bool] = mapped_column(Boolean, default=True)
    kill_switch_ok: Mapped[bool] = mapped_column(Boolean, default=True)
    stale_signal_ok: Mapped[bool] = mapped_column(Boolean, default=True)
    
    checked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
