from typing import Any
from src.core.base_pro import BasePro
from src.core.contracts_v2 import QualidadeProOutput, AvaliacaoProOutput, SystemMetadata

class QualidadePro(BasePro[Any, QualidadeProOutput]):
    """Medição de qualidade baseada em sinal e ambiente."""

    def execute(self, input_data: Any, metadata: SystemMetadata) -> QualidadeProOutput:
        # A lógica real cruzaria o RadarSignal com o ContextoProOutput
        return QualidadeProOutput(
            metadata=metadata,
            qualityScore=0.82,
            continuationScore=0.75,
            fragilityScore=0.1,
            executionScore=0.9,
            alignmentScore=0.85,
            managementClass="PREMIUM",
            maintenanceDeltaScore=0.0,
            scenarioFitScore=0.95,
            entryContextConsistency=0.88,
            edgeDecayScore=0.05
        )

class AvaliacaoPro(BasePro[Any, AvaliacaoProOutput]):
    """Decisão operacional final baseada na qualidade do trade."""

    def execute(self, input_data: Any, metadata: SystemMetadata) -> AvaliacaoProOutput:
        # A lógica real aplicaria thresholds e margens sobre o QualidadeProOutput
        return AvaliacaoProOutput(
            metadata=metadata,
            allowTrade=True,
            tradeMode="Padrão", # Runner, Padrão, Defensivo, Reduzido
            qualityBand="ELITE",
            runnerEligible=True,
            riskIntent=1.0, # Multiplicador de risco sugerido
            decisionConfidence=0.92,
            decisionConflictScore=0.05,
            approvalMargin=0.32, # Margem acima do threshold de corte
            evaluationReasonPrimary="Alinhamento perfeito com Contexto de Grupo e Macro",
            evaluationReasonSecondary="Sinal IBREAK com qualidade estrutural superior"
        )
