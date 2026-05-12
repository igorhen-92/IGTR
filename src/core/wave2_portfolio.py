import logging
from typing import List, Dict, Any
import math

logger = logging.getLogger(__name__)

class PortfolioIntelligenceEngine:
    """Motor de Correlação e Risco de Portfólio (Prevenção de Synthetic Concentration)"""

    @staticmethod
    def calculate_correlation(returns_a: List[float], returns_b: List[float]) -> float:
        """Pearson Correlation Coefficient entre duas séries de retornos."""
        if not returns_a or not returns_b or len(returns_a) != len(returns_b) or len(returns_a) < 2:
            return 0.0
            
        n = len(returns_a)
        mean_a = sum(returns_a) / n
        mean_b = sum(returns_b) / n
        
        cov = sum((a - mean_a) * (b - mean_b) for a, b in zip(returns_a, returns_b))
        var_a = sum((a - mean_a) ** 2 for a in returns_a)
        var_b = sum((b - mean_b) ** 2 for b in returns_b)
        
        if var_a == 0 or var_b == 0:
            return 0.0
            
        return cov / math.sqrt(var_a * var_b)

    @staticmethod
    def evaluate_synthetic_concentration(candidate_returns: List[float], portfolio_returns_matrix: Dict[str, List[float]]) -> Dict[str, Any]:
        """
        Avalia se um candidato é apenas um "clone" disfarçado de estratégias já existentes no portfólio.
        Retorna o score de sobreposição (overlap).
        """
        if not portfolio_returns_matrix:
            return {"max_correlation": 0.0, "is_redundant": False, "correlated_with": None}
            
        max_corr = 0.0
        most_correlated_id = None
        
        for setup_id, existing_returns in portfolio_returns_matrix.items():
            corr = PortfolioIntelligenceEngine.calculate_correlation(candidate_returns, existing_returns)
            if corr > max_corr:
                max_corr = corr
                most_correlated_id = setup_id
                
        # Hard Rule: Correlação > 0.70 significa que as duas estratégias compram pelos mesmos motivos sistêmicos
        is_redundant = max_corr > 0.70
        
        return {
            "max_correlation": round(max_corr, 4),
            "is_redundant": is_redundant,
            "correlated_with": most_correlated_id if is_redundant else None
        }

    @staticmethod
    def calculate_effective_n(correlation_matrix: List[List[float]]) -> float:
        """Calcula o Effective Diversification N baseado na matriz de correlação cruzada."""
        if not correlation_matrix:
            return 0.0
        n = len(correlation_matrix)
        if n <= 1:
            return float(n)
            
        # Soma de todos os elementos da matriz de correlação
        sum_corr = sum(sum(row) for row in correlation_matrix)
        
        # Effective N = N^2 / sum(correlation_matrix) (simplificação estatística)
        if sum_corr == 0:
            return float(n)
        return (n ** 2) / sum_corr
