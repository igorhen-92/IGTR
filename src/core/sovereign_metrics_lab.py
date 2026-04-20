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
        
        expectancy = (win_rate * avg_win) - ((1 - win_rate) * avg_loss)
        payoff = avg_win / avg_loss if avg_loss != 0 else 0
        profit_factor = win_trades['pnl'].sum() / abs(loss_trades['pnl'].sum()) if not loss_trades.empty else 999
        
        # 2. Risk & Stability
        daily_returns = pd.Series(equity_curve).pct_change().dropna()
        daily_std = daily_returns.std()
        sharpe = (daily_returns.mean() / daily_std * np.sqrt(252)) if daily_std > 0 else 0
        
        neg_returns = daily_returns[daily_returns < 0]
        sortino = (daily_returns.mean() / neg_returns.std() * np.sqrt(252)) if not neg_returns.empty and neg_returns.std() > 0 else 0
        
        # Deflated Sharpe Ratio Proxy
        n_obs = max(len(daily_returns), 1)
        dsr = sharpe * (1 - (1 / np.sqrt(n_obs)))
        
        # Drawdowns
        equity_series = pd.Series(equity_curve)
        rolling_max = equity_series.cummax()
        drawdowns = (equity_series - rolling_max) / rolling_max
        max_dd = drawdowns.min()
        recovery_factor = total_pnl / abs(max_dd * initial_capital) if max_dd != 0 else 999
        
        # 3. Operational Metrics
        if 'exit_ts' in df.columns and 'entry_ts' in df.columns:
            exit_ts = pd.to_datetime(df['exit_ts'], errors='coerce')
            entry_ts = pd.to_datetime(df['entry_ts'], errors='coerce')
            df['h_time'] = (exit_ts - entry_ts).dt.total_seconds() / 3600.0
            avg_holding_time = df['h_time'].mean()
        else:
            avg_holding_time = 0
        turnover = (df.get('entry_price', 0) * df.get('size', 1)).sum() / initial_capital
        return_on_capital = total_pnl / initial_capital

        # 4. Survivability (Risk of Ruin & Monte Carlo)
        ruin_units = initial_capital / (avg_loss if avg_loss > 0 else 1)
        if win_rate > 0.5:
            risk_of_ruin = ((1 - win_rate) / win_rate) ** min(ruin_units, 100)
        else:
            risk_of_ruin = 1.0
            
        mc_prob_survival = 0.0
        if len(df) > 10:
            returns_array = df['pnl_pct'].values
            mc_success = sum(1 for _ in range(100) if np.random.choice(returns_array, size=len(returns_array), replace=True).sum() > -0.2)
            mc_prob_survival = mc_success / 100.0

        # 5. CPCV Stability Proxy
        cpcv_stability = 0.0
        if len(df) > 15:
            chunks = np.array_split(df['pnl'], 3)
            pf_chunks = [c[c > 0].sum() / abs(c[c <= 0].sum()) if not c[c <= 0].empty else 2.0 for c in chunks]
            cpcv_stability = 1.0 / (1.0 + np.std(pf_chunks))

        # 6. MAE / MFE / Efficiency
        mae = df.get('mae', pd.Series([0])).mean()
        mfe = df.get('mfe', pd.Series([0])).mean()
        entry_eff = mfe / (mfe + abs(mae)) if (mfe + abs(mae)) > 0 else 0
        exit_eff = df['pnl'].mean() / mfe if mfe > 0 else 0
        
        # Degradation IS/OOS
        deg_isoos = 0.0
        if len(df) > 10:
            split_idx = int(len(df) * 0.6)
            is_pf = df.iloc[:split_idx]['pnl'].sum()
            oos_pf = df.iloc[split_idx:]['pnl'].sum()
            if is_pf > 0:
                deg_isoos = max(0.0, (is_pf - oos_pf) / is_pf)

        df['win'] = df['pnl'] > 0
        win_streak = (df['win'] != df['win'].shift()).cumsum()
        max_streak = df.groupby(win_streak)['win'].count().max()

        metrics = {
            "expectancy": round(float(expectancy), 4),
            "payoff": round(float(payoff), 4),
            "win_rate": round(float(win_rate), 4),
            "profit_factor": round(float(profit_factor), 4),
            "sharpe": round(float(sharpe), 4),
            "sortino": round(float(sortino), 4),
            "dsr": round(float(dsr), 4),
            "max_drawdown": round(float(max_dd), 4),
            "recovery_factor": round(float(recovery_factor), 4),
            "retorno_anualizado": round(float(return_on_capital * (252 / max(1, len(daily_returns)))), 4),
            "retorno_sobre_capital": round(float(return_on_capital), 4),
            "avg_holding_time_h": round(float(avg_holding_time), 2),
            "turnover": round(float(turnover), 2),
            "max_streak": int(max_streak),
            "risk_of_ruin": round(float(risk_of_ruin), 4),
            "mc_survivability": round(float(mc_prob_survival), 4),
            "cpcv_stability": round(float(cpcv_stability), 4),
            "mae": round(float(mae), 4),
            "mfe": round(float(mfe), 4),
            "entry_eff": round(float(entry_eff), 4),
            "exit_eff": round(float(exit_eff), 4),
            "deg_isoos": round(float(deg_isoos), 4),
            "total_pnl": round(float(total_pnl), 2),
            "trades_count": int(len(df))
        }
        
        return metrics
