"""
IGTR Sovereign Contracts V1 — Normative Schemas.
Every operation in the IGTR pipeline MUST conform to these contracts.
No feature exists without a contract. No contract exists without a schema.
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from enum import Enum
from datetime import datetime


# ============================================================
# ENUMS
# ============================================================

class EvolutionPhase(str, Enum):
    EXPLORATION = "EXPLORATION"
    REFINEMENT = "REFINEMENT"
    ROBUSTNESS = "ROBUSTNESS"
    PROMOTION = "PROMOTION"

class GateType(str, Enum):
    DISCOVERY = "DISCOVERY"
    VALIDATION = "VALIDATION"
    PROMOTION = "PROMOTION"

class AITask(str, Enum):
    EXPLORE = "EXPLORE"
    REFINE = "REFINE"
    VALIDATE = "VALIDATE"
    DIAGNOSE = "DIAGNOSE"

class AIDecisionType(str, Enum):
    MUTATE = "MUTATE"
    DISCARD = "DISCARD"
    INVESTIGATE = "INVESTIGATE"
    PROMOTE_CANDIDATE = "PROMOTE_CANDIDATE"


# ============================================================
# CONTRACT 1: SETUP EVOLUTION
# ============================================================

class SetupEvolutionContract(BaseModel):
    """IGTR_SETUP_EVOLUTION_CONTRACT_V1"""
    product_id: str = "IGTR_B3_SWING_CURTO_1H"
    universe_size: int = 68
    timeframe: str = "1h"
    derivations_per_asset: int = 10
    setup_families: List[str] = [
        "SMA_CROSSOVER",       # Cruzamento de médias
        "BREAKOUT",            # Rompimento de estrutura
        "MEAN_REVERSION",      # Reversão à média
        "MOMENTUM",            # Momentum/Continuação
        "VOLATILITY_BREAKOUT", # Rompimento por volatilidade
        "TREND_FOLLOWING",     # Seguidor de tendência
    ]
    phases: List[EvolutionPhase] = [
        EvolutionPhase.EXPLORATION,
        EvolutionPhase.REFINEMENT,
        EvolutionPhase.ROBUSTNESS,
        EvolutionPhase.PROMOTION,
    ]
    mutation_budget_per_instance: int = 50
    capital_base_brl: float = 15000.0
    market_data_freshness_max_hours: int = 48
    min_trade_sample: int = 30
    min_bars_required: int = 500
    backtest_slippage_pct: float = 0.002
    
    class Config:
        json_schema_extra = {
            "tables": [
                "igtr.setup_products", "igtr.setup_types", "igtr.setup_instances",
                "igtr.setup_versions", "igtr.setup_experiments", "igtr.setup_mutation_jobs",
                "igtr.setup_parameter_bounds", "igtr.setup_search_policies",
                "igtr.setup_trades", "igtr.setup_metric_snapshots",
                "igtr.setup_lineage", "igtr.setup_state_transitions"
            ],
            "dashboard": ["Evolution Control Center", "Setup Funnel"],
            "endpoints": [
                "POST /api/v5/sovereign/evolution/start",
                "GET /api/v5/sovereign/evolution/funnel"
            ]
        }


# ============================================================
# CONTRACT 2: AI RESEARCH PACKET (INPUT)
# ============================================================

class MarketDataContext(BaseModel):
    freshness_hours: float
    total_bars: int
    date_range_start: str
    date_range_end: str
    gaps_detected: int
    coverage_pct: float

class RegimeContext(BaseModel):
    current_regime: str = "UNKNOWN"
    volatility_bucket: str = "NORMAL"
    trend_strength: float = 0.0
    liquidity_score: float = 0.0

class TradeListSummary(BaseModel):
    total_trades: int
    is_trades: int
    oos_trades: int
    date_range: str
    winning_trades: int
    losing_trades: int

class TestedHypothesis(BaseModel):
    hypothesis_id: str
    rationale: str
    parameter_delta: Dict[str, float]
    result_status: str
    primary_metric_delta: Optional[float] = None

class AIResearchPacket(BaseModel):
    """IGTR_AI_RESEARCH_PACKET_V1 — Full context for LLM mutation hypothesis."""
    # Identity
    experiment_context: Dict[str, Any]
    setup_identity: Dict[str, str]
    parent_child_lineage: Dict[str, Any]
    
    # Market
    market_data_context: MarketDataContext
    regime_context: RegimeContext
    
    # Parameters
    parameter_context: Dict[str, Any]  # current params + bounds + step
    
    # Performance
    trade_list_summary: TradeListSummary
    primary_metrics: Dict[str, float]  # WR, Sharpe, Sortino, PF, DD, Calmar
    extended_metrics_summary: Dict[str, float]  # Top 20 from 120 KPI
    
    # Diagnosis
    weak_metrics: List[Dict[str, Any]]  # metrics below threshold + probable causes
    strength_metrics: List[Dict[str, Any]]  # metrics above threshold
    failure_patterns: List[str]  # where setup fails
    
    # History
    tested_hypotheses: List[TestedHypothesis]
    passed_hypotheses: List[TestedHypothesis]
    failed_hypotheses: List[TestedHypothesis]
    
    # Governance
    dead_zones: List[Dict[str, Any]]
    oos_wfa_status: Dict[str, Any]
    portfolio_cluster_risk: Dict[str, Any]
    promotion_criteria: Dict[str, float]  # Owner thresholds
    meta_memory: List[Dict[str, Any]]
    
    # Task
    requested_task: AITask
    constraints: Dict[str, Any]  # budget, bounds, step, prohibitions


# ============================================================
# CONTRACT 3: AI RESEARCH DECISION (OUTPUT)
# ============================================================

class AIResearchDecision(BaseModel):
    """IGTR_AI_RESEARCH_DECISION_V1 — Structured LLM output."""
    decision: AIDecisionType
    diagnosis: str
    strengths: List[str]
    failure_causes: List[str]
    inefficiencies: List[str]
    proposed_mutation: Optional[Dict[str, float]] = None
    expected_improvement: Optional[str] = None
    target_metric: Optional[str] = None
    target_regime: Optional[str] = None
    discard_criteria: Optional[str] = None
    do_not_repeat: List[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    evidence_required: List[str] = Field(default_factory=list)


# ============================================================
# CONTRACT 4: PROMOTION CRITERIA (OWNER)
# ============================================================

class PromotionCriteria(BaseModel):
    """IGTR_PROMOTION_CRITERIA_V1 — Owner-defined thresholds."""
    gate_type: GateType = GateType.PROMOTION
    min_winrate: float = 0.60
    min_sharpe: float = 1.5
    min_sortino: float = 1.0
    min_pnl_annual_brl: float = 40000.0
    min_profit_factor: float = 1.5
    max_drawdown_pct: float = 0.30
    min_sample_size: int = 30
    min_oos_degradation_ratio: float = 0.50
    require_wfa: bool = True
    require_ai_audit: bool = True
    require_evidence: bool = True
    require_human_review: bool = False  # Owner: automatic promotion if criteria pass
    require_market_data_fresh: bool = True
    market_data_max_age_hours: int = 48
    require_no_freeze: bool = True
    require_cluster_risk_ok: bool = True
    max_cluster_correlation: float = 0.70
    capital_base_brl: float = 15000.0
    capital_compounding: bool = True  # Owner: capital accumulates with profits


# ============================================================
# CONTRACT 5: DISCOVERY GATE
# ============================================================

class DiscoveryGate(BaseModel):
    """IGTR_DISCOVERY_GATE_V1 — Minimum thresholds for continued exploration."""
    gate_type: GateType = GateType.DISCOVERY
    min_winrate: float = 0.40
    min_sharpe: float = 0.5
    max_drawdown_pct: float = 0.50
    min_sample_size: int = 10
    min_temporal_score: float = 0.3
    reject_collapsed_oos: bool = True
    reject_dead_zone: bool = True


# ============================================================
# CONTRACT 6: SETUP MORTALITY FUNNEL
# ============================================================

class MortalityFunnelSnapshot(BaseModel):
    """IGTR_SETUP_MORTALITY_FUNNEL_V1 — Per-round tracking."""
    round_id: str
    product_id: str
    phase: EvolutionPhase
    timestamp: str
    
    variants_planned: int
    variants_created: int
    jobs_executed: int
    signals_generated: int
    trades_generated: int
    sample_sufficient: int
    discovery_passed: int
    validation_passed: int
    oos_passed: int
    wfa_passed: int
    dead_zone_rejected: int
    metric_rejected: int
    ai_rejected: int
    cluster_rejected: int
    candidates: int
    promoted: int
    
    top_death_reasons: List[Dict[str, Any]] = Field(default_factory=list)
    cuts_by_asset: Dict[str, int] = Field(default_factory=dict)
    cuts_by_family: Dict[str, int] = Field(default_factory=dict)


# ============================================================
# CONTRACT 7: DASHBOARD EVOLUTION
# ============================================================

class DashboardEvolutionContract(BaseModel):
    """IGTR_DASHBOARD_EVOLUTION_CONTRACT_V1 — Required dashboard capabilities."""
    required_panels: List[str] = [
        "Evolution Control Center",
        "Setup Funnel",
        "Metric Matrix Viewer",
        "AI Research Viewer",
        "Promotion Criteria Board",
        "Human Review Board",
        "Promoted Setups Board",
        "Dead Zone Viewer",
        "Lineage Explorer",
        "Top 3 Indication Panel",
        "Freeze Banner",
        "Evolution Readiness Card",
    ]
    required_actions: List[str] = [
        "Start Evolution Round",
        "Pause Evolution",
        "Freeze/Unfreeze",
        "Human Review Approve/Reject",
        "Export Round Report",
    ]
    required_schema: str = "igtr"
    legacy_schema_allowed: bool = False


# ============================================================
# CONTRACT 8: INDICATION ENGINE
# ============================================================

class IndicationEngineContract(BaseModel):
    """IGTR_INDICATION_ENGINE_CONTRACT_V1 — Top 3 selection criteria."""
    max_indications: int = 3
    source: str = "PROMOTED_SETUPS_ONLY"
    require_market_data_fresh: bool = True
    market_data_max_age_hours: int = 2  # Must be fresh within 2h for 1h candle
    require_active_session: bool = True
    trigger_frequency: str = "EVERY_1H_CANDLE"  # Owner: runs every candle
    ranking_formula: str = "scientific_score * regime_fit * data_freshness"
    output_fields: List[str] = [
        "rank", "ticker", "direction", "entry_price", "stop_loss",
        "take_profit", "winrate", "sharpe", "regime", "confidence",
        "setup_version_id", "signal_timestamp"
    ]
    hard_block_if_no_promoted: bool = True


# ============================================================
# CONTRACT 9: METRIC MATRIX
# ============================================================

class MetricDefinition(BaseModel):
    name: str
    category: str
    formula: str
    source_of_truth: str
    table: str
    frequency: str = "per_backtest"
    in_dashboard: bool = True
    used_in_discovery: bool = False
    used_in_promotion: bool = False
    sent_to_ai: bool = False
    threshold_good: Optional[float] = None
    threshold_bad: Optional[float] = None
    interpretation: str = ""

class MetricMatrixContract(BaseModel):
    """IGTR_METRIC_MATRIX_CONTRACT_V1 — 120 metric definitions."""
    version: str = "V1"
    total_metrics: int = 120
    categories: List[str] = [
        "PERFORMANCE", "CONTEXT_REGIME", "EXECUTION_QUALITY",
        "LIQUIDITY", "ROBUSTNESS", "GOVERNANCE"
    ]
    metrics_per_category: int = 20
    
    critical_metrics: List[str] = [
        "winrate", "sharpe", "sortino", "calmar", "profit_factor",
        "pnl_annual_brl", "max_drawdown_pct", "expectancy",
        "avg_r", "mfe_avg", "mae_avg", "oos_degradation",
        "wfa_consistency", "stability_score", "cluster_risk",
        "portfolio_contribution"
    ]


# ============================================================
# CONTRACT 10: EVIDENCE
# ============================================================

class EvidenceContract(BaseModel):
    """IGTR_EVIDENCE_CONTRACT_V1 — Evidence package requirements."""
    required_for_promotion: bool = True
    required_for_human_review: bool = True
    
    must_contain: List[str] = [
        "version_id",
        "trade_list_hash",
        "metric_snapshot_hash",
        "ai_audit_id",
        "market_data_hash",
        "backtest_reproducibility_hash",
        "parameter_snapshot",
        "oos_wfa_result",
        "promotion_criteria_evaluation",
    ]
    
    storage: str = "igtr.setup_evidence_registry"
    format: str = "MARKDOWN + JSON"
    immutable: bool = True
