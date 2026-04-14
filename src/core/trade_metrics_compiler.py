import datetime
import math
from collections import defaultdict

class TradeMetricsCompiler:
    """
    IGTR Institutional Metrics Compiler - V18.0 (Hardened).
    Fulfillment of Wave 4.1 B2.3 Metric Contract Expansion.
    """
    
    @staticmethod
    def compile_from_trades(trades_list, initial_capital=15000.00):
        if not trades_list or len(trades_list) == 0:
            raise ValueError("Trades list vazia. Bloqueio Institucional.")
            
        total_pnl = 0.0
        wins = 0
        loses = 0
        gross_profit = 0.0
        gross_loss = 0.0
        peak_capital = initial_capital
        current_capital = initial_capital
        max_dd_brl = 0.0
        max_dd_pct = 0.0
        
        pnls = []
        negative_pnls = []
        equity_curve = []
        exit_dates = []
        
        # Agregadores de Regime e IA
        regimes_data = defaultdict(lambda: {"pnl": 0.0, "trades": 0, "wins": 0})
        correct_regime_calls = 0 # IA Adherence
        
        for t in trades_list:
            pnl = float(t.get("pnl_brl", 0.0))
            total_pnl += pnl
            current_capital += pnl
            exit_time = t.get("exit_time", "")
            exit_dates.append(exit_time)
            pnls.append(pnl)
            
            # Global
            if pnl > 0:
                wins += 1
                gross_profit += pnl
            else:
                loses += 1
                gross_loss += abs(pnl)
                negative_pnls.append(pnl)
            
            # Regime & AI Adherence
            actual_regime = t.get("regime_actual", "lateral")
            expected_regime = t.get("regime_expected", "lateral")
            if actual_regime == expected_regime:
                correct_regime_calls += 1
            
            rd = regimes_data[actual_regime]
            rd["pnl"] += pnl
            rd["trades"] += 1
            if pnl > 0: rd["wins"] += 1
            
            # Drawdown
            if current_capital > peak_capital: peak_capital = current_capital
            dd = peak_capital - current_capital
            if dd > max_dd_brl:
                max_dd_brl = dd
                max_dd_pct = (dd / peak_capital) * 100 if peak_capital > 0 else 0
            
            equity_curve.append(round(current_capital, 2))

        # Métricas Consolidadas
        trade_count = len(trades_list)
        win_rate = (wins / trade_count) * 100 if trade_count > 0 else 0
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else 99.0
        expectancy = total_pnl / trade_count if trade_count > 0 else 0
        
        # Standard Dev & Sharpe/Sortino
        mean_pnl = expectancy
        std_pnl = math.sqrt(sum((x - mean_pnl)**2 for x in pnls) / trade_count) if trade_count > 1 else 0
        sharpe = (expectancy / std_pnl) if std_pnl > 0 else 0
        
        downside_std = math.sqrt(sum(x**2 for x in negative_pnls) / len(negative_pnls)) if negative_pnls else 0
        sortino = (expectancy / downside_std) if downside_std > 0 else 0
        
        # Wave 4.1 New Metrics
        regime_adherence = correct_regime_calls / trade_count if trade_count > 0 else 0
        
        # CAGR Estimado (Projetado p/ 252 pregões)
        days_covered = len(set([d[:10] for d in exit_dates if d]))
        daily_ret = (total_pnl / initial_capital) / max(1, days_covered)
        cagr_est = ((1 + daily_ret)**252 - 1) * 100

        return {
            "SHARPE_RATIO": round(sharpe, 2),
            "SORTINO_RATIO": round(sortino, 2),
            "EXPECTANCY": round(expectancy, 2),
            "MAX_DRAWDOWN_REL": round(max_dd_pct, 2),
            "CAGR_EST": round(cagr_est, 2),
            "WIN_RATE": round(win_rate, 2),
            "PROFIT_FACTOR": round(profit_factor, 2),
            "TRADES_COUNT": trade_count,
            "REGIME_ADHERENCE": round(regime_adherence, 2),
            "NET_PROFIT": round(total_pnl, 2),
            "EQUITY_CURVE": equity_curve
        }
