import uuid
from datetime import datetime
from typing import Optional, Dict, Any

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Enum, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID

from src.models.base import Base, TimestampMixin
from src.core.state_machine import SetupState, AIVerdict

class Wave1Mixin(TimestampMixin):
    """
    Mixin for Wave 1 Sovereign Models forcing Soft-Delete and Owner.
    """
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    owner_id: Mapped[str] = mapped_column(String(100), default="system_auto")
    version: Mapped[int] = mapped_column(Integer, default=1)

def generate_uuid():
    return str(uuid.uuid4())

class SetupProduct(Base, Wave1Mixin):
    __tablename__ = "setup_products"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    product_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    ticker_base: Mapped[str] = mapped_column(String(50), index=True, unique=True)
    currency: Mapped[str] = mapped_column(String(10), default="BRL")

class SetupType(Base, Wave1Mixin):
    __tablename__ = "setup_types"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    type_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    product_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_products.product_id"), index=True)
    logical_name: Mapped[str] = mapped_column(String(100), unique=True)

class SetupInstance(Base, Wave1Mixin):
    __tablename__ = "setup_instances"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    instance_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    type_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_types.type_id"), index=True)
    capital_allocation: Mapped[float] = mapped_column(Float, default=0.0)
    max_drawdown_limit: Mapped[float] = mapped_column(Float, default=0.0)

class SetupVersion(Base, Wave1Mixin):
    __tablename__ = "setup_versions"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    version_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    instance_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_instances.instance_id"), index=True)
    status: Mapped[SetupState] = mapped_column(Enum(SetupState), default=SetupState.CREATED)
    parameters_jsonb: Mapped[dict] = mapped_column(JSON)
    parent_version_id: Mapped[Optional[str]] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), nullable=True)

class SetupLineage(Base, Wave1Mixin):
    __tablename__ = "setup_lineage"
    __table_args__ = (
        CheckConstraint("parent_version_id != child_version_id", name="check_no_circular_lineage"),
        {"schema": "igtr", "extend_existing": True}
    )

    lineage_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    parent_version_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), index=True)
    child_version_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), index=True)
    generation_depth: Mapped[int] = mapped_column(Integer, default=1)
    mutation_reason: Mapped[str] = mapped_column(String(200))
    evidence_ref: Mapped[Optional[str]] = mapped_column(String(36), index=True) # Will point to evidence_id

class SetupPolicy(Base, Wave1Mixin):
    __tablename__ = "setup_policies"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    policy_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    instance_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_instances.instance_id"), index=True)
    allowed_regimes_jsonb: Mapped[dict] = mapped_column(JSON)
    min_liquidity: Mapped[float] = mapped_column(Float, default=0.0)

class SetupStateTransition(Base, Wave1Mixin):
    __tablename__ = "setup_state_transitions"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    transition_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    version_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), index=True)
    old_state: Mapped[SetupState] = mapped_column(Enum(SetupState))
    new_state: Mapped[SetupState] = mapped_column(Enum(SetupState))
    reason: Mapped[str] = mapped_column(String(500))
    evidence_ref: Mapped[Optional[str]] = mapped_column(String(36))

class SetupAIAudit(Base, Wave1Mixin):
    __tablename__ = "setup_ai_audits"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    audit_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    version_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), index=True)
    prompt_version: Mapped[str] = mapped_column(String(100))
    model_version: Mapped[str] = mapped_column(String(100))
    payload_hash: Mapped[str] = mapped_column(String(128))
    verdict: Mapped[AIVerdict] = mapped_column(Enum(AIVerdict))
    confidence: Mapped[float] = mapped_column(Float)
    rationale: Mapped[str] = mapped_column(String(1000))

class SetupEvidenceRegistry(Base, Wave1Mixin):
    __tablename__ = "setup_evidence_registry"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    evidence_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    version_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), index=True)
    markdown_content: Mapped[str] = mapped_column(String)
    ipfs_hash: Mapped[Optional[str]] = mapped_column(String(128), unique=True, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="CREATED")

class SetupBacktestRun(Base, Wave1Mixin):
    __tablename__ = "setup_backtest_runs"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    run_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    version_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), index=True)
    slippage_model: Mapped[str] = mapped_column(String(100))
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    seed: Mapped[str] = mapped_column(String(100))
    reproducibility_hash: Mapped[str] = mapped_column(String(128))

class SetupMetricSnapshot(Base, Wave1Mixin):
    __tablename__ = "setup_metric_snapshots"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    snapshot_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    run_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_backtest_runs.run_id"), index=True)
    metric_name: Mapped[str] = mapped_column(String(100))
    metric_value: Mapped[float] = mapped_column(Float)
    source_of_truth_hash: Mapped[str] = mapped_column(String(128))

class SetupRegimeSnapshot(Base, Wave1Mixin):
    __tablename__ = "setup_regime_snapshots"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    regime_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    product_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_products.product_id"), index=True)
    volatility_regime: Mapped[str] = mapped_column(String(100))
    trend_regime: Mapped[str] = mapped_column(String(100))
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True))

class SetupPromotion(Base, Wave1Mixin):
    __tablename__ = "setup_promotions"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    promotion_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    version_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), index=True)
    promoted_by: Mapped[str] = mapped_column(String(100))
    evidence_ref: Mapped[str] = mapped_column(ForeignKey("igtr.setup_evidence_registry.evidence_id"), index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True))

class SetupFreezeEvent(Base, Wave1Mixin):
    __tablename__ = "setup_freeze_events"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    freeze_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    version_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), index=True)
    trigger_metric: Mapped[str] = mapped_column(String(100))
    trigger_value: Mapped[str] = mapped_column(String(100))

class SetupRollbackEvent(Base, Wave1Mixin):
    __tablename__ = "setup_rollback_events"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    rollback_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    reverted_version_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), index=True)
    target_version_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), index=True)
    evidence_ref: Mapped[str] = mapped_column(ForeignKey("igtr.setup_evidence_registry.evidence_id"), index=True)
    reason: Mapped[str] = mapped_column(String(500))

class SetupMutationJob(Base, Wave1Mixin):
    __tablename__ = "setup_mutation_jobs"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    job_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    status: Mapped[str] = mapped_column(String(50), default="QUEUED")
    target_instance_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_instances.instance_id"), index=True)
    idempotency_key: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    correlation_id: Mapped[str] = mapped_column(String(128), index=True)
    
    locked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    locked_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    last_error: Mapped[Optional[str]] = mapped_column(String(2000), nullable=True)
    dead_letter_reason: Mapped[Optional[str]] = mapped_column(String(2000), nullable=True)

class SetupEventLog(Base, Wave1Mixin):
    __tablename__ = "setup_event_logs"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    event_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    correlation_id: Mapped[str] = mapped_column(String(128), index=True)
    event_type: Mapped[str] = mapped_column(String(100), index=True)
    payload_jsonb: Mapped[dict] = mapped_column(JSON)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

class SkillRegistry(Base, Wave1Mixin):
    __tablename__ = "skill_registry"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    skill_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    version: Mapped[str] = mapped_column(String(50))
    origin_path: Mapped[str] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(50)) # e.g. APPROVED_FOR_IGTR, DEPRECATED, BLOCKED
    allowed_scope: Mapped[str] = mapped_column(String(1000))
    prohibited_scope: Mapped[str] = mapped_column(String(1000))
    risks: Mapped[str] = mapped_column(String(1000))
    last_audit: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

class AgentRegistry(Base, Wave1Mixin):
    __tablename__ = "agent_registry"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    agent_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    mandate: Mapped[str] = mapped_column(String(1000))
    status: Mapped[str] = mapped_column(String(50)) # e.g. ACTIVE, DEACTIVATED
    permissions: Mapped[str] = mapped_column(String(1000))
    limits: Mapped[str] = mapped_column(String(1000))
