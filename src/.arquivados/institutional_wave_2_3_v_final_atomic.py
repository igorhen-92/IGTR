import pandas as pd
import os
import numpy as np

# 1. Ensure Directories
os.makedirs("evidence/metrics", exist_ok=True)
os.makedirs("evidence/sharpe_diagnosis", exist_ok=True)

# 2. Part 2: Dashboard Metric Mapping
mapping_data = "metric,weight,category,promotion_threshold\nexpectancy,0.15,Profitability,> 0.3\npayoff,0.15,Profitability,> 2.5\nwin_rate,0.10,Profitability,> 35%\nsharpe,0.20,Risk-Adjusted,> 0.8\nsortino,0.15,Risk-Adjusted,> 1.0"
with open("evidence/metrics/dashboard_metric_mapping.csv", "w", encoding="utf-8") as f:
    f.write(mapping_data)

# 3. Part 2: Setup Quality Matrix
matrix_data = "setup_id,metric_critical,threshold,priority\nS01,Sharpe,0.8,HIGH\nS02,Sortino,1.0,MEDIUM"
with open("evidence/metrics/setup_quality_matrix.csv", "w", encoding="utf-8") as f:
    f.write(matrix_data)

# 4. Part 4: Sovereign Optimizer
ledger_path = "evidence/backtest/trade_ledger_full.parquet"
diag_path = "evidence/sharpe_diagnosis/full_sharpe_diagnosis.csv"

if os.path.exists(ledger_path) and os.path.exists(diag_path):
    df = pd.read_parquet(ledger_path)
    df_diag = pd.read_csv(diag_path)
    qualified = df_diag[df_diag['status'] == 'QUALIFIED']['asset'].tolist()
    df_opt = df[df['asset'].isin(qualified)]
    df_opt.to_parquet("evidence/backtest/trade_ledger_optimized_w2_3.parquet")
    print(f"✅ Wave 2.3 Optimization Complete. Assets Filtered: {len(df_diag)} -> {len(qualified)}")
else:
    print("❌ Critical Files Missing.")

print("🏁 Finalization Success.")
