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
