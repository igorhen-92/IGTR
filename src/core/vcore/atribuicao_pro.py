from typing import Dict, Any
from dataclasses import dataclass

@dataclass
class AttributionMap:
    edge_origin_layer: str
    leak_source_layer: str
    tactical_score: float
    structural_score: float

class AtribuicaoPro:
    """
    Laboratório de Origem do Alfa e Identificação de Vazamento.
    Mapeia de qual das 13 bibliotecas veio o gain explosivo ou a ruina em um backtest.
    """
    def __init__(self):
        pass

    def calculate_edge_origins(self, context_pnl: float, signal_pnl: float, risk_pnl: float) -> AttributionMap:
        """Mapeia se o lucro veio puramente do sinal, ou se a gestão de risco salvou o setup lixo."""
        
        tot = abs(context_pnl) + abs(signal_pnl) + abs(risk_pnl)
        if tot == 0: return AttributionMap("NONE", "NONE", 0.0, 0.0)

        layers = {"CONTEXT": context_pnl, "SIGNAL": signal_pnl, "RISK": risk_pnl}
        best_layer = max(layers, key=layers.get)
        worst_layer = min(layers, key=layers.get)

        return AttributionMap(
            edge_origin_layer=best_layer,
            leak_source_layer=worst_layer if layers[worst_layer] < 0 else "NONE",
            tactical_score=min(1.0, signal_pnl / tot if signal_pnl > 0 else 0.0),
            structural_score=min(1.0, risk_pnl / tot if risk_pnl > 0 else 0.0)
        )
