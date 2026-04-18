
import os
import json
from dotenv import load_dotenv
load_dotenv()
from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text

db = SovereignDatabaseManager()
session = db.get_session()

print('--- AUDITORIA DE DADOS PARA BACKTEST REAL ---')

# 1. Verificar Market Bars
try:
    res = session.execute(text("SELECT instrument_id, count(*) FROM market_bars GROUP BY instrument_id LIMIT 20")).fetchall()
    print("\n[Market Bars por Ativo]:")
    for r in res:
        print(f" - {r[0]}: {r[1]} candles")
except Exception as e:
    print(f"Erro ao ler market_bars: {e}")

# 2. Verificar Setups Ativos
try:
    res = session.execute(text("SELECT s.setup_code, sv.version, sv.status FROM setup_versions sv JOIN setups s ON sv.setup_id = s.id WHERE s.ativo = True")).fetchall()
    print("\n[Setups Ativos no Banco]:")
    for r in res:
        print(f" - {r[0]} ({r[1]}) Status: {r[2]}")
except Exception as e:
    print(f"Erro ao ler setups: {e}")

# 3. Verificar Período Disponível
try:
    res = session.execute(text("SELECT min(timestamp), max(timestamp) FROM market_bars")).fetchone()
    print(f"\n[Cobertura Temporal]: {res[0]} ate {res[1]}")
except Exception as e:
    print(f"Erro ao ler cobertura: {e}")

session.close()
print('\n--- FIM DA AUDITORIA ---')
