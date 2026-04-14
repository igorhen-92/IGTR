import pandas as pd
import numpy as np
import os
from typing import Dict, Any, List

class InstitutionalSharpeDiagnostic:
    """
    ISA v5.0: Sharpe Diagnostic Engine.
    Mandated by Part 1: Diagnostic del Sharpe Ruim.
    """

    def __init__(self, ledger_path: str = "evidence/backtest/trade_ledger_full.parquet"):
        self.ledger_path = ledger_path

    def run_diagnosis(self):
        if not os.path.exists(self.ledger_path):
            print(f"❌ [ISA-v5] Trade Ledger not found at {self.ledger_path}")
            return

        df = pd.read_parquet(self.ledger_path)
        print(f"📡 [ISA-v5] Analyzing {len(df)} verified trades for Quality Optimization...")

        # Asset-level aggregation
        diagnosis = []
        for asset in df['asset'].unique():
            asset_trades = df[df['asset'] == asset]
            metrics = self.calculate_asset_metrics(asset, asset_trades)
            diagnosis.append(metrics)

        # Global-level aggregation
        global_metrics = self.calculate_asset_metrics("GLOBAL_PORTFOLIO", df)
        diagnosis.append(global_metrics)

        # Output to mandated file
        df_diag = pd.DataFrame(diagnosis)
        os.makedirs("evidence/sharpe_diagnosis", exist_ok=True)
        df_diag.to_csv("evidence/sharpe_diagnosis/full_sharpe_diagnosis.csv", index=False)
        print("🏆 [ISA-v5] Sharpe Diagnosis Complete. Saved to evidence/sharpe_diagnosis/full_sharpe_diagnosis.csv")

    def calculate_asset_metrics(self, label: str, trades: pd.DataFrame) -> Dict[str, Any]:
        """Calculates the 15+ mandated institutional metrics."""
        if trades.empty:
            return {"asset": label, "status": "NO_TRADES"}

        # Return series (proxy for daily returns since we have exit/entry ts)
        pnl_series = trades['pnl']
        initial_cap = 20000.0 # Mandated Part 7
        
        # 1. Performance Overview
        total_pnl = pnl_series.sum()
        win_trades = trades[trades['pnl'] > 0]
        loss_trades = trades[trades['pnl'] <= 0]
        
        win_rate = len(win_trades) / len(trades)
        avg_win = win_trades['pnl'].mean() if not win_trades.empty else 0
        avg_loss = abs(loss_trades['pnl'].mean()) if not loss_trades.empty else 1e-6
        
        # 2. Mandated Part 1 Metrics
        expectancy = (win_rate * avg_win) - ((1 - win_rate) * avg_loss)
        payoff = avg_win / avg_loss if avg_loss != 0 else 0
        profit_factor = win_trades['pnl'].sum() / abs(loss_trades['pnl'].sum()) if not loss_trades.empty else 0
        
        # 3. Risk (Sharpe/Sortino)
        # Using trade PnL as periodic returns proxy
        returns = pnl_series / (initial_cap / len(trades.asset.unique())) 
        sharpe = (returns.mean() / returns.std() * np.sqrt(252)) if returns.std() > 0 else 0
        
        neg_returns = returns[returns < 0]
        sortino = (returns.mean() / neg_returns.std() * np.sqrt(252)) if not neg_returns.empty and neg_returns.std() > 0 else 0
        
        # 4. Drawdown
        equity = pnl_series.cumsum() + initial_cap
        rolling_max = equity.cummax()
        drawdown = (equity - rolling_max) / rolling_max
        max_dd = drawdown.min()
        recovery = total_pnl / abs(max_dd * initial_cap) if max_dd != 0 else 0
        
        # 5. Volatility & operational
        volatility = returns.std() * np.sqrt(252)
        avg_holding = (trades['exit_ts'] - trades['entry_ts']).mean() / 3600 # hours
        freq = len(trades) / 730 # trades per day (approx 2 years)
        
        return {
            "asset": label,
            "sharpe": round(sharpe, 4),
            "sortino": round(sortino, 4),
            "max_dd": round(max_dd, 4),
            "recovery": round(recovery, 4),
            "expectancy": round(expectancy, 4),
            "payoff": round(payoff, 4),
            "win_rate": round(win_rate, 4),
            "profit_factor": round(profit_factor, 4),
            "retorno_cap": round(total_pnl / initial_cap, 4),
            "volatility": round(volatility, 4),
            "avg_holding_h": round(avg_holding, 2),
            "trade_freq_day": round(freq, 2),
            "total_pnl": round(total_pnl, 2),
            "status": "QUALIFIED" if sharpe > 0.5 else "REJECTED_BAD_SHARPE"
        }

if __name__ == "__main__":
    diag = InstitutionalSharpeDiagnostic()
    diag.run_diagnosis()
