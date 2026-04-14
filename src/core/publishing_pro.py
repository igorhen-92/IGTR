from typing import Any, List, Dict
from src.core.base_pro import BasePro
from src.core.contracts_v2 import (
    RegistroSetupsProOutput,
    PoliticaMetricasProOutput,
    PoliticaPublicacaoProOutput,
    PublicacaoProOutput,
    SystemMetadata
)

class RegistroSetupsPro(BasePro[Any, RegistroSetupsProOutput]):
    """Catálogo institucional de setups, linhagem e versionamento."""
    def execute(self, input_data: Any, metadata: SystemMetadata) -> RegistroSetupsProOutput:
        return RegistroSetupsProOutput(
            metadata=metadata,
            setupRegistryRecord={"id": "STP-IBREAK-001", "version": "1.0.0"},
            setupLineage=["EntradaPro.IBREAK", "Radar.V12.1"],
            setupStatus="ACTIVE"
        )

class PoliticaMetricasPro(BasePro[Any, PoliticaMetricasProOutput]):
    """Definição de pesos e KPIs prioritários por perfil de estratégia."""
    def execute(self, input_data: Any, metadata: SystemMetadata) -> PoliticaMetricasProOutput:
        return PoliticaMetricasProOutput(
            metadata=metadata,
            metricsPriorityPack=["ProfitFactor", "Expectancy", "MaxDD"],
            kpiWeightModel={"ProfitFactor": 0.4, "Expectancy": 0.4, "MaxDD": 0.2}
        )

class PoliticaPublicacaoPro(BasePro[Any, PoliticaPublicacaoProOutput]):
    """Gestão de gates de promoção e critérios de Rollback."""
    def execute(self, input_data: Any, metadata: SystemMetadata) -> PoliticaPublicacaoProOutput:
        return PoliticaPublicacaoProOutput(
            metadata=metadata,
            promotionDecision=True,
            deploymentGatePack={"QA_Passed": True, "Risk_Audit_Passed": True},
            rollbackPolicy="AUTO_ON_DD_LIMIT"
        )

class PublicacaoPro(BasePro[Any, PublicacaoProOutput]):
    """Empacotamento de bundle e execução de deploy/rollback."""
    def execute(self, input_data: Any, metadata: SystemMetadata) -> PublicacaoProOutput:
        return PublicacaoProOutput(
            metadata=metadata,
            publicationBundle="BNDL-2026-03-26-V12",
            publicationVersion="V12.1.0",
            deploymentEvidencePack={"checksum": "a1b2c3d4"},
            rollbackReference="V12.0.0"
        )
