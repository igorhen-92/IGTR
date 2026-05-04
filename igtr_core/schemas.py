import hashlib
import json
from enum import Enum
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any
from datetime import datetime

class InstrumentClass(str, Enum):
    FUTURES = "FUTURES"
    EQUITIES = "EQUITIES"
    CRYPTO = "CRYPTO"
    FOREX = "FOREX"

class InstrumentSpec(BaseModel):
    ticker: str
    exchange: str
    asset_class: InstrumentClass
    tick_size: float = Field(gt=0)
    point_value: float = Field(gt=0)
    min_lot: float = Field(gt=0)
    lot_step: float = Field(gt=0)
    currency: str = "BRL"
    slippage_ticks_default: float = Field(default=0.0, ge=0)
    commission_pct: float = Field(default=0.0, ge=0)
    commission_fixed: float = Field(default=0.0, ge=0)
    trade_hours_start: Optional[str] = None
    trade_hours_end: Optional[str] = None

class DPlus1Policy(BaseModel):
    enabled: bool = True
    settlement_days: int = 1

class ReportPolicy(BaseModel):
    frequency: str = "DAILY"
    detailed_trades: bool = True

class ProductPolicy(BaseModel):
    product_id: str
    nome_oficial: str
    mercado: str = "B3"
    asset_class: str = "Acoes"
    moeda_base: str = "BRL"
    horizonte_operacional: str = "Swing Curto"
    prazo_alvo_dias_min: int = 2
    prazo_alvo_dias_max: int = 5
    
    initial_capital_brl: float = Field(gt=0)
    max_capital_brl: float = Field(gt=0)
    simultaneous_capital_brl: float = Field(gt=0)
    max_positions: int = Field(gt=0)
    asset_cap_pct: float = Field(gt=0.0, le=1.0)
    sector_cap_pct: float = Field(gt=0.0, le=1.0)
    max_risk_per_trade_brl: float = Field(gt=0)
    hard_cap_per_day_brl: float = Field(gt=0)
    
    acumulo_ganhos: bool = True
    reinvestimento_ganhos: bool = True
    overnight_allowed: bool = True
    allow_short: bool = False
    allow_leverage: bool = False
    
    status_inicial: str = "LAB" # Never PROD on instantiation
    
    @field_validator('status_inicial')
    @classmethod
    def prevent_prod(cls, v: str) -> str:
        if v == "PROD":
            raise ValueError("Status inicial nao pode ser PROD. O sistema requer Promotion Gate.")
        return v

class SetupPolicy(BaseModel):
    version: str = "1.0.0"
    
    # Mutables with Bounds
    atr_stop_mult: float = Field(default=1.8, ge=0.5, le=5.0)
    tp1_r: float = Field(default=1.8, ge=0.2, le=8.0)
    tp2_r: float = Field(default=2.2, ge=0.2, le=12.0)
    tp1_pct: float = Field(default=60.0, ge=0.0, le=100.0)
    trail_atr_mult: float = Field(default=0.5, ge=0.1, le=5.0)
    giveback_pct: float = Field(default=40.0, ge=1.0, le=90.0)
    
    # Thresholds
    score_min: float = Field(default=60.0, ge=0.0, le=100.0)
    context_min: float = Field(default=55.0, ge=0.0, le=100.0)
    
    # Regimes and Signals Allowed
    allowed_regimes: List[str] = ["TREND", "RANGE", "HIGHVOL", "LOWVOL"]
    blocked_regimes: List[str] = ["SHOCK", "CHOP"]
    allowed_signals: List[str] = [
        "IBREAK", "EENGULF", "IDOUBLE", "DONCH", "ORBRK", "ORFAD", "RETEST",
        "VTRACK", "BOPB", "BOSCONT", "LWBARS", "NR7", "EMAPB", "EMAX",
        "RSIPB", "BBSQ", "TLBRK", "TURTLESOUP", "3BP"
    ]
    
    # Filter Weights (0 means disabled, max 30 penalty)
    filter_weights: Dict[str, float] = Field(default_factory=lambda: {
        "FLT_SHOCK": 20.0,
        "FLT_LIQ_BAIXA": 15.0,
        "FLT_ATRNORM_EXT": 10.0,
        "FLT_CHOP_COMP": 25.0,
        "FLT_SESSAO_FRACA": 10.0,
        "FLT_CONTRA_TREND": 15.0,
        "FLT_VWAP_FAR": 5.0,
        "FLT_SLOPE_EMA": 10.0,
        "FLT_WR_RANGE": 5.0,
        "FLT_NR_RANGE": 5.0,
        "FLT_ER_BAIXO": 10.0,
        "FLT_GAP_ATR": 15.0,
        "FLT_DIST_EMA": 10.0,
        "FLT_RSI_EXT": 10.0,
        "FLT_VWAP_LADO": 5.0,
        "FLT_RVOL_EXT": 10.0
    })
    
    # Signal Specific Parameters (using defaults for now)
    ema_fast_len: int = Field(default=9, ge=3, le=50)
    ema_slow_len: int = Field(default=21, ge=10, le=100)
    rsi_len: int = Field(default=14, ge=3, le=50)
    bb_len: int = Field(default=20, ge=5, le=100)
    bb_mult: float = Field(default=2.0, ge=1.0, le=4.0)
    or_bars: int = Field(default=6, ge=1, le=12)  # Assuming intraday, but for D1 could be N/A. We'll adapt.
    
    @property
    def policy_hash(self) -> str:
        s = json.dumps(self.model_dump(), sort_keys=True)
        return hashlib.sha256(s.encode('utf-8')).hexdigest()[:12]

class TradeRecord(BaseModel):
    trade_id: str
    variant_id: Optional[str] = None
    setup_policy_hash: str
    product_id: str
    instrument_id: str
    ticker: str
    side: int  # 1 for Long, -1 for Short
    
    entry_time: datetime
    entry_price: float
    exit_time: Optional[datetime] = None
    exit_price: Optional[float] = None
    
    entry_signal: str
    entry_tag: str
    regime_entry: str
    regime_exit: Optional[str] = None
    context_score_entry: float
    quality_score_entry: float
    
    risk_size: float
    stop_initial: float
    tp1: Optional[float] = None
    tp2: Optional[float] = None
    
    mfe: float = 0.0
    mae: float = 0.0
    mfe_r: float = 0.0
    mae_r: float = 0.0
    
    pnl: float = 0.0
    pnl_r: float = 0.0
    
    exit_tag: Optional[str] = None
    exit_reason: Optional[str] = None
    bars_held: int = 0
    
    cost_estimated: float = 0.0
    slippage_estimated: float = 0.0
    
    run_id: str

class TradeList(BaseModel):
    trades: List[TradeRecord]

class ProductSetupBinding(BaseModel):
    product_id: str
    setup_hash: str
    status: str = "LAB"

class MetricSummary(BaseModel):
    total_trades: int
    win_rate: float
    profit_factor: float
    payoff_ratio: float
    sharpe_ratio: float
    max_drawdown_r: float
    expectancy_r: float
    total_pnl_r: float
    dof: int
    dsr: float

class VariantPolicy(SetupPolicy):
    mutation_id: str
    variant_id: str
    baseline_id: str
    random_seed: int

class VariantRegistry(BaseModel):
    variant_id: str
    run_id: str
    policy_hash: str
    status: str = "OBSERVACAO"
    metrics: Optional[MetricSummary] = None
    ai_request_log: Optional[str] = []

class EvidenceRecord(BaseModel):
    job_id: str
    timestamp: datetime
    metrics: Dict[str, Any]
    overfit_stats: Dict[str, Any]
    setup_policy_dump: Dict[str, Any]
    passed_reality_gate: bool

class RunConfig(BaseModel):
    run_id: str
    test_mode: bool = False
    audit_mode: bool = True
