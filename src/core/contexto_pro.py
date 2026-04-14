from typing import Any
from src.core.base_pro import BasePro
from src.core.contracts_v2 import (
    MacroContextoProOutput, 
    ContextoGrupoProOutput, 
    ContextoProOutput, 
    SystemMetadata
)

class MacroContextoPro(BasePro[Any, MacroContextoProOutput]):
    """Leitura do ambiente macro e cross-asset (Blueprint V13)."""

    def execute(self, input_data: Any, metadata: SystemMetadata) -> MacroContextoProOutput:
        data = input_data.dict() if hasattr(input_data, "dict") else input_data
        
        # Leitura da B3 / Índice
        b3_state = data.get("b3_state", "STABLE")
        risk_state = "RISK_ON" if b3_state == "BULLISH" else "RISK_OFF"
        
        return MacroContextoProOutput(
            metadata=metadata,
            macroRiskState=risk_state,
            commodityState="BULLISH",
            indexState=b3_state,
            dollarState="NEUTRAL",
            ratesState="SIDEWAYS",
            macroAlignment=0.8,
            correlationSupport=0.7
        )

class ContextoGrupoPro(BasePro[Any, ContextoGrupoProOutput]):
    """Leitura de setor, grupo e força relativa (Blueprint V13)."""

    def execute(self, input_data: Any, metadata: SystemMetadata) -> ContextoGrupoProOutput:
        data = input_data.dict() if hasattr(input_data, "dict") else input_data
        
        group_s = data.get("sector_strength", 0.7)
        rel_m = data.get("relative_momentum", 0.8)
        
        return ContextoGrupoProOutput(
            metadata=metadata,
            groupStrength=group_s,
            groupMomentum=rel_m,
            groupTrend=1.0 if group_s > 0.6 else 0.0,
            assetVsGroupStrength=0.2,
            assetLeaderState="LEADER" if rel_m > 0.7 else "LAGGER",
            assetGroupAlignment=0.9
        )

class ContextoPro(BasePro[Any, ContextoProOutput]):
    """Consolidação do ambiente completo em estados semânticos combinados."""

    def execute(self, input_data: Any, metadata: SystemMetadata) -> ContextoProOutput:
        data = input_data.dict() if hasattr(input_data, "dict") else input_data
        
        # 1. Recuperar Insumos das Camadas Superiores
        trend = data.get("trend_state", "SIDEWAYS")
        vol = data.get("vol_state", "NORMAL")
        b3_state = data.get("b3_state", "STABLE")
        sector_s = data.get("sector_strength", 0.5)
        
        # 2. Lógica de Combinação Contextual (Bloco Adicional V13)
        # Ex: Premium = Tendência + B3 Bull + Setor Forte
        is_premium = (trend == "UPTREND") and (b3_state == "BULLISH") and (sector_s > 0.7)
        is_conflict = (trend == "UPTREND") and (b3_state == "BEARISH")
        is_fragile = (trend == "SIDEWAYS") or (vol == "LOW")
        
        label = "NEUTRAL_ALIGN"
        if is_premium: label = "PREMIUM_ALIGNMENT"
        elif is_conflict: label = "CONTEXT_CONFLICT"
        elif is_fragile: label = "FRAGILE_CHOP"
        
        return ContextoProOutput(
            metadata=metadata,
            trendState=trend,
            volatilityState=vol,
            liquidityState="HIGH",
            momentumState="STRONG" if not is_fragile else "WEAK",
            structureState="ACCUMULATION",
            localRegime="TREND_BULL" if trend == "UPTREND" else "SIDEWAYS_CHOP",
            higherRegime="TREND_ACCUM",
            macroRegime="EXPANSION",
            mtfAlignment=0.8 if not is_fragile else 0.4,
            fragilityState="SECURE" if not is_fragile else "FRAGILE_BLOCK",
            continuationState="PROBABLE" if not is_fragile else "UNLIKELY",
            runnerPotential=0.7 if is_premium else 0.2,
            executionDifficulty=0.1 if is_premium else 0.7,
            tradeContextClass=label # Persiste o Label Combinado
        )
