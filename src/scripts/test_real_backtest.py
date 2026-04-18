
from src.core.backtest_engine import BacktestExecutionEngine
from src.core.database_manager import SovereignDatabaseManager

db = SovereignDatabaseManager()
engine = BacktestExecutionEngine(db)

# Testar com PETR4 (visto na auditoria que tem 5760+ candles)
setup_v = {
    "rules_json": {"tp_pct": 0.05, "sl_pct": 0.03}
}

res = engine.run_backtest(setup_v, "PETR4")
print("\n--- RESULTADO TESTE BACKTEST REAL ---")
if "error" in res:
    print(f"❌ ERRO: {res['error']}")
else:
    print(f"Instrumento: {res['instrument']}")
    print(f"Periodo: {res['period']}")
    print(f"Trades IS: {res['is_count']}")
    print(f"Trades OOS: {res['oos_count']}")
    print(f"Resultados: {res['results']}")
