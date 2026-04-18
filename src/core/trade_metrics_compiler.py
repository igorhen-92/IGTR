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
            return {
                "net_profit": 0, "profit_per_trade": 0, "proj_12m": 0, "winrate": 0,
                "profit_factor": 0, "max_drawdown": 0, "sharpe": 0, "expectancy": 0,
                "robustness": 0, "trades_count": 0
            }
            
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
        exit_dates = []
        
        for t in trades_list:
            pnl = float(t.get("pnl_brl", 0.0))
            total_pnl += pnl
            current_capital += pnl
            exit_time = str(t.get("exit_time", ""))
            exit_dates.append(exit_time)
            pnls.append(pnl)
            
            if pnl > 0:
                wins += 1
                gross_profit += pnl
            else:
                loses += 1
                gross_loss += abs(pnl)
                negative_pnls.append(pnl)
            
            if current_capital > peak_capital: peak_capital = current_capital
            dd = peak_capital - current_capital
            if dd > max_dd_brl:
                max_dd_brl = dd
                max_dd_pct = (dd / peak_capital) * 100 if peak_capital > 0 else 0
        
        trade_count = len(trades_list)
        win_rate = (wins / trade_count) * 100 if trade_count > 0 else 0
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else 99.0
        expectancy = total_pnl / trade_count if trade_count > 0 else 0
        profit_per_trade = expectancy
        
        # Sharpe
        std_pnl = math.sqrt(sum((x - expectancy)**2 for x in pnls) / trade_count) if trade_count > 1 else 0
        sharpe = (expectancy / std_pnl) if std_pnl > 0 else 0
        
        # Robustness (Proxy: 1 - CV)
        cv = (std_pnl / abs(expectancy)) if expectancy != 0 else 1.0
        robustness = max(0, 1 - (cv / 5.0)) # Normalizado
        
        # CAGR (Proj 12m)
        days_covered = len(set([d[:10] for d in exit_dates if d]))
        daily_ret = (total_pnl / initial_capital) / max(1, days_covered)
        proj_12m = ((1 + daily_ret)**252 - 1) * 100

        return {
            "net_profit": round(total_pnl, 2),
            "profit_per_trade": round(profit_per_trade, 2),
            "proj_12m": round(proj_12m, 2),
            "winrate": round(win_rate, 2),
            "profit_factor": round(profit_factor, 2),
            "max_drawdown": round(max_dd_pct, 2),
            "sharpe": round(sharpe, 2),
            "expectancy": round(expectancy, 2),
            "robustness": round(robustness, 2),
            "trades_count": trade_count
        }

    @classmethod
    def compile_is_oos(cls, is_trades, oos_trades, initial_capital=15000.00):
        is_metrics = cls.compile_from_trades(is_trades, initial_capital)
        oos_metrics = cls.compile_from_trades(oos_trades, initial_capital + is_metrics["net_profit"])
        
        # Consistency OOS (Ratio of metrics)
        is_val = is_metrics["expectancy"]
        oos_val = oos_metrics["expectancy"]
        
        consistency = (oos_val / is_val) if is_val > 0 else (0 if oos_val <= 0 else 1)
        
        return {
            "is_metrics": is_metrics,
            "oos_metrics": oos_metrics,
            "consistency_oos": round(consistency, 2),
            "degradation": round(max(0, 1 - consistency) * 100, 2)
        }
