
from typing import Dict, Any

class SetupGovernanceRegistry:
    """
    IGTR Technical SSOT (Single Source of Truth).
    Registers the technical architecture for institutional setups.
    """
    
    REGISTRY = {
        "IBREAK_V12": {
            "name": "Institutional Breakout V12",
            "market": "B3",
            "timeframe": "D",
            "libraries": ["Pydantic", "SQLAlchemy", "ContextoPro"],
            "steps": {
                "step 1": "Dados: Ingestão via market_bars (Postgres)",
                "step 2": "Regime: Classificação via ContextoPro",
                "step 3": "Sinais: Cálculo de Rompimento de Volatilidade",
                "step 4": "Interação: Cruzamento com Médias Móveis",
                "step 5": "Edge: Filtro de Expectativa Matemática > 1.5",
                "step 6": "Risco: Aplicação de Drawdown Policy",
                "step 7": "Sizing: Kelly fractional 0.2",
                "step 8": "Auditoria: Persistência em delivery_audit"
            }
        }
    }
    
    @classmethod
    def get_setup_metadata(cls, setup_id: str) -> Dict[str, Any]:
        return cls.REGISTRY.get(setup_id, {
            "name": "Unknown",
            "steps": {"step " + str(i): "Nao Documentado" for i in range(1, 9)}
        })
