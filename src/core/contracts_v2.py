from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from src.utils.time_utils import get_now_brt

class SystemMetadata(BaseModel):
    """Metadados de auditoria e governança (Fase 5/Blueprint)."""
    audit_id: str
    created_at: str = Field(default_factory=lambda: get_now_brt().isoformat())
    engine_version: str = "V12.0-Sovereign-Definitive"
    owner: str
    environment: str = "hml" # hml, prod

class SinaisProOutput(BaseModel):
    """Sinal gerado por SinaisPro (L5)."""
    metadata: SystemMetadata
    instrument_id: str
    timestamp: str
    sinalMetodo: str
    sinalFamilia: str # Continuação, Breakout, Mean Reversion, etc.
    sinalVariante: Optional[str] = None
    sinalIntencao: str
    qualidadeEstruturalEntrada: float # 0.0 a 1.0
    clarezaDoGatilho: float
    plausibilidadeDoStop: float
    riscoDeChase: float
    riscoDeDistorcao: float
    riscoDeEsticamento: float
    classeDeTimingDaEntrada: str
    qualidadeEstruturalDoStop: float
    qualidadeEstruturalDoRR: float

class MacroContextoProOutput(BaseModel):
    """Contexto Macro (L4)."""
    metadata: SystemMetadata
    macroRiskState: str
    commodityState: str
    indexState: str
    dollarState: str
    ratesState: str
    macroAlignment: float
    correlationSupport: float

class ContextoGrupoProOutput(BaseModel):
    """Contexto de Grupo/Setor (L4)."""
    metadata: SystemMetadata
    groupStrength: float
    groupMomentum: float
    groupTrend: float
    assetVsGroupStrength: float
    assetLeaderState: str
    assetGroupAlignment: float

class ContextoProOutput(BaseModel):
    """Consolidação de Contexto (L4)."""
    metadata: SystemMetadata
    trendState: str
    volatilityState: str
    liquidityState: str
    momentumState: str
    structureState: str
    localRegime: str
    higherRegime: str
    macroRegime: str
    mtfAlignment: float
    fragilityState: str
    continuationState: str
    runnerPotential: float
    executionDifficulty: float
    tradeContextClass: str

class QualidadeProOutput(BaseModel):
    """Medição de Qualidade (L5)."""
    metadata: SystemMetadata
    qualityScore: float
    continuationScore: float
    fragilityScore: float
    executionScore: float
    alignmentScore: float
    managementClass: str
    maintenanceDeltaScore: float
    scenarioFitScore: float
    entryContextConsistency: float
    edgeDecayScore: Optional[float] = None

class AvaliacaoProOutput(BaseModel):
    """Decisão de Avaliação (L6)."""
    metadata: SystemMetadata
    allowTrade: bool
    tradeMode: str # Runner, Padrão, Defensivo, Reduzido
    qualityBand: str
    runnerEligible: bool
    riskIntent: float
    decisionConfidence: float
    decisionConflictScore: float
    approvalMargin: float
    evaluationReasonPrimary: str
    evaluationReasonSecondary: Optional[str] = None

class PoliticaRiscoProOutput(BaseModel):
    """Orçamento de Risco (L6)."""
    metadata: SystemMetadata
    riskBudget: float
    riskBudgetPct: float
    riskClass: str
    sizeMode: str
    hardCapTrade: float
    riskFragilityAdjustment: float
    riskStabilityAdjustment: float
    riskAsymmetryAdjustment: float

class PoliticaParametrosProOutput(BaseModel):
    """Estrutura do Trade (L6)."""
    metadata: SystemMetadata
    stopAtrMultEfetivo: float
    tp1REfetivo: float
    tp2REfetivo: float
    tp1PctEfetivo: float
    beAfterTp1Efetivo: bool
    beBufferEfetivo: float
    trailAtrMultEfetivo: float
    runnerPolicy: str
    protectionUrgency: str

class ExecucaoProOutput(BaseModel):
    """Estado do Trade Vivo (L8)."""
    metadata: SystemMetadata
    tradeId: str
    tradeState: str
    positionState: str
    qtyInitial: float
    qtyRemaining: float
    entryPrice: float
    stopAtual: float
    targetAtual: float
    beArmed: bool
    trailArmed: bool
    runnerActive: bool
    barsInTrade: int

class SaidasProOutput(BaseModel):
    """Decisão de Saída (L8)."""
    metadata: SystemMetadata
    exitPlan: str
    eventCode: str
    closeTag: str
    updatedStop: Optional[float] = None
    reasonPrimary: str
    runnerStillValid: bool
    edgePreservationScore: float
    exitUrgency: str
    exitMode: str

class RegistrosProOutput(BaseModel):
    """Memória Corporativa (Fase 5)."""
    metadata: SystemMetadata
    recordType: str # Acao, Decisao, Ciclo, Resultado
    narrative: str
    evidencePack: Dict[str, Any]
    lineage: Dict[str, str]
    integrityFlag: bool

# --- ADAPTORES ---
class AdaptadorMercadoProOutput(BaseModel):
    metadata: SystemMetadata
    marketId: str
    sessionModel: Dict[str, Any]
    costModel: Dict[str, float]
    liquidityProfile: str
    marketBehaviorPack: Dict[str, Any]

class PerfilEstrategiaProOutput(BaseModel):
    metadata: SystemMetadata
    strategyProfileId: str
    strategyHorizonClass: str
    riskStyleClass: str
    exitStyleClass: str
    strategyDoctrinePack: Dict[str, Any]

# --- LABS ---
class RobustezProOutput(BaseModel):
    metadata: SystemMetadata
    robustnessScore: float
    stabilityScore: float
    regimeRobustnessScore: float
    robustnessEvidencePack: Dict[str, Any]

class OverfitProOutput(BaseModel):
    metadata: SystemMetadata
    overfitRiskScore: float
    generalizationScore: float
    oosDegradationScore: float
    overfitEvidencePack: Dict[str, Any]

class AblationProOutput(BaseModel):
    metadata: SystemMetadata
    moduleContributionScore: float
    libraryImpactRank: List[str]
    removalDamageScore: float

class PesquisaProOutput(BaseModel):
    metadata: SystemMetadata
    researchHypothesisPack: List[str]
    experimentResultPack: Dict[str, Any]
    distilledRulePack: List[str]

class AtribuicaoProOutput(BaseModel):
    metadata: SystemMetadata
    primaryContributionSource: str
    primaryLeakSource: str
    libraryAttributionPack: Dict[str, float]

class ValidPoliticaProOutput(BaseModel):
    metadata: SystemMetadata
    validationDecision: str # REJECTED, EXPERIMENTAL, VALID, ROBUST, PUBLISHABLE
    evidenceCompletenessScore: float
    approvalReadinessScore: float

# --- CATALOGO / PUBLICACAO ---
class RegistroSetupsProOutput(BaseModel):
    metadata: SystemMetadata
    setupRegistryRecord: Dict[str, Any]
    setupLineage: List[str]
    setupStatus: str

class PoliticaMetricasProOutput(BaseModel):
    metadata: SystemMetadata
    metricsPriorityPack: List[str]
    kpiWeightModel: Dict[str, float]

class PoliticaPublicacaoProOutput(BaseModel):
    metadata: SystemMetadata
    promotionDecision: bool
    deploymentGatePack: Dict[str, bool]
    rollbackPolicy: str

class PublicacaoProOutput(BaseModel):
    metadata: SystemMetadata
    publicationBundle: str
    publicationVersion: str
    deploymentEvidencePack: Dict[str, Any]
    rollbackReference: str
