from typing import Any, Dict
from src.core.base_pro import BasePro
from src.core.contracts_v2 import (
    ExecucaoProOutput, 
    SaidasProOutput, 
    RegistrosProOutput, 
    SystemMetadata
)

class ExecucaoPro(BasePro[Any, ExecucaoProOutput]):
    """State Machine operacional do trade vivo (Objeto Trade)."""

    def execute(self, input_data: Any, metadata: SystemMetadata) -> ExecucaoProOutput:
        return ExecucaoProOutput(
            metadata=metadata,
            tradeId="trade-v12-001",
            tradeState="OPEN",
            positionState="LONG",
            qtyInitial=100.0,
            qtyRemaining=100.0,
            entryPrice=25.50,
            stopAtual=24.80,
            targetAtual=27.00,
            beArmed=False,
            trailArmed=False,
            runnerActive=False,
            barsInTrade=5
        )

class SaidasPro(BasePro[Any, SaidasProOutput]):
    """Gestão semântica de manutenção, proteção e encerramento."""

    def execute(self, input_data: Any, metadata: SystemMetadata) -> SaidasProOutput:
        return SaidasProOutput(
            metadata=metadata,
            exitPlan="MANTER",
            eventCode="NO_EVENT",
            closeTag="NONE",
            updatedStop=None,
            reasonPrimary="Qualidade atual sustenta a permanência no trade (Edge Preservation > 0.8)",
            runnerStillValid=True,
            edgePreservationScore=0.85,
            exitUrgency="LOW",
            exitMode="MANTENIMENTO"
        )

class RegistrosPro(BasePro[Any, RegistrosProOutput]):
    """Memória corporativa, evidência e rastreabilidade (Fase 5)."""

    def execute(self, input_data: Any, metadata: SystemMetadata) -> RegistrosProOutput:
        return RegistrosProOutput(
            metadata=metadata,
            recordType="Decisão",
            narrative="Processado ciclo completo V12 Sovereign para PETR4. Decisão de ENTRADA confirmada por alinhamento macro.",
            evidencePack={
                "signals": ["IBREAK"],
                "quality": 0.82,
                "context": "RISK_ON"
            },
            lineage={
                "data": "Yahoo_Finance",
                "engine": "V12_Sovereign",
                "audit": metadata.audit_id
            },
            integrityFlag=True
        )
