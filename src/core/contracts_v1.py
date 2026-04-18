import json
from pydantic import BaseModel, Field, validator
from typing import List, Dict, Optional, Any

# =========================================================================
# RIGID INSTITUTIONAL CONTRACTS (V1)
# =========================================================================

class CONTRACT_UNIVERSAL_PIPELINE_V1(BaseModel):
    id: str
    asset: str
    steps_executed: List[str]
    missing_steps: List[str]
    is_valid: bool = False
    
    @validator('steps_executed')
    def check_11_steps(cls, v):
        required = [
            "SinaisPro", "MacroContextoPro", "ContextoGrupoPro", 
            "ContextoPro", "QualidadePro", "AvaliacaoPro", 
            "PoliticaRiscoPro", "PoliticaParametrosPro", 
            "ExecucaoPro", "SaidasPro", "RegistrosPro"
        ]
        if not all(step in v for step in required):
            raise ValueError(f"Pipeline Universal quebrado. Executados: {v}")
        return v

class CONTRACT_LIBRARY_COMPLIANCE_V1(BaseModel):
    library_name: str
    input_data_hash: str
    output_produced: bool
    persisted_to_db: bool
    status: str

    @validator('output_produced')
    def check_output(cls, v):
        if not v:
            raise ValueError("Biblioteca falhou em produzir output.")
        return v

class CONTRACT_SHADOW_EXECUTION_V1(BaseModel):
    decision_id: str
    telegram_delivery_id: Optional[str]
    error_message: Optional[str]
    mode: str = "SHADOW"
    
class CONTRACT_TELEGRAM_DELIVERY_V1(BaseModel):
    delivered: bool
    payload_hash: str
    chat_id: str
    timestamp: str

class CONTRACT_LIBRARY_FAILURE_BLOCK_V1(BaseModel):
    incident_id: str
    library_name: str
    root_cause: str
    trade_blocked: bool = True

class CONTRACT_EVOLUTION_JOB_V1(BaseModel):
    job_id: str
    scope_assets: int
    variants_per_asset: int
    phases: int
    status: str

class CONTRACT_GPT_CONSULT_V1(BaseModel):
    prompt_hash: str
    response: str
    directorate_verdict: str
    
class CONTRACT_SETUP_SELECTION_FRONT_V1(BaseModel):
    election_date: str
    total_candidates: int
    shortlisted: int
    metrics_covered: bool

class CONTRACT_SHORTLIST_AND_ELECTION_V1(BaseModel):
    setup_id: str
    is_elected: bool
    gpt_reasoning: str
    overall_score: float

class CONTRACT_PROMOTION_LAB_PROD_V1(BaseModel):
    setup_id: str
    old_status: str
    new_status: str
    approved_by: str

class CONTRACT_EVIDENCE_PACK_V1(BaseModel):
    execution_sql: str
    log_dump_path: str
    telegram_screenshot_url: Optional[str]
    job_id: str
    callback_id: str

class MetricsPayload(BaseModel):
    net_profit: float
    profit_per_trade: float
    proj_12m: float
    consistency_oos: float
    winrate: float
    profit_factor: float
    max_drawdown: float
    sharpe: float
    expectancy: float
    robustness: float

