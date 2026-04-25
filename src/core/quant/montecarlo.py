import random

class MonteCarloSimulator:
    """
    Laboratório Quant (Sprint Gama)
    Executa milhares de permutações de um vetor empírico de trades
    para quantificar o Risco Sistêmico não linear (Drawdown no Pior Caminho 95%).
    """
    
    def __init__(self, num_simulations: int = 10000):
        self.num_simulations = num_simulations
        
    def execute(self, trades_pnl_brl: list) -> dict:
        """
        :param trades_pnl_brl: Lista em ordem cronológica contendo os lucros/perdas em BRL de cada trade real.
        """
        if not trades_pnl_brl or len(trades_pnl_brl) < 10:
             return {
                 "status": "WAITING_DATA",
                 "explanation": "Tamanho Amostral Insuficiente para MC (Mín: 10).",
                 "mc_var_95_maxdd": 0.0
             }
             
        # Max Drawdown Histórico (Realidade Nua)
        historic_dd = self._calc_maxdd(trades_pnl_brl)
        
        simulated_maxdds = []
        n_trades = len(trades_pnl_brl)
        
        for _ in range(self.num_simulations):
            # Optimizado via C Backend: random.choices(population, k)
            simulated_path = random.choices(trades_pnl_brl, k=n_trades)
            dd = self._calc_maxdd(simulated_path)
            simulated_maxdds.append(dd)
            
        # Pior cenário no quartil de 95% (Risk 5% tail)
        simulated_maxdds.sort()
        idx_95 = int(self.num_simulations * 0.95)
        var_95_dd = simulated_maxdds[idx_95]
        
        # Penalidade Degradation 
        degradation_ratio = var_95_dd / historic_dd if historic_dd > 0 else 0
        
        status = "PASSED"
        if degradation_ratio > 2.0:
            status = "REJECTED_STOCHASTIC_DEGRADATION"
            
        return {
            "status": status,
            "historic_maxdd_brl": round(historic_dd, 2),
            "mc_var_95_maxdd": round(var_95_dd, 2),
            "mc_degradation_ratio": round(degradation_ratio, 2),
            "explanation": f"MC testado com {self.num_simulations} ramos paralelos."
        }
        
    def _calc_maxdd(self, path: list) -> float:
        peak = 0.0
        max_dd = 0.0
        current_eq = 0.0
        
        for pnl in path:
            current_eq += pnl
            if current_eq > peak:
                peak = current_eq
            
            dd = peak - current_eq
            if dd > max_dd:
                max_dd = dd
        return (max_dd)
