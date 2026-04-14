from typing import Dict, Any, List
from pydantic import BaseModel

class ScoreComponente(BaseModel):
    valor: float
    peso: float
    status: str

class OverfitGovernance(BaseModel):
    """Motor de Governança Institucional de Score e Overfitting (V13)."""
    
    def calcular_score_institucional(self, metrics: Dict[str, Any]) -> Dict[str, Any]:
        # 1. Definição de Pesos Explícitos (Bloco 8)
        w_perf = 0.30
        w_risk = 0.20
        w_robust = 0.25
        w_overfit = 0.25
        
        # 2. Extração de Métricas
        perf = metrics.get("performance_score", 0.0) # 0 a 1
        risk = metrics.get("risk_score", 0.0)        # 0 a 1 (1 = baixo risco)
        robust = metrics.get("robustness_score", 0.0) # 0 a 1 (MC Survivability)
        overfit = metrics.get("overfit_score", 0.0)   # 0 a 1 (1 - Degradation)
        
        # 3. Cálculo Ponderado
        final_score = (perf * w_perf) + (risk * w_risk) + (robust * w_robust) + (overfit * w_overfit)
        
        # 4. Classificação Institucional (Bloco 7.5)
        if final_score >= 0.85:
            rank = "EXCELENTE"
        elif final_score >= 0.70:
            rank = "BOM"
        elif final_score >= 0.50:
            rank = "ATENÇÃO"
        else:
            rank = "CRÍTICO"
            
        return {
            "final_score": round(final_score, 4),
            "ranking": rank,
            "components": {
                "performance": {"score": perf, "peso": w_perf, "status": self._get_status(perf)},
                "risk": {"score": risk, "peso": w_risk, "status": self._get_status(risk)},
                "robustness": {"score": robust, "peso": w_robust, "status": self._get_status(robust)},
                "overfitting": {"score": overfit, "peso": w_overfit, "status": self._get_status(overfit)}
            },
            "approval_status": "APPROVED" if final_score >= 0.70 else "VETOED"
        }
    
    def _get_status(self, score: float) -> str:
        if score >= 0.8: return "Otimizado"
        if score >= 0.6: return "Aceitável"
        return "Alerta"

    def get_overfit_kpis_audit(self) -> List[str]:
        """Lista exaustiva de KPIs de overfitting exigidos pelo Conselho."""
        return [
            "Estabilidade OOS", "Degradação IS->OOS", "Sensibilidade Paramétrica",
            "Monte Carlo Survivability", "Parameter Cliff Risk", "Regime Transfer Stability",
            "Concentração de Ativo", "Concentração de Regimes", "Ablation Collapse Score"
        ]
