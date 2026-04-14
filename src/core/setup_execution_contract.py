from typing import Dict, Any, List
from pydantic import BaseModel

# ISA v5.0: Institutional Execution Contracts
# Block B1.2: Standardizing Inputs/Outputs for Governance

class StandardCandlePayload(BaseModel):
    asset: str
    timestamp: str
    open: float
    high: float
    low: float
    close: float
    volume: float

class InstitutionalSignalResponse(BaseModel):
    setup_id: str
    asset: str
    direction: str  # BUY / SELL / NEUTRAL
    entry_price: float
    stop_price: float
    target_price: float
    quality_score: float
    regime_expected: str

class ISetupContract:
    """Interface para garantir que todos os setups respeitem o contrato institucional."""
    def generate_signal(self, data: List[StandardCandlePayload]) -> InstitutionalSignalResponse:
        raise NotImplementedError("Every setup must implement generate_signal conforming to Institutional Contract.")
