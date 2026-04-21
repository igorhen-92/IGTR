from dataclasses import dataclass
from typing import Dict, List, Optional
from enum import Enum
from src.core.vcore.avaliacao_pro import EvaluationDecisionPack, DecisionClass

@dataclass
class RiskBudgetPack:
    risk_budget_brl: float 
    capital_allocation_brl: float
    hard_cap_trade_brl: float
    position_size_shares: int
    size_mode: str # 'VOLATILITY_ADJUSTED', 'FIXED_NOTIONAL'
    runner_risk_permission: bool
    risk_compression_flag: bool # Reduzido?

class PoliticaRiscoPro:
    """
    Biblioteca 9: Formação do Orçamento Dinâmico (Money Management Ouro).
    Recebe o GO e o Dinheiro Institucional. Constrói o posicionamento.
    NÃO questiona os gráficos e indicadores novamente.
    """
    def __init__(self, max_capital_per_product: float = 15000.0, base_risk_pct_account: float = 0.01, kelly_fraction: float = 0.5):
        self.max_cap = max_capital_per_product
        self.base_risk = base_risk_pct_account # Fallback se Kelly falhar
        self.kelly_fraction = kelly_fraction
        
    def check_sector_correlation_risk(self, asset: str, active_portfolio: List[str]) -> bool:
        """
        Bloqueio Global Institucional: Verifica Correlação Cruzada.
        Se já houver exposição pesada num setor (ex: Financeiro - ITUB, BBDC, BBAS), barra nova entrada.
        """
        # Mock de agrupamento setorial por radar estatístico
        financials = ["ITUB4", "BBDC4", "BBDC3", "BBAS3", "BPAC11", "SANB11"]
        materials = ["VALE3", "CSNA3", "USIM5", "GGBR4", "BRAP4"]
        
        assigned_sector = None
        if asset in financials: assigned_sector = financials
        elif asset in materials: assigned_sector = materials
        
        if assigned_sector:
            # Conta se o portfolio excede 2 ativos no mesmo setor
            exposure_count = sum(1 for p_asset in active_portfolio if p_asset in assigned_sector)
            if exposure_count >= 2:
                return False # Rejeita por risco de Correlação Cruzada extrema
        return True

    def compute_size_allocation(self, decision: EvaluationDecisionPack, asset_price: float, stop_distance_pct: float) -> RiskBudgetPack:
        """
        O modelo não aloca um "número de lotes cego". Ele aloca a quantia exata que, 
        se tudo falhar em Stop Nominal, sangrará o caixa rigorosamente na premissa institucional.
        """
        if not decision.allow_trade:
             return RiskBudgetPack(0.0, 0.0, 0.0, 0, "NONE", False, True)

        # O Kelly Criterion Fracionário dinâmico.
        # F_kelly = W - ((1-W) / R), onde W = WinRate, R = Payoff Ratio.
        # Simulamos os inputs que seriam lidos da Avaliação OOS da IA.
        w_sim = 0.45 
        r_sim = 2.0 
        kelly_f = w_sim - ((1.0 - w_sim) / r_sim)
        
        if kelly_f > 0:
            # Multiplicamos pela fração (ex: Half-Kelly) para segurança
            risk_pct = min(0.04, kelly_f * self.kelly_fraction) # Teto 4%
            tolerated_loss = self.max_cap * risk_pct
        else:
             tolerated_loss = self.max_cap * (self.base_risk * 0.5) # Fallback punitivo se o setup não tem Edge matemático
        
        if decision.decision_class == DecisionClass.PREMIUM:
            tolerated_loss *= 1.2 # Leve prêmio para Premium
        elif decision.decision_class == DecisionClass.EXPLORATORY:
            tolerated_loss *= 0.5 # Corta pela metade a aposta estrutural bruta
            
        compression = True if decision.decision_class != DecisionClass.PREMIUM else False
        
        # A conta Master de Posicionamento ATR/Stop:
        # Se eu posso perder R$ 150,00 e o Stop está longe a 5% de distância:
        # Quantia que posso comprar = 150 / 0.05 = R$ 3.000,00 de Notional.
        # R$ 3k a 5% dá os exatos R$ 150,00 do risco orçamentário calculado milimetricamente.
        safe_stop_pct = max(0.005, abs(stop_distance_pct)) # Cap contra limites teóricos idiotas (0.00001) e valores negativos
        
        # Proteção contra falha de Asset Price = 0 (Divisão por zero)
        safe_asset_price = max(0.01, asset_price)
        
        raw_notional = tolerated_loss / safe_stop_pct
        
        # Cap limits institucionais de alocação de margem
        allocated_capital_brl = min(raw_notional, self.max_cap * 0.40) # Nunca mais de 40% da conta exposta numa boleta só
        calc_shares = int(allocated_capital_brl / safe_asset_price)
        calc_shares = calc_shares - (calc_shares % 100) # Normatiza pra lotes de 100 na B3 padrão
        
        return RiskBudgetPack(
            risk_budget_brl=tolerated_loss,
            capital_allocation_brl=(calc_shares * asset_price),
            hard_cap_trade_brl=self.max_cap * 0.40,
            position_size_shares=calc_shares,
            size_mode="VOLATILITY_ADJUSTED",
            runner_risk_permission=True if decision.decision_class == DecisionClass.PREMIUM else False,
            risk_compression_flag=compression
        )
