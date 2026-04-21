from typing import List, Dict, Any

class PortfolioAllocator:
    """
    Bloco 12: Motor de Alocação Dinâmica por Convicção.
    Substitui a alocação de risco fixa/cega pelo modelo de hierarquia de convicção.
    """

    def __init__(self, target_product: str = "B3_SWING_15K", total_capital: float = 15000.0):
        self.target_product = target_product
        self.total_capital = total_capital
        
        # Tiers de convicção mapeados da biblioteca AvaliacaoPro (onde 0 a 100 equivale a decisionConfidence * 100)
        self.tiers = [
            {"min_score": 85, "max_allocation": 8000.0, "label": "HIGH_CONVICTION"},
            {"min_score": 60, "max_allocation": 5000.0, "label": "MODERATE_CONVICTION"},
            {"min_score": 50, "max_allocation": 2000.0, "label": "LOW_CONVICTION"}
        ]
        self.min_acceptable_score = 50

    def allocate(self, setups_evaluated: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Recebe a lista de setups após passarem pelas bibliotecas AvaliacaoPro e PoliticaRiscoPro.
        Distribui o capital limitando ao target do produto (15K).
        """
        # Ordenar os setups pela convicção de forma decrescente
        sorted_setups = sorted(
            setups_evaluated, 
            key=lambda x: x.get("decisionConfidence", 0), 
            reverse=True
        )

        allocations = []
        capital_remaining = self.total_capital

        for setup in sorted_setups:
            score = setup.get("decisionConfidence", 0) * 100 # Converte de 0-1 para 0-100 se necessário
            if score < self.min_acceptable_score:
                # Fim da fila de elegibilidade
                continue
                
            if capital_remaining <= 0:
                break # Sem caixa
                
            # Identificar Tier
            matched_tier = None
            for tier in self.tiers:
                if score >= tier["min_score"]:
                    matched_tier = tier
                    break
            
            if not matched_tier:
                continue
                
            allocation_amount = min(matched_tier["max_allocation"], capital_remaining)
            
            allocations.append({
                "setup_id": setup.get("id"),
                "asset": setup.get("asset"),
                "conviction_score": score,
                "tier": matched_tier["label"],
                "allocated_capital": allocation_amount,
                # Evita Mock, pede preço real
                "estimated_shares": int(allocation_amount / setup.get("current_price", 1.0)) if setup.get("current_price") else 0
            })
            
            capital_remaining -= allocation_amount

        return {
            "product": self.target_product,
            "total_capacity": self.total_capital,
            "total_allocated": self.total_capital - capital_remaining,
            "cash_remaining": capital_remaining,
            "allocations": allocations
        }

if __name__ == "__main__":
    # Teste de Validação (Hard Reality Gate: Proof of Exec)
    mock_setups = [
        {"id": "S1", "asset": "PETR4", "decisionConfidence": 0.90, "current_price": 38.50},
        {"id": "S2", "asset": "VALE3", "decisionConfidence": 0.65, "current_price": 62.10},
        {"id": "S3", "asset": "BBDC4", "decisionConfidence": 0.40, "current_price": 14.20}
    ]
    
    allocator = PortfolioAllocator("B3_SWING_15K", 15000.0)
    result = allocator.allocate(mock_setups)
    
    print("=" * 60)
    print(f"ALOCAÇÃO DINÂMICA: PRODUTO {result['product']}")
    print(f"MÁQUINAS APROVADAS: {len(result['allocations'])}")
    print(f"CAIXA MANTIDO: R$ {result['cash_remaining']:.2f}")
    print("=" * 60)
    for a in result['allocations']:
        print(f"-> {a['asset']} | Lote: {a['estimated_shares']} | Capital: R$ {a['allocated_capital']:.2f} | Score: {a['conviction_score']:.1f} ({a['tier']})")
    print("=" * 60)
