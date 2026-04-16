import os
import time
import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime, timezone
from dotenv import load_dotenv
import pandas as pd
import yfinance as yf

import sys
sys.path.append(os.getcwd())

from src.core.universe import INSTITUTIONAL_UNIVERSE_68

def run_backfill():
    dotenv_path = r'C:\Projetos\IGTR\infra\Config\.env'
    load_dotenv(dotenv_path)
    db_url = os.getenv('DATABASE_URL')
    
    if not db_url:
        print("[ERROR] DATABASE_URL não encontrada.")
        return

    print("=== INICIANDO BACKFILL DIRETO (D-730, 1h) NO POSTGRES ===")
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()
    
    # 1. Auto-limpeza
    print("\n[1] Executando auto-limpeza (dados < D-730)...")
    cur.execute("DELETE FROM market_bars WHERE time < NOW() - INTERVAL '730 days';")
    print(f"    -> Removidas {cur.rowcount} barras antigas.")
    
    # 2. Registrar/Garantir Ativos (instruments)
    print("\n[2] Resolvendo IDs dos 68 ativos...")
    instrument_map = {}
    for ticker in INSTITUTIONAL_UNIVERSE_68:
        cur.execute("SELECT id FROM instruments WHERE ticker = %s;", (ticker,))
        row = cur.fetchone()
        if not row:
            # Assumindo schema basico
            cur.execute("INSERT INTO instruments (ticker, asset_class) VALUES (%s, 'STOCKS') RETURNING id;", (ticker,))
            inst_id = cur.fetchone()[0]
        else:
            inst_id = row[0]
        instrument_map[ticker] = inst_id
    conn.commit()
    print(f"    -> Resolvidos {len(instrument_map)} IDs.")

    # 3. Download e Insercao
    print("\n[3] Buscando Histórico Real (D-730, 1h) via YFinance...")
    total_bars = 0
    now = datetime.now(timezone.utc)
    
    query = """
    INSERT INTO market_bars (instrument_id, time, timeframe, open, high, low, close, volume, source, created_at, updated_at)
    VALUES %s
    ON CONFLICT (instrument_id, time, timeframe) DO UPDATE SET
        open = EXCLUDED.open,
        high = EXCLUDED.high,
        low = EXCLUDED.low,
        close = EXCLUDED.close,
        volume = EXCLUDED.volume,
        updated_at = EXCLUDED.updated_at;
    """

    for ticker in INSTITUTIONAL_UNIVERSE_68:
        yf_ticker = f"{ticker}.SA"
        inst_id = instrument_map[ticker]
        print(f"    -> [{ticker:<6}] Baixando... ", end="", flush=True)
        
        try:
            ticker_obj = yf.Ticker(yf_ticker)
            df = ticker_obj.history(period="730d", interval="1h", auto_adjust=False)
            
            if df is None or df.empty:
                print("VAZIO.")
                continue

            records = []
            for idx, row in df.iterrows():
                # Yfinance datetime index is pandas tz-aware
                ts = idx.to_pydatetime().astimezone(timezone.utc)
                
                records.append((
                    inst_id,
                    ts,
                    '1h',
                    float(row['Open']),
                    float(row['High']),
                    float(row['Low']),
                    float(row['Close']),
                    float(row['Volume']),
                    'pg_direct',
                    now,
                    now
                ))
                
            if records:
                execute_values(cur, query, records)
                conn.commit()
                total_bars += len(records)
                print(f"OK ({len(records)} barras upserted)")
            else:
                print("FALHA NA EXTRACAO DE REGISTROS.")
                
        except Exception as e:
            print(f"ERRO: {e}")
            conn.rollback()

        # Resfriamento pra não tomar block por API requests (importante para 68 requests seguidas)
        time.sleep(2.5)

    print(f"\n=== BACKFILL CONCLUIDO ===")
    print(f"   -> Foram injetadas/atualizadas {total_bars} velas históricas de 1 hora na tabela market_bars.")
    
    cur.close()
    conn.close()

if __name__ == "__main__":
    run_backfill()
