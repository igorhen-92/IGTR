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
    experiment_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    setup_version_id: Mapped[Optional[str]] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), index=True, nullable=True)
    product_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    instrument_id: Mapped[Optional[int]] = mapped_column(Integer, index=True, nullable=True)
    timeframe: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    priority: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(50), default="QUEUED")
    target_instance_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_instances.instance_id"), index=True)
    
    idempotency_key: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    correlation_id: Mapped[str] = mapped_column(String(128), index=True)
    causation_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)

    lease_owner: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    lease_expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    max_retries: Mapped[int] = mapped_column(Integer, default=3)
    
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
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

class SetupTrade(Base, Wave1Mixin):
    __tablename__ = "setup_trades"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    trade_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    product_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_products.product_id"), index=True)
    setup_type_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_types.type_id"), index=True)
    instance_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_instances.instance_id"), index=True)
    version_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), index=True)
    backtest_run_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_backtest_runs.run_id"), index=True)
    
    instrument_id: Mapped[int] = mapped_column(Integer, index=True)
    symbol: Mapped[str] = mapped_column(String(20), index=True)
    timeframe: Mapped[str] = mapped_column(String(10))
    
    signal_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    entry_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    entry_price: Mapped[float] = mapped_column(Float)
    
    exit_timestamp: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    exit_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    stop_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    target_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    exit_reason: Mapped[Optional[str]] = mapped_column(String(50), nullable=True) # STOP, TARGET, SIGNAL, TIME
    
    position_size: Mapped[float] = mapped_column(Float)
    capital_used: Mapped[float] = mapped_column(Float)
    
    gross_pnl: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    net_pnl: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    pnl_r: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    mfe: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    mae: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    holding_period: Mapped[Optional[int]] = mapped_column(Integer, nullable=True) # em candles
    
    slippage_assumed: Mapped[float] = mapped_column(Float, default=0.0)
    spread_assumed: Mapped[float] = mapped_column(Float, default=0.0)
    fees: Mapped[float] = mapped_column(Float, default=0.0)
    
    liquidity_filter_passed: Mapped[bool] = mapped_column(Boolean, default=True)
    regime_snapshot_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    
    data_window_start: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    data_window_end: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    source_data_hash: Mapped[str] = mapped_column(String(128))
    reproducibility_hash: Mapped[str] = mapped_column(String(128))

class SetupSearchPolicy(Base, Wave1Mixin):
    __tablename__ = "setup_search_policies"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    policy_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    instance_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_instances.instance_id"), index=True)
    
    mutation_budget: Mapped[int] = mapped_column(Integer, default=50)
    compute_budget: Mapped[int] = mapped_column(Integer, default=100)
    max_generations: Mapped[int] = mapped_column(Integer, default=10)
    exploration_rate: Mapped[float] = mapped_column(Float, default=0.2)
    stopping_criteria: Mapped[str] = mapped_column(String(200))

class SetupParameterBound(Base, Wave1Mixin):
    __tablename__ = "setup_parameter_bounds"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    bound_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    instance_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_instances.instance_id"), index=True)
    
    parameter_name: Mapped[str] = mapped_column(String(100), index=True)
    min_value: Mapped[float] = mapped_column(Float)
    max_value: Mapped[float] = mapped_column(Float)
    step_size: Mapped[float] = mapped_column(Float)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

class SetupExperiment(Base, Wave1Mixin):
    __tablename__ = "setup_experiments"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    experiment_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    parent_version_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), index=True)
    child_version_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True) # Will link to SetupVersion later
    policy_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_search_policies.policy_id"), index=True)
    
    hypothesis_rationale: Mapped[str] = mapped_column(String(2000))
    parameter_delta: Mapped[dict] = mapped_column(JSON)
    parameter_hash: Mapped[Optional[str]] = mapped_column(String(128), index=True, nullable=True)
    
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    result_status: Mapped[str] = mapped_column(String(50), default="RUNNING") # COMPLETED, REJECTED, OVERFIT_RISK
    evidence_ref: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)

class SetupLLMInferenceLog(Base, Wave1Mixin):
    __tablename__ = "setup_llm_inference_logs"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    llm_request_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    experiment_id: Mapped[Optional[str]] = mapped_column(ForeignKey("igtr.setup_experiments.experiment_id"), index=True, nullable=True)
    job_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    setup_version_id: Mapped[Optional[str]] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), index=True, nullable=True)
    
    model_name: Mapped[str] = mapped_column(String(100))
    prompt_version: Mapped[str] = mapped_column(String(50))
    system_prompt_hash: Mapped[str] = mapped_column(String(128))
    user_prompt_hash: Mapped[str] = mapped_column(String(128))
    payload_hash: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    
    token_input: Mapped[int] = mapped_column(Integer, default=0)
    token_output: Mapped[int] = mapped_column(Integer, default=0)
    estimated_cost: Mapped[float] = mapped_column(Float, default=0.0)
    latency_ms: Mapped[int] = mapped_column(Integer, default=0)
    
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    status: Mapped[str] = mapped_column(String(50), default="RUNNING") # COMPLETED, FAILED, HALLUCINATION_REJECTED
    failure_reason: Mapped[Optional[str]] = mapped_column(String(2000), nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    worker_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

class SystemHealthSnapshot(Base, Wave1Mixin):
    __tablename__ = "system_health_snapshots"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    snapshot_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    
    global_health_score: Mapped[str] = mapped_column(String(50), default="HEALTHY") # HEALTHY, DEGRADED, CRITICAL, FROZEN
    quant_health_score: Mapped[str] = mapped_column(String(50), default="HEALTHY")
    ai_health_score: Mapped[str] = mapped_column(String(50), default="HEALTHY")
    queue_health_score: Mapped[str] = mapped_column(String(50), default="HEALTHY")
    db_health_score: Mapped[str] = mapped_column(String(50), default="HEALTHY")
    
    vitals_jsonb: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True) # queue_depth, retry_rate, token_burn_rate, etc.
    
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

class SetupCircuitBreakerEvent(Base, Wave1Mixin):
    __tablename__ = "setup_circuit_breaker_events"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    event_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    breaker_name: Mapped[str] = mapped_column(String(100), index=True) # AI_HALLUCINATION_BREAKER, QUEUE_SATURATION_BREAKER, etc.
    
    status: Mapped[str] = mapped_column(String(50)) # TRIPPED, RECOVERED, IGNORED
    threshold_value: Mapped[str] = mapped_column(String(100))
    current_value: Mapped[str] = mapped_column(String(100))
    
    tripped_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    recovered_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    metadata_jsonb: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
