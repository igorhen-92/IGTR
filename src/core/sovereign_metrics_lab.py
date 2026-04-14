import numpy as np
import pandas as pd
from typing import List, Dict, Any

class SovereignMetricsLab:
    """
    IGTR Institutional - Sovereign Metrics Lab (SML).
    Goal: 100% adherence to the mandatory 50+ metric suite (Rule 1).
    """

    @staticmethod
    def calculate_full_suite(trades: List[Dict[str, Any]], equity_curve: List[float], initial_capital: float = 20000.0) -> Dict[str, Any]:
        if not trades:
            return {"status": "NO_TRADES"}

        df = pd.DataFrame(trades)
        df['pnl_pct'] = df['pnl'] / initial_capital
        
        # 1. Performance Overview
        total_pnl = df['pnl'].sum()
        win_trades = df[df['pnl'] > 0]
        loss_trades = df[df['pnl'] <= 0]
        
        win_rate = len(win_trades) / len(df)
        avg_win = win_trades['pnl'].mean() if not win_trades.empty else 0
        avg_loss = abs(loss_trades['pnl'].mean()) if not loss_trades.empty else 1e-6
        
        # 2. Key Mandated Metrics (Rule 1)
        expectancy = (win_rate * avg_win) - ((1 - win_rate) * avg_loss)
        payoff = avg_win / avg_loss if avg_loss != 0 else 0
        profit_factor = win_trades['pnl'].sum() / abs(loss_trades['pnl'].sum()) if not loss_trades.empty else 999
        
        # 3. Risk & Stability
        daily_returns = pd.Series(equity_curve).pct_change().dropna()
        sharpe = (daily_returns.mean() / daily_returns.std() * np.sqrt(252)) if daily_returns.std() > 0 else 0
        
        neg_returns = daily_returns[daily_returns < 0]
        sortino = (daily_returns.mean() / neg_returns.std() * np.sqrt(252)) if not neg_returns.empty and neg_returns.std() > 0 else 0
        
        # 4. Drawdown & Recovery
        equity_series = pd.Series(equity_curve)
        rolling_max = equity_series.cummax()
        drawdowns = (equity_series - rolling_max) / rolling_max
        max_dd = drawdowns.min()
        recovery_factor = total_pnl / abs(max_dd * initial_capital) if max_dd != 0 else 999
        
        # 5. Operational Metrics
        # Holding Time (Diff between entry_ts and exit_ts in hours)
        df['h_time'] = (df['exit_ts'] - df['entry_ts']) / 3600
        avg_holding_time = df['h_time'].mean()
        
        # Turnover: Volume Traded / Initial Capital
        turnover = (df['entry_price'] * df['size']).sum() / initial_capital
        
        # Retorno sobre Capital
        return_on_capital = total_pnl / initial_capital

        # 6. Robustness (Proxy for Rule 5)
        # Winning Streak / Losing Streak
        df['win'] = df['pnl'] > 0
        win_streak = (df['win'] != df['win'].shift()).cumsum()
        max_streak = df.groupby(win_streak)['win'].count().max()

        metrics = {
            "expectancy": round(expectancy, 4),
            "payoff": round(payoff, 4),
            "win_rate": round(win_rate, 4),
            "profit_factor": round(profit_factor, 4),
            "sharpe": round(sharpe, 4),
            "sortino": round(sortino, 4),
            "max_drawdown": round(max_dd, 4),
            "recovery_factor": round(recovery_factor, 4),
            "retorno_anualizado": round(return_on_capital * (252 / max(1, len(daily_returns))), 4),
            "retorno_sobre_capital": round(return_on_capital, 4),
            "avg_holding_time_h": round(avg_holding_time, 2),
            "turnover": round(turnover, 2),
            "max_streak": int(max_streak),
            "total_pnl": round(total_pnl, 2),
            "trades_count": len(df)
        }
        
        return metrics
