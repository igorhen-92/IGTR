from datetime import datetime
from typing import Optional, List
from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.models.base import Base
import uuid

def generate_uuid():
    return str(uuid.uuid4())

class MarketRegime(Base):
    __tablename__ = "market_regimes"
    __table_args__ = {"schema": "igtr"}

    regime_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("market.instruments.id"), index=True)
    
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    
    regime_type: Mapped[str] = mapped_column(String(50), index=True) # BULL, BEAR, RANGE, HIGH_VOL, LOW_VOL
    confidence: Mapped[float] = mapped_column(Float)
    volatility_bucket: Mapped[str] = mapped_column(String(20))
    trend_strength: Mapped[float] = mapped_column(Float)
    liquidity_score: Mapped[float] = mapped_column(Float)
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

class AIMetaMemory(Base):
    __tablename__ = "ai_meta_memory"
    __table_args__ = {"schema": "igtr"}

    memory_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    instance_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_instances.instance_id"), index=True)
    
    memory_type: Mapped[str] = mapped_column(String(50), index=True) # FAILED_HYPOTHESIS, FORBIDDEN_REGION, SUCCESS_PATTERN
    parameter_context: Mapped[dict] = mapped_column(JSON) # Os parâmetros que falharam
    failure_reason: Mapped[str] = mapped_column(String(255)) # ex: ROBUSTNESS_REJECTED
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

class SetupValidationMetrics(Base):
    __tablename__ = "setup_validation_metrics"
    __table_args__ = {"schema": "igtr"}

    validation_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    experiment_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_experiments.experiment_id"), index=True)
    
    validation_type: Mapped[str] = mapped_column(String(50)) # OOS, CROSS_REGIME, WFA, MONTE_CARLO
    
    # Nested metrics
    in_sample_sharpe: Mapped[float] = mapped_column(Float)
    out_of_sample_sharpe: Mapped[float] = mapped_column(Float)
    degradation_ratio: Mapped[float] = mapped_column(Float) # OOS_Sharpe / IS_Sharpe
    
    # [WAVE 2 P2] Temporal & WFA Metrics
    train_period_start: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    train_period_end: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    oos_period_start: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    oos_period_end: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    
    walk_id: Mapped[Optional[str]] = mapped_column(String(36), index=True)
    window_index: Mapped[Optional[int]] = mapped_column(Integer)
    
    temporal_score: Mapped[Optional[float]] = mapped_column(Float)
    stability_score: Mapped[Optional[float]] = mapped_column(Float)
    decay_classification: Mapped[Optional[str]] = mapped_column(String(20)) # STABLE, DECAYING, FRAGILE, COLLAPSED
    
    cross_regime_variance: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    quality_score: Mapped[float] = mapped_column(Float) # Nota institucional agregada
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
