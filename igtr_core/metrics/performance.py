import pandas as pd
import numpy as np
from igtr_core.schemas import TradeList

def calculate_performance_metrics(trade_list: TradeList) -> dict:
    trades = trade_list.trades
    if not trades:
        return {
            "total_trades": 0,
            "win_rate": 0.0,
            "profit_factor": 0.0,
            "payoff_ratio": 0.0,
            "sharpe_ratio": 0.0,
            "max_drawdown_r": 0.0,
            "expectancy_r": 0.0,
            "total_pnl_r": 0.0
        }
    
    df = pd.DataFrame([t.model_dump() for t in trades])
    df['is_win'] = df['pnl_r'] > 0
    
    total_trades = len(df)
    wins = df['is_win'].sum()
    win_rate = wins / total_trades
    
    gross_profit_r = df[df['pnl_r'] > 0]['pnl_r'].sum()
    gross_loss_r = abs(df[df['pnl_r'] < 0]['pnl_r'].sum())
    
    profit_factor = gross_profit_r / gross_loss_r if gross_loss_r > 0 else 99.0
    
    avg_win_r = df[df['pnl_r'] > 0]['pnl_r'].mean() if wins > 0 else 0
    avg_loss_r = abs(df[df['pnl_r'] < 0]['pnl_r'].mean()) if (total_trades - wins) > 0 else 0
    
    payoff_ratio = avg_win_r / avg_loss_r if avg_loss_r > 0 else avg_win_r
    
    expectancy_r = df['pnl_r'].mean()
    
    # Drawdown in R
    df['cum_pnl_r'] = df['pnl_r'].cumsum()
    df['peak_r'] = df['cum_pnl_r'].cummax()
    df['dd_r'] = df['peak_r'] - df['cum_pnl_r']
    max_drawdown_r = df['dd_r'].max()
    
    # Pseudo Sharpe (assuming daily trades for simplicity)
    stdev = df['pnl_r'].std()
    sharpe_ratio = (expectancy_r / stdev) * np.sqrt(252) if stdev > 0 else 0
    
    return {
        "total_trades": int(total_trades),
        "win_rate": float(win_rate),
        "profit_factor": float(profit_factor),
        "payoff_ratio": float(payoff_ratio),
        "sharpe_ratio": float(sharpe_ratio),
        "max_drawdown_r": float(max_drawdown_r),
        "expectancy_r": float(expectancy_r),
        "total_pnl_r": float(df['cum_pnl_r'].iloc[-1])
    }
