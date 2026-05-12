from datetime import datetime
from typing import Optional
from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column
from src.models.base import Base
import uuid

def generate_uuid():
    return str(uuid.uuid4())

class TradingSession(Base):
    """
    Controle de sessão operacional (mercado aberto/fechado, holiday, cutoff).
    """
    __tablename__ = "trading_sessions"
    __table_args__ = {"schema": "igtr"}

    session_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    
    session_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    market: Mapped[str] = mapped_column(String(20), default="B3")  # B3, NYSE, etc.
    
    # Janela operacional
    market_open: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    market_close: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    entry_cutoff: Mapped[datetime] = mapped_column(DateTime(timezone=True))  # 30 min antes do close
    
    # Status
    status: Mapped[str] = mapped_column(String(20), default="SCHEDULED")  # SCHEDULED, OPEN, CUTOFF, CLOSED, HOLIDAY
    is_holiday: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Métricas da sessão
    signals_received: Mapped[int] = mapped_column(Integer, default=0)
    orders_executed: Mapped[int] = mapped_column(Integer, default=0)
    orders_rejected: Mapped[int] = mapped_column(Integer, default=0)
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

class CapitalAllocation(Base):
    """
    Buckets de capital por estratégia/regime com limites rígidos.
    """
    __tablename__ = "capital_allocations"
    __table_args__ = {"schema": "igtr"}

    allocation_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    
    bucket_name: Mapped[str] = mapped_column(String(50), unique=True, index=True)  # Ex: TREND_FOLLOWING, MEAN_REVERSION
    
    # Capital
    total_allocated: Mapped[float] = mapped_column(Float)  # Capital alocado neste bucket
    current_exposure: Mapped[float] = mapped_column(Float, default=0.0)  # Exposição ativa
    max_exposure_pct: Mapped[float] = mapped_column(Float, default=0.30)  # Limite de exposição (30%)
    
    # Heat Score
    heat_score: Mapped[float] = mapped_column(Float, default=0.0)  # current_exposure / total_allocated
    
    # Status
    status: Mapped[str] = mapped_column(String(20), default="ACTIVE")  # ACTIVE, FROZEN, EXHAUSTED
    
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

class ReconciliationLog(Base):
    """
    Registro forense de reconciliação Signal vs Fill, Paper vs Live.
    """
    __tablename__ = "reconciliation_logs"
    __table_args__ = {"schema": "igtr"}

    recon_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    
    recon_type: Mapped[str] = mapped_column(String(30), index=True)  # SIGNAL_VS_FILL, PAPER_VS_LIVE, POSITION_CHECK
    
    # Referências
    signal_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True, index=True)
    order_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    
    # Resultado
    status: Mapped[str] = mapped_column(String(20))  # MATCHED, DRIFT, GHOST_ORDER, ORPHAN_FILL, STALE_POSITION
    drift_pct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # % de desvio
    details: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    checked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

class OperationalIncident(Base):
    """
    Registry de anomalias e incidentes operacionais.
    """
    __tablename__ = "operational_incidents"
    __table_args__ = {"schema": "igtr"}

    incident_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    
    severity: Mapped[str] = mapped_column(String(10), index=True)  # LOW, MEDIUM, HIGH, CRITICAL
    category: Mapped[str] = mapped_column(String(30), index=True)  # EXECUTION, PNL, EXPOSURE, LATENCY, BROKER
    
    description: Mapped[str] = mapped_column(String(500))
    details: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Resolução
    status: Mapped[str] = mapped_column(String(20), default="OPEN")  # OPEN, ACKNOWLEDGED, RESOLVED, ESCALATED
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

class OperationalFreeze(Base):
    """
    Freeze Soberano Persistente.
    Sobrevive restart, multi-worker, cron restart.
    Governa Kill Switch, Operational Freeze, e bloqueios por setup/product.
    """
    __tablename__ = "operational_freezes"
    __table_args__ = {"schema": "igtr"}

    freeze_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)

    # Scope: GLOBAL, PRODUCT, SETUP, EXECUTION, EVOLUTION
    freeze_scope: Mapped[str] = mapped_column(String(30), index=True)
    freeze_reason: Mapped[str] = mapped_column(String(500))
    freeze_severity: Mapped[str] = mapped_column(String(10), default="CRITICAL")  # LOW, MEDIUM, HIGH, CRITICAL
    freeze_origin: Mapped[str] = mapped_column(String(30), default="SYSTEM")  # HUMAN, SYSTEM, ANOMALY, RECONCILIATION

    # Target (optional — para freezes de escopo PRODUCT/SETUP)
    target_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)

    # Lifecycle
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    freeze_expiration: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    manual_override: Mapped[bool] = mapped_column(Boolean, default=False)

    # Audit
    owner_id: Mapped[str] = mapped_column(String(100), default="system_auto")
    evidence_ref: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)

    # Deactivation
    deactivated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    deactivated_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
