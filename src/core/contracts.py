from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime

class ContextPack(BaseModel):
    """Output from ContextoPro / Input for SinaisPro & QualidadePro"""
    ticker: str
    timestamp: datetime
    regime: str = Field(..., description="BULLISH, BEARISH, SIDEWAYS, VOLATILE")
    score: float = Field(..., ge=0.0, le=1.0)
    momentumState: float = Field(0.5, ge=0.0, le=1.0)
    volatilityState: float = Field(0.5, ge=0.0, le=1.0)
    alignment: float = Field(1.0, ge=0.0, le=1.0)

class ContextGroupPack(BaseModel):
    """Output from ContextoGrupoPro / Sector alignment"""
    groupStrength: str
    groupMomentum: float
    groupTrend: str
    assetVsGroupStrength: float
    assetLeaderState: str
    assetGroupAlignment: bool

class SignalPack(BaseModel):
    """Output from SinaisPro / Input for QualidadePro"""
    sinalMetodo: str
    sinalFamilia: str
    sinalIntencao: str
    qualidadeEstruturalEntrada: float = Field(..., ge=0.0, le=1.0)
    clarezaDoGatilho: str
    classeDeTimingDaEntrada: str
    metadata: Dict[str, Any] = {}

class QualityPack(BaseModel):
    """Output from QualidadePro / Input for RobustezPro & AvaliacaoPro"""
    qualityScore: float = Field(..., ge=0.0, le=1.0)
    continuationScore: float = Field(..., ge=0.0, le=1.0)
    fragilityScore: float = Field(..., ge=0.0, le=1.0)
    executionScore: float = Field(..., ge=0.0, le=1.0)
    alignmentScore: float = Field(..., ge=0.0, le=1.0)
    managementClass: str
    scenarioFitScore: float
    edgeDecayExpected: float = Field(0.05, ge=0.0)

class RobustnessPack(BaseModel):
    """Output from RobustezPro / Input for AvaliacaoPro"""
    monteCarloStability: float = Field(..., ge=0.0, le=1.0)
    outlierResistance: float = Field(..., ge=0.0, le=1.0)
    noiseImpact: float = Field(..., ge=0.0, le=1.0)
    status: str

class DecisionPack(BaseModel):
    """Output from AvaliacaoPro / Final Decision Result"""
    allowTrade: bool
    tradeMode: str
    qualityBand: str
    decisionConfidence: float = Field(..., ge=0.0, le=1.0)
    decisionConflictScore: float = Field(..., ge=0.0, le=1.0)
    approvalMargin: float
    rejectReasonPack: List[str]
    version: str
    timestamp: datetime = Field(default_factory=datetime.now)

class SovereignSetupList(BaseModel):
    """Validation wrapper for the sovereign setups_prod.json payload."""
    setups: List[Dict[str, Any]]
