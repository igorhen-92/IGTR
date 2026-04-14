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
)
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, GovernanceMixin, TimestampMixin


class PipelineRun(Base, TimestampMixin):
    """
    Rethink: Pipeline execution audit.
    """
    __tablename__ = "pipeline_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    pipeline_name: Mapped[str] = mapped_column(String(50), index=True)
    status: Mapped[str] = mapped_column(String(20), index=True) # running, success, fail
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    config_snapshot: Mapped[Optional[dict]] = mapped_column(JSON)
    error_log: Mapped[Optional[str]] = mapped_column(String(1000))
    correlation_id: Mapped[str] = mapped_column(String(100), index=True)

class TaskRun(Base, TimestampMixin):
    """
    Sub-task (e.g. individual ticker or step) execution audit.
    """
    __tablename__ = "task_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    pipeline_run_id: Mapped[int] = mapped_column(ForeignKey("pipeline_runs.id", ondelete="CASCADE"), index=True)
    task_name: Mapped[str] = mapped_column(String(100), index=True)
    status: Mapped[str] = mapped_column(String(20), index=True)
    error_message: Mapped[Optional[str]] = mapped_column(String(1000))
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON)

class DecisionRun(Base, TimestampMixin, GovernanceMixin):
    """
    Strategy execution / logic run audit.
    """
    __tablename__ = "decision_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    setup_id: Mapped[str] = mapped_column(String(50), index=True)
    status: Mapped[str] = mapped_column(String(20), index=True)

    # Quantitative summary
    rank_count: Mapped[int] = mapped_column(Integer, default=0)
    decision_count: Mapped[int] = mapped_column(Integer, default=0)

class SignalResult(Base, TimestampMixin):
    """
    Individual signal output (deterministic logic).
    Linked to a specific pipeline execution.
    """
    __tablename__ = "signal_results"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("instruments.id"), index=True)
    pipeline_run_id: Mapped[int] = mapped_column(ForeignKey("pipeline_runs.id", ondelete="CASCADE"), index=True)
    correlation_id: Mapped[str] = mapped_column(String(100), index=True)

    signal_name: Mapped[str] = mapped_column(String(50), index=True)
    value: Mapped[float] = mapped_column(Numeric(10, 4))
    condition_met: Mapped[bool] = mapped_column(Boolean, default=False)
    explanation: Mapped[Optional[str]] = mapped_column(String(500))
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON)

class ScoreResult(Base, TimestampMixin):
    """
    Agregated score for an instrument in a specific run.
    Contains the weighted breakdown of signals.
    """
    __tablename__ = "score_results"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("instruments.id"), index=True)
    pipeline_run_id: Mapped[int] = mapped_column(ForeignKey("pipeline_runs.id", ondelete="CASCADE"), index=True)
    correlation_id: Mapped[str] = mapped_column(String(100), index=True)

    total_score: Mapped[float] = mapped_column(Numeric(10, 4))
    breakdown_json: Mapped[dict] = mapped_column(JSON) # e.g. {"trend": 0.4, "momentum": 0.3}
    status: Mapped[str] = mapped_column(String(20)) # e.g. calculated, filtered

class AdvisoryResult(Base, TimestampMixin):
    """
    Qualitative advice based on score results.
    """
    __tablename__ = "advisory_results"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("instruments.id"), index=True)
    pipeline_run_id: Mapped[int] = mapped_column(ForeignKey("pipeline_runs.id", ondelete="CASCADE"), index=True)
    correlation_id: Mapped[str] = mapped_column(String(100), index=True)

    advice_text: Mapped[str] = mapped_column(String(500))
    is_consistent: Mapped[bool] = mapped_column(Boolean, default=True)
    observations: Mapped[Optional[str]] = mapped_column(String(500))

class IngestRun(Base, TimestampMixin):
    """
    Tracking Global Ingestion Sessions (Rule 7).
    """
    __tablename__ = "ingest_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    status: Mapped[str] = mapped_column(String(20), index=True) # running, success, partial, fail
    
    provider_priority: Mapped[Optional[dict]] = mapped_column(JSON) # Rule 3
    
    total_instruments_requested: Mapped[int] = mapped_column(Integer, default=0)
    total_instruments_captured: Mapped[int] = mapped_column(Integer, default=0)
    
    # Audit Window (Rule 4/7)
    requested_start_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    requested_end_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

class ProviderLog(Base, TimestampMixin):
    """
    Auditability per instrument per provider (Rule 7 & 8).
    """
    __tablename__ = "provider_logs"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    ingest_run_id: Mapped[int] = mapped_column(ForeignKey("ingest_runs.id", ondelete="CASCADE"), index=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("instruments.id"), index=True)
    
    provider_id: Mapped[str] = mapped_column(String(50), index=True)
    source_type: Mapped[str] = mapped_column(String(20), default="FREE") # Rule 6
    
    success: Mapped[bool] = mapped_column(Boolean, default=True)
    is_fallback: Mapped[bool] = mapped_column(Boolean, default=False) # Rule 8
    
    # Granular Audit (Rule 7)
    requested_interval: Mapped[Optional[str]] = mapped_column(String(20))
    returned_interval: Mapped[Optional[str]] = mapped_column(String(20))
    rows_count: Mapped[int] = mapped_column(Integer, default=0)
    
    latency_ms: Mapped[Optional[int]] = mapped_column(Integer)
    error_message: Mapped[Optional[str]] = mapped_column(String(1000))
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON)

class QuoteSnapshot(Base, TimestampMixin, GovernanceMixin):
    """
    Canonical Real-time / Snapshot data (Rule 6).
    """
    __tablename__ = "quote_snapshots"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("instruments.id"), index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    
    bid: Mapped[Optional[float]] = mapped_column(Numeric(18, 8))
    ask: Mapped[Optional[float]] = mapped_column(Numeric(18, 8))
    last_price: Mapped[Optional[float]] = mapped_column(Numeric(18, 8))
    volume_24h: Mapped[Optional[float]] = mapped_column(Numeric(18, 8))

class MarketContextSnapshot(Base, TimestampMixin, GovernanceMixin):
    """
    Macro/Index context snapshots (Rule 6).
    """
    __tablename__ = "market_context_snapshots"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    market_id: Mapped[int] = mapped_column(ForeignKey("markets.id"), index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    
    regime: Mapped[str] = mapped_column(String(20), index=True) # BULL, BEAR, etc.
    volatility_proxy: Mapped[float] = mapped_column(Numeric(10, 4))
    liquidity_proxy: Mapped[float] = mapped_column(Numeric(10, 4))

class SectorContext(Base, TimestampMixin, GovernanceMixin):
    """
    Group/Sector context snapshots (Rule 6).
    """
    __tablename__ = "sector_context"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    sector_name: Mapped[str] = mapped_column(String(50), index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    
    relative_strength: Mapped[float] = mapped_column(Numeric(10, 4))
    momentum_score: Mapped[float] = mapped_column(Numeric(10, 4))
