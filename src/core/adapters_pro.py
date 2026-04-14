from typing import Any
from src.core.base_pro import BasePro
from src.core.contracts_v2 import (
    AdaptadorMercadoProOutput,
    PerfilEstrategiaProOutput,
    SystemMetadata
)

class AdaptadorMercadoPro(BasePro[Any, AdaptadorMercadoProOutput]):
    """Adaptação estrutural ao mercado (Sessions, Costs, Liquidity)."""

    def execute(self, input_data: Any, metadata: SystemMetadata) -> AdaptadorMercadoProOutput:
        # Pydantic/Dict support
        data = input_data.dict() if hasattr(input_data, "dict") else input_data
        
        # 1. Insumos da Microestrutura (Para Leitura Combinada de Regimes)
        current_spread = data.get("current_spread_pts", 5.0)
        current_vol = data.get("current_volume", 1500)
        current_atr = data.get("current_atr", 25.0) # Insumo de volatilidade
        
        # 2. Filtros de Execução (Saneamento V13)
        spread_limit = 10.0
        is_spread_ok = current_spread <= spread_limit
        is_liquidity_ok = current_vol >= 500
        
        is_tradable = is_spread_ok and is_liquidity_ok
        
        return AdaptadorMercadoProOutput(
            metadata=metadata,
            marketId="WIN_FUT_B3",
            sessionModel={"open": "09:00", "close": "18:00"},
            costModel={
                "fee_pct": 0.0001, 
                "slippage_pts": current_spread,
                "market_volatility": current_atr
            },
            liquidityProfile="HIGH" if is_liquidity_ok else "LOW",
            marketBehaviorPack={
                "is_tradable": is_tradable,
                "spread_pts": current_spread,
                "vol_unit": current_vol,
                "atr_ref": current_atr,
                "spread_status": "OK" if is_spread_ok else "WIDENED_BLOCK",
                "liquidity_status": "HEALTHY" if is_liquidity_ok else "THIN_BLOCK"
            }
        )

class PerfilEstrategiaPro(BasePro[Any, PerfilEstrategiaProOutput]):
    """Definição da doutrina operacional da estratégia."""

    def execute(self, input_data: Any, metadata: SystemMetadata) -> PerfilEstrategiaProOutput:
        return PerfilEstrategiaProOutput(
            metadata=metadata,
            strategyProfileId="TREND_FLOW_V12",
            strategyHorizonClass="DAY_TRADE",
            riskStyleClass="AGGRESSIVE",
            exitStyleClass="DYNAMIC_TRAIL",
            strategyDoctrinePack={"max_drawdown_limit": 0.05, "min_win_rate_gate": 0.45}
        )
