from datetime import datetime
from typing import Optional

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, TimestampMixin

class Decision(Base, TimestampMixin):
    __tablename__ = "decisions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    decision_run_id: Mapped[int] = mapped_column(ForeignKey("decision_runs.id", ondelete="CASCADE"), index=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("instruments.id", ondelete="CASCADE"), index=True)
    setup_version_id: Mapped[int] = mapped_column(ForeignKey("setup_versions.id"), nullable=True) # Linked directly if execution supports it
    
    score_final: Mapped[float] = mapped_column(Float)
    classificacao: Mapped[str] = mapped_column(String(50))
    confidence: Mapped[Optional[float]] = mapped_column(Float)
    action_type: Mapped[str] = mapped_column(String(50))
    
    trade_box_json: Mapped[Optional[dict]] = mapped_column(JSON)
    explanation_json: Mapped[Optional[dict]] = mapped_column(JSON)
    risk_summary_json: Mapped[Optional[dict]] = mapped_column(JSON)
    ranking_position: Mapped[Optional[int]] = mapped_column(Integer)

class RankingSnapshot(Base, TimestampMixin):
    __tablename__ = "ranking_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    decision_run_id: Mapped[int] = mapped_column(ForeignKey("decision_runs.id", ondelete="CASCADE"), index=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("instruments.id", ondelete="CASCADE"), index=True)
    
    ranking_type: Mapped[str] = mapped_column(String(50))
    ranking_position: Mapped[int] = mapped_column(Integer)
    score_final: Mapped[float] = mapped_column(Float)
    rank_change: Mapped[Optional[int]] = mapped_column(Integer)

class NonTradeRanking(Base, TimestampMixin):
    __tablename__ = "non_trade_rankings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    decision_run_id: Mapped[int] = mapped_column(ForeignKey("decision_runs.id", ondelete="CASCADE"), index=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("instruments.id", ondelete="CASCADE"), index=True)
    
    non_trade_reason: Mapped[str] = mapped_column(String(500))
    severity_score: Mapped[float] = mapped_column(Float)

class AssetState(Base, TimestampMixin):
    __tablename__ = "asset_states"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("instruments.id", ondelete="CASCADE"), index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    
    state: Mapped[str] = mapped_column(String(50))
    source: Mapped[str] = mapped_column(String(50))

class ReportSnapshot(Base, TimestampMixin):
    __tablename__ = "report_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    decision_run_id: Mapped[int] = mapped_column(ForeignKey("decision_runs.id", ondelete="CASCADE"), index=True)
    report_type: Mapped[str] = mapped_column(String(50))
    channel: Mapped[str] = mapped_column(String(50))
    rendered_payload: Mapped[dict] = mapped_column(JSON)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    delivery_status: Mapped[str] = mapped_column(String(50))

class TelegramDelivery(Base, TimestampMixin):
    __tablename__ = "telegram_deliveries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    decision_run_id: Mapped[int] = mapped_column(ForeignKey("decision_runs.id", ondelete="CASCADE"), index=True)
    report_snapshot_id: Mapped[int] = mapped_column(ForeignKey("report_snapshots.id", ondelete="CASCADE"), index=True)
    
    request_payload: Mapped[Optional[dict]] = mapped_column(JSON)
    response_payload: Mapped[Optional[dict]] = mapped_column(JSON)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    final_status: Mapped[str] = mapped_column(String(50))
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

class TestRun(Base, TimestampMixin):
    __tablename__ = "test_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    suite_name: Mapped[str] = mapped_column(String(100))
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    run_status: Mapped[str] = mapped_column(String(50))
    environment: Mapped[str] = mapped_column(String(50))
    version_reference: Mapped[Optional[str]] = mapped_column(String(100))

class ValidationReport(Base, TimestampMixin):
    __tablename__ = "validation_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    report_type: Mapped[str] = mapped_column(String(100))
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    environment: Mapped[str] = mapped_column(String(50))
    version_reference: Mapped[Optional[str]] = mapped_column(String(100))
    summary_status: Mapped[str] = mapped_column(String(50))
    report_payload: Mapped[dict] = mapped_column(JSON)
