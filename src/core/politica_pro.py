from typing import Any
from src.core.base_pro import BasePro
from src.core.contracts_v2 import PoliticaRiscoProOutput, PoliticaParametrosProOutput, SystemMetadata

class PoliticaRiscoPro(BasePro[Any, PoliticaRiscoProOutput]):
    """Orçamento de risco sensível a contexto, qualidade e custo (V13)."""

    def execute(self, input_data: Any, metadata: SystemMetadata) -> PoliticaRiscoProOutput:
        data = input_data.dict() if hasattr(input_data, "dict") else input_data
        
        # 1. Edge/Cost Ratio Implementation
        expected_pnl = data.get("expected_pnl", 500.0)
        estimated_cost = data.get("estimated_cost", 170.0)
        
        edge_cost_ratio = expected_pnl / max(1.0, estimated_cost)
        
        # Bloqueio Institucional se Ratio < 3.0
        risk_multiplier = 1.0 if edge_cost_ratio >= 3.0 else 0.0
        
        return PoliticaRiscoProOutput(
            metadata=metadata,
            riskBudget=500.0 * risk_multiplier,
            riskBudgetPct=0.01 * risk_multiplier,
            riskClass="PREMIUM" if edge_cost_ratio > 5.0 else "PADRAO",
            sizeMode="DYNAMIC_COST_ADJUSTED",
            hardCapTrade=1000.0,
            riskFragilityAdjustment=risk_multiplier,
            riskStabilityAdjustment=1.0,
            riskAsymmetryAdjustment=1.2
        )

class PoliticaParametrosPro(BasePro[Any, PoliticaParametrosProOutput]):
    """Definição da estrutura operacional otimizada para Edge Líquido."""

    def execute(self, input_data: Any, metadata: SystemMetadata) -> PoliticaParametrosProOutput:
        data = input_data.dict() if hasattr(input_data, "dict") else input_data
        current_spread = data.get("current_spread_pts", 5.0)
        
        # Otimização de Alvos: Garantir que o TP1 cubra o spread e taxas
        # Se spread for alto, alongar o TP1 para manter edge líquido
        min_tp1_r = 1.5 if current_spread <= 5.0 else 2.0
        
        return PoliticaParametrosProOutput(
            metadata=metadata,
            stopAtrMultEfetivo=2.0,
            tp1REfetivo=min_tp1_r,
            tp2REfetivo=min_tp1_r * 2,
            tp1PctEfetivo=0.5,
            beAfterTp1Efetivo=True,
            beBufferEfetivo=0.1,
            trailAtrMultEfetivo=2.5,
            runnerPolicy="ACTIVE",
            protectionUrgency="HIGH" if current_spread > 5.0 else "NORMAL"
        )
