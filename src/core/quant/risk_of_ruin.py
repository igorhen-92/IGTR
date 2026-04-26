import math

class RiskOfRuinCalculator:
    """
    Laboratório Quant (Sprint Gama)
    Calcula a probabilidade do Setup exaurir o capital alocado antes
    de dobrá-lo, baseado na distribuição paramétrica de Risco.
    """
    
    def __init__(self, initial_capital_brl: float = 15000.0, target_capital_brl: float = 30000.0):
        self.initial_capital = initial_capital_brl
        self.target_capital = target_capital_brl
        
    def simulate_monte_carlo_survivability(self, trades_list: list, iterations: int = 1000) -> dict:
        """
        Executa N iterações de Monte Carlo embaralhando a lista de trades
        para descobrir a probabilidade empírica de ruína (atingir drawdown de 100%).
        """
        import random
        
        if not trades_list or len(trades_list) < 10:
            return {"monte_carlo_survivability_pct": 0.0, "status": "INSUFFICIENT_DATA", "explanation": "Poucos trades para simular."}
            
        pnls = [float(t.get("pnl_brl", 0.0)) for t in trades_list]
        ruined_count = 0
        
        for _ in range(iterations):
            current_cap = self.initial_capital
            shuffled = pnls.copy()
            random.shuffle(shuffled)
            for pnl in shuffled:
                current_cap += pnl
                if current_cap <= 0:
                    ruined_count += 1
                    break
                    
        survival_rate = 1.0 - (ruined_count / iterations)
        survival_pct = round(survival_rate * 100, 2)
        
        status = "PASSED"
        if survival_pct < 99.0: status = "ALERT"
        if survival_pct < 95.0: status = "REJECTED_FRAGILE"
        
        return {
            "monte_carlo_survivability_pct": survival_pct,
            "ruined_iterations": ruined_count,
            "total_iterations": iterations,
            "status": status,
            "explanation": f"Sobrevivência em {survival_pct}% das simulações."
        }
        
    def execute(self, winrate: float, average_win_brl: float, average_loss_brl: float) -> dict:
        """
        :param winrate: Taxa de acerto (ex: 0.55 para 55%)
        :param average_win_brl: Média financeira global dos trades vencedores.
        :param average_loss_brl: Média financeira absoluta global dos perdedores.
        :return: Métricas de ruína com laudo institucional.
        """
        wr = max(0.001, min(0.999, winrate))
        lr = 1.0 - wr
        
        # Correção de zero-division (Loss = 0 é setup perfeito sem ruína)
        avg_loss = abs(average_loss_brl)
        if avg_loss < 0.01:
            return {"risk_of_ruin_pct": 0.0, "status": "PASSED_FLAWLESS", "explanation": "Setup não apresenta perdas históricas."}
            
        payoff = average_win_brl / avg_loss
        expected_value = (wr * average_win_brl) - (lr * avg_loss)
        
        # Se a probabilidade da série convergir a falência por EV negativo
        if expected_value <= 0:
            return {
                "risk_of_ruin_pct": 100.0, 
                "status": "REJECTED_EV_NEGATIVE", 
                "explanation": "Matematica de ruína inevitável a longo prazo."
            }

        # O capital inicial transformado em "Unidades de Risco" (units of risk)
        units_current = self.initial_capital / avg_loss
        units_target = self.target_capital / avg_loss
        
        # Probabilidade de sucesso / falência para jogo desigual
        p = wr
        q = lr
        
        # Utilizando modelo de random walk assimétrico para fator de ruína clássico
        # P(Ruin) = ( (q/p)^U - (q/p)^T ) / ( 1 - (q/p)^T )
        # Se p > q (edge positivo puro no hitrate)
        
        try:
            ratio = q / p
            if abs(ratio - 1.0) < 1e-9: # Fair coin aproximation
                 p_ruin = 1.0 - (units_current / units_target)
            else:
                 num = math.pow(ratio, units_current) - math.pow(ratio, units_target)
                 den = 1.0 - math.pow(ratio, units_target)
                 p_ruin = num / den if den != 0 else 1.0

            p_ruin_pct = min(100.0, max(0.0, p_ruin * 100.0))
            
            status = "PASSED"
            if p_ruin_pct > 10.0:
                 status = "ALERT"
            if p_ruin_pct > 30.0:
                 status = "REJECTED_HIGH_RISK"
                 
            return {
                "risk_of_ruin_pct": round(p_ruin_pct, 2),
                "status": status,
                "expected_value_trade": round(expected_value, 2),
                "explanation": f"Risco avaliado sobre lote padronizado."
            }
        except OverflowError:
             # Numerais extremos em exponenciação com rácio grande
             return {
                 "risk_of_ruin_pct": 100.0,
                 "status": "REJECTED_MATH_OVERFLOW",
                 "explanation": "Risco de Cauda imensurável com o tamanho atual do loss."
             }
