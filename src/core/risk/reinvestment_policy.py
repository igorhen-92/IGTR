import logging
from typing import Dict, Any

class ReinvestmentPolicy:
    """
    Policial de Sizing Long-Run Institucional.
    O teto operacional global por setup não deve exceder R$ 15.000,00 na composição,
    tudo além disso vai para o "Spillover" (Capital de Reserva/Proteção), não sendo exposto a risco (Sizing).
    """
    def __init__(self):
        self.logger = logging.getLogger("ReinvestmentPolicy")
        self.MAX_SIZING_CAPITAL = 15000.0

    def apply_spillover(self, state: Dict[str, Any], new_pnl: float) -> Dict[str, Any]:
        """
        Garante que o PnL injetado no equity acumulado acima de 15k não alavanque lote.
        :param state: dict com {'current_capital': float, 'spillover_reserve': float}
        :param new_pnl: Lucro ou prejuizo do novo trade.
        :return: state recalculado com spillover isolado.
        """
        current_capital = state.get("current_capital", 5000.0) # Base start
        reserve = state.get("spillover_reserve", 0.0)

        # Atualiza o capital
        total_equity = current_capital + reserve + new_pnl

        # Lógica de Spillover (Exaustão do Teto)
        if total_equity > self.MAX_SIZING_CAPITAL:
            new_capital = self.MAX_SIZING_CAPITAL
            new_reserve = total_equity - self.MAX_SIZING_CAPITAL
        else:
            new_capital = total_equity
            new_reserve = 0.0

        # Se houver loss extremo, podemos comer reserva se a diretoria aprovar, 
        # mas a regra matriz é focar no capital exposto.
        if new_capital < 0 and new_reserve > 0:
            deficit = abs(new_capital)
            if new_reserve >= deficit:
                new_reserve -= deficit
                new_capital = 0.0
            else:
                new_capital += new_reserve # Absorve parte
                new_reserve = 0.0

        return {
            "current_capital": round(new_capital, 2),
            "spillover_reserve": round(new_reserve, 2),
            "total_accumulated_equity": round(total_equity, 2),
            "sizing_usage_pct": round((new_capital / self.MAX_SIZING_CAPITAL) * 100, 2)
        }
