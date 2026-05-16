from datetime import datetime
from typing import Optional

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, TimestampMixin

class MetricRegistry(Base, TimestampMixin):
    """Registry das métricas institucionais."""
    __tablename__ = "metric_registry"
    __table_args__ = {"schema": "quant", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    metric_name: Mapped[str] = mapped_column(String(100), index=True, unique=True)
    definition: Mapped[str] = mapped_column(String(500))
    threshold_good: Mapped[Optional[float]] = mapped_column(Float)
    threshold_alert: Mapped[Optional[float]] = mapped_column(Float)
    threshold_bad: Mapped[Optional[float]] = mapped_column(Float)
    threshold_blocking: Mapped[Optional[float]] = mapped_column(Float)
    owner_role: Mapped[str] = mapped_column(String(50))

class Setup(Base, TimestampMixin):
    """Modelo base de um Setup Operacional."""
    __tablename__ = "setups"
    __table_args__ = {"schema": "quant", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    setup_code: Mapped[str] = mapped_column(String(50), index=True, unique=True)
    nome: Mapped[str] = mapped_column(String(100))
    tipo: Mapped[str] = mapped_column(String(50)) # TREND, MEAN_REVERSION, ALFA
    objetivo: Mapped[str] = mapped_column(String(500))
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)

class SetupVersion(Base, TimestampMixin):
    """Versões mutáveis de uma lógica sob Setup Base."""
    __tablename__ = "setup_versions"
    __table_args__ = {"schema": "quant", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    setup_id: Mapped[int] = mapped_column(ForeignKey("quant.setups.id", ondelete="CASCADE"), index=True)
    version: Mapped[str] = mapped_column(String(20), index=True)
    status: Mapped[str] = mapped_column(String(30)) # LAB, PROD, OFF, MAINTENANCE
    execution_mode: Mapped[str] = mapped_column(String(30))
    default_interval: Mapped[str] = mapped_column(String(20))
    min_score_to_enter: Mapped[Optional[float]] = mapped_column(Float)
    min_liquidity_required: Mapped[Optional[float]] = mapped_column(Float)
    rules_json: Mapped[Optional[dict]] = mapped_column(JSON)
    weights_json: Mapped[Optional[dict]] = mapped_column(JSON)
    veto_rules_json: Mapped[Optional[dict]] = mapped_column(JSON)
    
    # Setup Governance Fields
    owner: Mapped[Optional[str]] = mapped_column(String(100))
    baseline: Mapped[Optional[str]] = mapped_column(String(100))
    lineage: Mapped[Optional[str]] = mapped_column(String(200))
    hypothetical_edge: Mapped[Optional[str]] = mapped_column(String(1000))
    product_linked: Mapped[Optional[str]] = mapped_column(String(100))
    capital_target: Mapped[Optional[float]] = mapped_column(Float)
    
    entry_logic: Mapped[Optional[str]] = mapped_column(String(1000))
    exit_logic: Mapped[Optional[str]] = mapped_column(String(1000))
    maintenance_logic: Mapped[Optional[str]] = mapped_column(String(1000))
    sizing_policy: Mapped[Optional[str]] = mapped_column(String(1000))
    risk_policy: Mapped[Optional[str]] = mapped_column(String(1000))
    
    target_regimes: Mapped[Optional[str]] = mapped_column(String(500))
    forbidden_regimes: Mapped[Optional[str]] = mapped_column(String(500))
    identified_risks: Mapped[Optional[str]] = mapped_column(String(1000))
    known_flaws: Mapped[Optional[str]] = mapped_column(String(1000))
    
    libraries_used_json: Mapped[Optional[dict]] = mapped_column(JSON)
    library_integration_map: Mapped[Optional[dict]] = mapped_column(JSON)
    parameters_origin: Mapped[Optional[dict]] = mapped_column(JSON)
    execution_order: Mapped[Optional[str]] = mapped_column(String(200))
    
    evidence_associated: Mapped[Optional[str]] = mapped_column(String(1000))
    compliance_check_status: Mapped[Optional[str]] = mapped_column(String(50), default="draft")

class SetupRadarBinding(Base, TimestampMixin):
    """Vincula setups aos radares de dados."""
    __tablename__ = "setup_radar_bindings"
    __table_args__ = {"schema": "quant", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    setup_version_id: Mapped[int] = mapped_column(ForeignKey("quant.setup_versions.id", ondelete="CASCADE"), index=True)
    radar_version_id: Mapped[str] = mapped_column(String(100))
    peso: Mapped[float] = mapped_column(Float, default=1.0)
    obrigatorio: Mapped[bool] = mapped_column(Boolean, default=True)
    veto_capable: Mapped[bool] = mapped_column(Boolean, default=False)

class ExecutionConfig(Base, TimestampMixin):
    """Configurações de Execução por setup_version."""
    __tablename__ = "execution_configs"
    __table_args__ = {"schema": "quant", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    setup_version_id: Mapped[int] = mapped_column(ForeignKey("quant.setup_versions.id", ondelete="CASCADE"), index=True)
    execution_interval: Mapped[str] = mapped_column(String(20))
    mode: Mapped[str] = mapped_column(String(50))
    active: Mapped[bool] = mapped_column(Boolean, default=True)

class SetupMetric(Base, TimestampMixin):
    """Métricas dinâmicas processadas para as versões de setup."""
    __tablename__ = "setup_metrics"
    __table_args__ = {"schema": "quant", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    setup_version_id: Mapped[int] = mapped_column(ForeignKey("quant.setup_versions.id", ondelete="CASCADE"), index=True)
    metric_name: Mapped[str] = mapped_column(String(100))
    metric_value: Mapped[float] = mapped_column(Float)
    metric_window: Mapped[str] = mapped_column(String(50))
    metric_status: Mapped[str] = mapped_column(String(30))
    source_run_id: Mapped[Optional[str]] = mapped_column(String(100))
    calculated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

class MetricContract(Base, TimestampMixin):
    """Contratos de tolerância por versão de setup."""
    __tablename__ = "metric_contracts"
    __table_args__ = {"schema": "quant", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    setup_version_id: Mapped[int] = mapped_column(ForeignKey("quant.setup_versions.id", ondelete="CASCADE"), index=True)
    metric_name: Mapped[str] = mapped_column(String(100))
    minimum_required: Mapped[Optional[float]] = mapped_column(Float)
    alert_threshold: Mapped[Optional[float]] = mapped_column(Float)
    blocking_threshold: Mapped[Optional[float]] = mapped_column(Float)
    contract_status: Mapped[str] = mapped_column(String(30))

class EvolutionWave(Base, TimestampMixin):
    """Ondas de evolução (Bloco 7)."""
    __tablename__ = "evolution_waves"
    __table_args__ = {"schema": "quant", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    setup_version_id: Mapped[int] = mapped_column(ForeignKey("quant.setup_versions.id"), index=True)
    wave_number: Mapped[int] = mapped_column(Integer)
    goal: Mapped[set] = mapped_column(String(200)) # Baseline, Refinement, etc.
    status: Mapped[str] = mapped_column(String(30)) # RUNNING, COMPLETED, FAILED
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

class EvolutionVariant(Base, TimestampMixin):
    """Variações individuais testadas em uma onda (Bloco 7)."""
    __tablename__ = "evolution_variants"
    __table_args__ = {"schema": "quant", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    wave_id: Mapped[int] = mapped_column(ForeignKey("quant.evolution_waves.id"), index=True)
    variant_name: Mapped[str] = mapped_column(String(100))
    parameters_json: Mapped[dict] = mapped_column(JSON)
    # Metricas Obrigatorias (Dashboard)
    net_profit: Mapped[float] = mapped_column(Float, default=0.0)
    profit_per_trade: Mapped[float] = mapped_column(Float, default=0.0)
    proj_12m: Mapped[float] = mapped_column(Float, default=0.0)
    consistency_oos: Mapped[float] = mapped_column(Float, default=0.0)
    winrate: Mapped[float] = mapped_column(Float, default=0.0)
    profit_factor: Mapped[float] = mapped_column(Float, default=0.0)
    max_drawdown: Mapped[float] = mapped_column(Float, default=0.0)
    sharpe: Mapped[float] = mapped_column(Float, default=0.0)
    expectancy: Mapped[float] = mapped_column(Float, default=0.0)
    robustness: Mapped[float] = mapped_column(Float, default=0.0)
    
    is_shortlisted: Mapped[bool] = mapped_column(Boolean, default=False)
    is_promoted: Mapped[bool] = mapped_column(Boolean, default=False)
    rejection_reason: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

class AIRequestLog(Base, TimestampMixin):
    """Log de auditoria IA institucional e inquebrável (Bloco 6)."""
    __tablename__ = "ai_request_logs"
    __table_args__ = {"schema": "ai", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ai_request_id: Mapped[Optional[str]] = mapped_column(String(100), index=True)
    provider: Mapped[str] = mapped_column(String(50))
    modelo: Mapped[str] = mapped_column(String(50))
    fase: Mapped[Optional[str]] = mapped_column(String(50))
    
    evolution_wave_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True) # Avoid foreign key strict locking for now
    job_id: Mapped[Optional[str]] = mapped_column(String(100), index=True)
    setup_id: Mapped[Optional[str]] = mapped_column(String(100), index=True)
    variant_id: Mapped[Optional[str]] = mapped_column(String(100))
    asset: Mapped[Optional[str]] = mapped_column(String(50))
    
    correlation_id: Mapped[Optional[str]] = mapped_column(String(100), index=True)
    payload_hash: Mapped[Optional[str]] = mapped_column(String(100))
    
    # Token Tracking
    token_count_in: Mapped[Optional[int]] = mapped_column(Integer, default=0)
    token_count_out: Mapped[Optional[int]] = mapped_column(Integer, default=0)
    token_count_total: Mapped[Optional[int]] = mapped_column(Integer, default=0)
    
    # Payload & Analytics Content
    prompt_summary: Mapped[Optional[str]] = mapped_column(String(1000))
    response_json: Mapped[Optional[dict]] = mapped_column(JSON)
    proposed_hypothesis: Mapped[Optional[str]] = mapped_column(String(1000))
    risk_flags_json: Mapped[Optional[dict]] = mapped_column(JSON)
    
    # Strict Auditing Expansion
    layer: Mapped[Optional[str]] = mapped_column(String(100))
    resumo_do_payload: Mapped[Optional[str]] = mapped_column(String(2000))
    resumo_da_analise_feita: Mapped[Optional[str]] = mapped_column(String(2000))
    risco_apontado: Mapped[Optional[str]] = mapped_column(String(1000))
    criterio_de_descarte: Mapped[Optional[str]] = mapped_column(String(1000))
    
    # Fallback & Health
    fallback_occurred: Mapped[bool] = mapped_column(Boolean, default=False)
    fallback_reason: Mapped[Optional[str]] = mapped_column(String(500))
    
    # Timing Tracking
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    duration_ms: Mapped[Optional[int]] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(50), default="INIT")

class SetupTypeRegistry(Base, TimestampMixin):
    """Cadastro de Registry Institucional de Setup Types."""
    __tablename__ = "setup_types_registry"
    __table_args__ = {"schema": "quant", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    type_name: Mapped[str] = mapped_column(String(100), unique=True)
    product: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(String(500))
    required_libraries: Mapped[Optional[dict]] = mapped_column(JSON)
    required_metrics: Mapped[Optional[dict]] = mapped_column(JSON)

    trade_type: Mapped[Optional[str]] = mapped_column(String(50), default="Swing")
    exchange: Mapped[Optional[str]] = mapped_column(String(50), default="B3")
    initial_capital: Mapped[Optional[float]] = mapped_column(Float, default=15000.0)
    sub_parameters: Mapped[Optional[dict]] = mapped_column(JSON)

class EvolutionHypothesis(Base, TimestampMixin):
    """Auditoria rigorosa de cada Hipótese gerada pelo LLM."""
    __tablename__ = "evolution_hypotheses"
    __table_args__ = {"schema": "quant", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    variant_id: Mapped[Optional[int]] = mapped_column(ForeignKey("quant.evolution_variants.id"), nullable=True)
    original_hypothesis: Mapped[str] = mapped_column(String(2000))
    proposed_mutation: Mapped[str] = mapped_column(String(2000))
    mutation_reason: Mapped[str] = mapped_column(String(2000))
    delta_result_json: Mapped[Optional[dict]] = mapped_column(JSON)

class EvolutionMutation(Base, TimestampMixin):
    __tablename__ = "evolution_mutations"
    __table_args__ = {"schema": "quant", "extend_existing": True}
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hypothesis_id: Mapped[Optional[int]] = mapped_column(ForeignKey("quant.evolution_hypotheses.id"))
    field_mutated: Mapped[str] = mapped_column(String(100))
    value_before: Mapped[Optional[str]] = mapped_column(String(500))
    value_after: Mapped[Optional[str]] = mapped_column(String(500))
    rationale: Mapped[str] = mapped_column(String(1000))

class EvolutionVariantReview(Base, TimestampMixin):
    __tablename__ = "evolution_variant_reviews"
    __table_args__ = {"schema": "quant", "extend_existing": True}
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    variant_id: Mapped[Optional[int]] = mapped_column(ForeignKey("quant.evolution_variants.id"))
    review_notes: Mapped[str] = mapped_column(String(2000))
    reviewer_type: Mapped[str] = mapped_column(String(50), default="AI") # AI or HUMAN
    verdict: Mapped[str] = mapped_column(String(50))

class EvolutionMetricDelta(Base, TimestampMixin):
    __tablename__ = "evolution_metric_deltas"
    __table_args__ = {"schema": "quant", "extend_existing": True}
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    variant_id: Mapped[Optional[int]] = mapped_column(ForeignKey("quant.evolution_variants.id"))
    metric_name: Mapped[str] = mapped_column(String(100))
    baseline_value: Mapped[float] = mapped_column(Float)
    variant_value: Mapped[float] = mapped_column(Float)
    delta_pct: Mapped[float] = mapped_column(Float)

class EvolutionRejection(Base, TimestampMixin):
    __tablename__ = "evolution_rejections"
    __table_args__ = {"schema": "quant", "extend_existing": True}
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    variant_id: Mapped[Optional[int]] = mapped_column(ForeignKey("quant.evolution_variants.id"))
    rejection_stage: Mapped[str] = mapped_column(String(50)) # e.g. PHASE_3_LAB, PHASE_4_COMITEE
    rejection_reason: Mapped[str] = mapped_column(String(2000))
    hard_limit_breached: Mapped[Optional[str]] = mapped_column(String(100))

class EvolutionPromotion(Base, TimestampMixin):
    __tablename__ = "evolution_promotions"
    __table_args__ = {"schema": "quant", "extend_existing": True}
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    variant_id: Mapped[Optional[int]] = mapped_column(ForeignKey("quant.evolution_variants.id"))
    promoted_to_setup_id: Mapped[Optional[int]] = mapped_column(Integer)
    promotion_snapshot: Mapped[Optional[dict]] = mapped_column(JSON)
    promoted_by: Mapped[str] = mapped_column(String(100))

class MetricSnapshot(Base, TimestampMixin):
    """
    Fonte institucional de verdade para as métricas do dashboard e Indication Engine.
    Sem este registro, nenhuma promoção é operacional.
    """
    __tablename__ = "metric_snapshots"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    metric_snapshot_id: Mapped[str] = mapped_column(String(36), unique=True, index=True)
    setup_version_id: Mapped[str] = mapped_column(String(36), index=True) # Will map to setup_versions.version_id, keeping as String(36) for UUID
    product_id: Mapped[Optional[str]] = mapped_column(String(36), index=True)
    instrument_id: Mapped[Optional[int]] = mapped_column(Integer, index=True)
    promotion_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    
    evolution_run_id: Mapped[Optional[str]] = mapped_column(String(100))
    phase: Mapped[str] = mapped_column(String(50), index=True)
    timeframe: Mapped[str] = mapped_column(String(20))
    
    source_trade_count: Mapped[int] = mapped_column(Integer)
    source_trade_list_hash: Mapped[str] = mapped_column(String(128))
    source_market_data_hash: Mapped[str] = mapped_column(String(128))
    market_data_snapshot_id: Mapped[Optional[str]] = mapped_column(String(128))
    
    calculated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    metric_payload_json: Mapped[dict] = mapped_column(JSON)
    
    win_rate: Mapped[Optional[float]] = mapped_column(Float)
    gross_pnl: Mapped[Optional[float]] = mapped_column(Float)
    net_pnl: Mapped[Optional[float]] = mapped_column(Float)
    annual_net_pnl: Mapped[Optional[float]] = mapped_column(Float)
    
    gross_sharpe: Mapped[Optional[float]] = mapped_column(Float)
    net_sharpe: Mapped[Optional[float]] = mapped_column(Float)
    gross_sortino: Mapped[Optional[float]] = mapped_column(Float)
    net_sortino: Mapped[Optional[float]] = mapped_column(Float)
    profit_factor: Mapped[Optional[float]] = mapped_column(Float)
    max_drawdown: Mapped[Optional[float]] = mapped_column(Float)
    expectancy: Mapped[Optional[float]] = mapped_column(Float)
    trade_count: Mapped[Optional[int]] = mapped_column(Integer)
    
    total_cost: Mapped[Optional[float]] = mapped_column(Float)
    spread_impact: Mapped[Optional[float]] = mapped_column(Float)
    slippage_impact: Mapped[Optional[float]] = mapped_column(Float)
    
    oos_score: Mapped[Optional[float]] = mapped_column(Float)
    wfa_score: Mapped[Optional[float]] = mapped_column(Float)
    degradation_ratio: Mapped[Optional[float]] = mapped_column(Float)
    
    evidence_ref: Mapped[Optional[str]] = mapped_column(String(128))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    version: Mapped[int] = mapped_column(Integer, default=1)
    source_of_truth: Mapped[str] = mapped_column(String(50), default="BACKTEST")
