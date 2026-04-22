from datetime import datetime
from typing import Optional

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Float,
)
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, GovernanceMixin, TimestampMixin


class PipelineRun(Base, TimestampMixin):
    __tablename__ = "pipeline_runs"
    __table_args__ = {"schema": "ops", "extend_existing": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    pipeline_name: Mapped[str] = mapped_column(String(50), index=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), index=True) 

    records_processed: Mapped[int] = mapped_column(Integer, default=0)
    errors: Mapped[Optional[str]] = mapped_column(String(2000))
    correlation_id: Mapped[str] = mapped_column(String(100), index=True)


class DecisionRun(Base, TimestampMixin):
    __tablename__ = "decision_runs"
    __table_args__ = {"schema": "ops", "extend_existing": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    setup_version_id: Mapped[Optional[int]] = mapped_column(ForeignKey("quant.setup_versions.id"), nullable=True)
    execution_interval: Mapped[Optional[str]] = mapped_column(String(20))
    execution_mode: Mapped[Optional[str]] = mapped_column(String(30))
    universe_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True) # If 'universes' table existed
    system_state: Mapped[Optional[str]] = mapped_column(String(50))
    run_status: Mapped[str] = mapped_column(String(50))
    correlation_id: Mapped[Optional[str]] = mapped_column(String(100))


class IngestRun(Base, TimestampMixin):
    __tablename__ = "ingest_runs"
    __table_args__ = {"schema": "ops", "extend_existing": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    provider_id: Mapped[str] = mapped_column(String(50))
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), index=True)
    
    rows_ingested: Mapped[int] = mapped_column(Integer, default=0)
    errors_count: Mapped[int] = mapped_column(Integer, default=0)
    provider_priority: Mapped[Optional[dict]] = mapped_column(JSON)
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON)


class TaskRun(Base, TimestampMixin):
    __tablename__ = "task_runs"
    __table_args__ = {"schema": "ops", "extend_existing": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    pipeline_run_id: Mapped[int] = mapped_column(ForeignKey("ops.pipeline_runs.id", ondelete="CASCADE"), index=True)
    task_name: Mapped[str] = mapped_column(String(100), index=True)
    status: Mapped[str] = mapped_column(String(20), index=True)
    error_message: Mapped[Optional[str]] = mapped_column(String(1000))
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON)

class SignalResult(Base, TimestampMixin):
    __tablename__ = "signal_results"
    __table_args__ = {"schema": "ops", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("market.instruments.id"), index=True)
    pipeline_run_id: Mapped[int] = mapped_column(ForeignKey("ops.pipeline_runs.id", ondelete="CASCADE"), index=True)
    correlation_id: Mapped[str] = mapped_column(String(100), index=True)

    signal_name: Mapped[str] = mapped_column(String(50), index=True)
    value: Mapped[float] = mapped_column(Numeric(10, 4))
    condition_met: Mapped[bool] = mapped_column(Boolean, default=False)
    explanation: Mapped[Optional[str]] = mapped_column(String(500))
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON)

class ScoreResult(Base, TimestampMixin):
    __tablename__ = "score_results"
    __table_args__ = {"schema": "ops", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("market.instruments.id"), index=True)
    pipeline_run_id: Mapped[int] = mapped_column(ForeignKey("ops.pipeline_runs.id", ondelete="CASCADE"), index=True)
    correlation_id: Mapped[str] = mapped_column(String(100), index=True)

    total_score: Mapped[float] = mapped_column(Numeric(10, 4))
    breakdown_json: Mapped[dict] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(20))

class AdvisoryResult(Base, TimestampMixin):
    __tablename__ = "advisory_results"
    __table_args__ = {"schema": "ops", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("market.instruments.id"), index=True)
    pipeline_run_id: Mapped[int] = mapped_column(ForeignKey("ops.pipeline_runs.id", ondelete="CASCADE"), index=True)
    correlation_id: Mapped[str] = mapped_column(String(100), index=True)

    advice_text: Mapped[str] = mapped_column(String(500))
    is_consistent: Mapped[bool] = mapped_column(Boolean, default=True)
    observations: Mapped[Optional[str]] = mapped_column(String(500))

class ProviderLog(Base, TimestampMixin):
    __tablename__ = "provider_logs"
    __table_args__ = {"schema": "ops", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ingest_run_id: Mapped[int] = mapped_column(ForeignKey("ops.ingest_runs.id", ondelete="CASCADE"), index=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("market.instruments.id"), index=True)
    
    provider_id: Mapped[str] = mapped_column(String(50), index=True)
    source_type: Mapped[str] = mapped_column(String(20), default="FREE")
    success: Mapped[bool] = mapped_column(Boolean, default=True)
    is_fallback: Mapped[bool] = mapped_column(Boolean, default=False)
    
    requested_interval: Mapped[Optional[str]] = mapped_column(String(20))
    returned_interval: Mapped[Optional[str]] = mapped_column(String(20))
    rows_count: Mapped[int] = mapped_column(Integer, default=0)
    latency_ms: Mapped[Optional[int]] = mapped_column(Integer)
    error_message: Mapped[Optional[str]] = mapped_column(String(1000))
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON)

class QuoteSnapshot(Base, TimestampMixin, GovernanceMixin):
    __tablename__ = "quote_snapshots"
    __table_args__ = {"schema": "ops", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("market.instruments.id"), index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    
    bid: Mapped[Optional[float]] = mapped_column(Numeric(18, 8))
    ask: Mapped[Optional[float]] = mapped_column(Numeric(18, 8))
    last_price: Mapped[Optional[float]] = mapped_column(Numeric(18, 8))
    volume_24h: Mapped[Optional[float]] = mapped_column(Numeric(18, 8))


class PipelineExecutionLock(Base, TimestampMixin):
    """
    Previne execução múltipla do pipeline no mesmo dia (Idempotência Operacional).
    """
    __tablename__ = "pipeline_execution_locks"
    __table_args__ = {"schema": "ops", "extend_existing": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    execution_date: Mapped[str] = mapped_column(String(10), unique=True, index=True) # YYYY-MM-DD
    status: Mapped[str] = mapped_column(String(20)) # RUNNING, SUCCESS, FAILED
    machine_id: Mapped[Optional[str]] = mapped_column(String(100))
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    correlation_id: Mapped[Optional[str]] = mapped_column(String(100))

class OrderIntent(Base, TimestampMixin):
    """
    Registro formal da Intenção Primária enviada ao BrokerAdapter (SHADOW a FULL_AUTO).
    """
    __tablename__ = "order_intents"
    __table_args__ = {"schema": "ops", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    decision_id: Mapped[str] = mapped_column(String(100), index=True)
    asset: Mapped[str] = mapped_column(String(20), index=True)
    side: Mapped[str] = mapped_column(String(10)) # BUY, SELL
    quantity: Mapped[int] = mapped_column(Integer)
    price: Mapped[Optional[float]] = mapped_column(Numeric(18, 8))
    stop_price: Mapped[Optional[float]] = mapped_column(Numeric(18, 8))
    target_price: Mapped[Optional[float]] = mapped_column(Numeric(18, 8))
    execution_mode: Mapped[str] = mapped_column(String(20)) # SHADOW, FULL_AUTO
    adapter_receipt: Mapped[Optional[str]] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(20), default="SUBMITTED")

class ExecutionRealityVsSignal(Base, TimestampMixin):
    """Triangulação D+1 tracking execution reality vs ALFA signals."""
    __tablename__ = "execution_reality_vs_signal"
    __table_args__ = {"schema": "ops", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    decision_id: Mapped[str] = mapped_column(String(100), index=True)
    setup_id: Mapped[str] = mapped_column(String(100))
    target_asset: Mapped[str] = mapped_column(String(50))
    signal_entry_price: Mapped[float] = mapped_column(Float)
    real_entry_price: Mapped[Optional[float]] = mapped_column(Float)
    slippage_bps: Mapped[Optional[float]] = mapped_column(Float)
    execution_gap_reason: Mapped[Optional[str]] = mapped_column(String(500))
    is_missed: Mapped[bool] = mapped_column(Boolean, default=False)

class ExecutionRealityVsSignal(Base, TimestampMixin):
    """Triangulação D+1 tracking execution reality vs ALFA signals."""
    __tablename__ = "execution_reality_vs_signal"
    __table_args__ = {"schema": "ops", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    decision_id: Mapped[str] = mapped_column(String(100), index=True)
    setup_id: Mapped[str] = mapped_column(String(100))
    target_asset: Mapped[str] = mapped_column(String(50))
    signal_entry_price: Mapped[float] = mapped_column(Float)
    real_entry_price: Mapped[Optional[float]] = mapped_column(Float)
    slippage_bps: Mapped[Optional[float]] = mapped_column(Float)
    execution_gap_reason: Mapped[Optional[str]] = mapped_column(String(500))
    is_missed: Mapped[bool] = mapped_column(Boolean, default=False)
