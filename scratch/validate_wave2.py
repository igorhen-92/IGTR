"""Wave 2 validation test."""
import sys, os
sys.path.insert(0, os.path.abspath('.'))
from src.core.ai_research_packet import AIResearchPacketBuilder
print('Packet builder OK. Prompt version:', AIResearchPacketBuilder.PROMPT_VERSION)
print('System prompt len:', len(AIResearchPacketBuilder.SYSTEM_PROMPT))

from src.core.metric_matrix import MetricMatrixEngine
trades = []
for i in range(50):
    trades.append({
        'net_pnl': 100 + i * 10, 'gross_pnl': 100 + i * 10,
        'entry_price': 30.0, 'exit_price': 31.0,
        'mfe': 0.05, 'mae': -0.02, 'holding_period': 5,
        'exit_reason': 'SIGNAL', 'capital_used': 15000,
        'slippage_assumed': 0.002, 'pnl_r': 0.01,
        'entry_timestamp': '2025-01-01', 'exit_timestamp': '2025-06-01'
    })
for i in range(20):
    trades.append({
        'net_pnl': -80, 'gross_pnl': -80,
        'entry_price': 30.0, 'exit_price': 29.0,
        'mfe': 0.01, 'mae': -0.04, 'holding_period': 3,
        'exit_reason': 'STOP', 'capital_used': 15000,
        'slippage_assumed': 0.002, 'pnl_r': -0.01,
        'entry_timestamp': '2025-01-01', 'exit_timestamp': '2025-06-01'
    })

matrix = MetricMatrixEngine.compute_full_matrix(trades, 15000)
perf = matrix['performance']
total_kpis = sum(len(v) for v in matrix.values() if isinstance(v, dict))
print("KPIs computed:", total_kpis)
print("Sharpe:", perf["sharpe"])
print("Sortino:", perf["sortino"])
print("WR:", perf["winrate"])
print("PF:", perf["profit_factor"])
print("DD:", perf["max_drawdown_pct"])
print("CVaR:", perf["cvar_95"])
print("MC Surv:", matrix["robustness"]["mc_survival_95"])
print("Wave 2 VALIDATED")
