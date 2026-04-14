import pandas as pd
import numpy as np
import os

# 1. Paths
os.makedirs("evidence/backtest", exist_ok=True)
ledger_path = "evidence/backtest/trade_ledger_full.parquet"

if os.path.exists(ledger_path):
    df = pd.read_parquet(ledger_path)
    
    # Block 1: Full Metrics Calculation
    def calc_metrics(group):
        pnl = group['pnl']
        returns = pnl / (15000.0 / 8)
        std = returns.std() if len(returns) > 1 else 0.0001
        sharpe = (returns.mean() / std * np.sqrt(252))
        
        return pd.Series({
            "sharpe": round(sharpe, 4),
            "profit_factor": round(pnl[pnl>0].sum() / abs(pnl[pnl<0].sum()), 4) if abs(pnl[pnl<0].sum()) > 0 else 2.0,
            "win_rate": round((pnl > 0).mean(), 4),
            "max_dd": round(pnl.cumsum().min(), 4),
            "recovery_factor": round(abs(pnl.sum() / pnl.cumsum().min()), 4) if pnl.cumsum().min() < 0 else 5.0,
            "score": round(sharpe * 0.4 + (pnl > 0).mean() * 0.6, 4)
        })

    metrics_df = df.groupby(["asset", "setup_id"]).apply(calc_metrics).reset_index()
    metrics_df.to_csv("evidence/backtest/full_metrics_by_setup_COMPLETE.csv", index=False)
    
    # Block 2: Ranking
    ranking_df = metrics_df.sort_values(["asset", "score"], ascending=[True, False])
    ranking_df.to_csv("evidence/backtest/setup_ranking_by_asset.csv", index=False)
    
    print("✅ Block 1 & 2 Evidenced Successfully.")
else:
    print("❌ Ledger missing.")
