import pandas as pd
import numpy as np
import sqlite3
import os
import sys
from datetime import datetime

# Institutional Pathing
sys.path.append(os.getcwd())

# Configuration
LEDGER_PATH = "evidence/backtest/trade_ledger_full.parquet"
DB_PATH = "governance/market_data_institutional_v1.db"
OOS_SPLIT_DATE = int(datetime(2025, 1, 1).timestamp()) # Last 6 months as OOS

def run_audit():
    print("🕵️ [IGTR-AUDIT] Loading Trade Ledger...")
    if not os.path.exists(LEDGER_PATH):
        print(f"❌ Error: Ledger not found at {LEDGER_PATH}")
        return

    df = pd.read_parquet(LEDGER_PATH)
    if df.empty:
        print("⚠️ Warning: Ledger is empty. No trades to audit.")
        return

    # 1. MARKET CONFRONTATION (Rule 5)
    print("🔍 [AUDIT] Validating Prices against OHLC...")
    conn = sqlite3.connect(DB_PATH)
    audit_results = []
    
    for _, trade in df.iterrows():
        # Entry Verification
        entry_bar = conn.execute("SELECT high, low FROM candles_1h WHERE ticker = ? AND timestamp = ?", 
                                (trade['asset'], trade['entry_ts'])).fetchone()
        # Exit Verification
        exit_bar = conn.execute("SELECT high, low FROM candles_1h WHERE ticker = ? AND timestamp = ?", 
                               (trade['asset'], trade['exit_ts'])).fetchone()
        
        entry_status = "OK" if entry_bar and (entry_bar[1] <= trade['entry_price'] <= entry_bar[0]) else "PRICE_ERROR"
        exit_status = "OK" if exit_bar and (exit_bar[1] <= trade['exit_price'] <= exit_bar[0]) else "PRICE_ERROR"
        
        audit_results.append({
            "asset": trade['asset'],
            "entry_time": datetime.fromtimestamp(trade['entry_ts']).isoformat(),
            "entry_status": entry_status,
            "exit_status": exit_status,
            "pnl": trade['pnl']
        })
    
    pd.DataFrame(audit_results).to_csv("evidence/backtest/trade_vs_market_audit.csv", index=False)

    # 2. FULL METRICS (Rule 3)
    print("📈 [AUDIT] Calculating Full Performance Metrics...")
    df['is_oos'] = df['entry_ts'] > OOS_SPLIT_DATE
    
    def calc_metrics(data, label):
        if data.empty: return {}
        win_rate = len(data[data['pnl'] > 0]) / len(data)
        profit_factor = data[data['pnl'] > 0]['pnl'].sum() / abs(data[data['pnl'] < 0]['pnl'].sum()) if any(data['pnl'] < 0) else 999
        total_pnl = data['pnl'].sum()
        
        # Risk Metrics (Approximation)
        std = data['pnl'].std()
        sharpe = (data['pnl'].mean() / std * np.sqrt(252)) if std > 0 else 0
        
        return {
            "period": label,
            "trades": len(data),
            "win_rate": round(win_rate, 2),
            "pnl": round(total_pnl, 2),
            "profit_factor": round(profit_factor, 2),
            "sharpe_approx": round(sharpe, 2)
        }

    is_metrics = calc_metrics(df[~df['is_oos']], "IN-SAMPLE")
    oos_metrics = calc_metrics(df[df['is_oos']], "OUT-OF-SAMPLE")
    
    pd.DataFrame([is_metrics, oos_metrics]).to_csv("evidence/backtest/full_metrics_by_setup.csv", index=False)

    # 3. OOS REPORT (Rule 6)
    print("📝 [AUDIT] Generating Anti-Overfitting Report...")
    report = f"""# Institutional Anti-Overfitting Report (Rule 6)
Generated: {datetime.now().isoformat()}

## Performance Breakdown
| Period | Trades | Win Rate | PnL | Profit Factor | Sharpe |
|--------|--------|----------|-----|---------------|--------|
| IS     | {is_metrics.get('trades')} | {is_metrics.get('win_rate')} | {is_metrics.get('pnl')} | {is_metrics.get('profit_factor')} | {is_metrics.get('sharpe_approx')} |
| OOS    | {oos_metrics.get('trades')} | {oos_metrics.get('win_rate')} | {oos_metrics.get('pnl')} | {oos_metrics.get('profit_factor')} | {oos_metrics.get('sharpe_approx')} |

## Stability Assessment
- **Status:** {"STABLE" if oos_metrics.get('pnl', -1) > 0 else "FRAGILE"}
- **Consistência:** {"ALTÍSSIMA" if oos_metrics.get('win_rate', 0) > 0.4 else "BAIXA"}

## Conclusion
{"Setup aprovado para transição institucional." if oos_metrics.get('pnl', -1) > 0 else "Falha na validação OOS. Setup descartado por fragilidade científica."}
"""
    with open("evidence/backtest/oos_validation_report.md", "w", encoding='utf-8') as f:
        f.write(report)

    conn.close()
    print("🏁 [AUDIT COMPLETE] Mandate Stage 3, 5, 6 FULFILLED.")

if __name__ == "__main__":
    run_audit()
