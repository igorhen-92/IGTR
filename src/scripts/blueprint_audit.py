import os
import psycopg2
from dotenv import load_dotenv
import pandas as pd

def run_blueprint_audit():
    load_dotenv(r'C:\Projetos\IGTR\infra\Config\.env')
    db_url = os.getenv('DATABASE_URL')
    
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()
    
    print("\n==================================================")
    print("BLOCO 2 - AUDITORIA REAL DO POSTGRES DO RENDER")
    print("==================================================")
    
    cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';")
    tables = [t[0] for t in cur.fetchall()]
    print(f"1. TABELAS RELEVANTES: {', '.join(tables)}")
    print(f"2. market_bars EXISTS: {'market_bars' in tables}")
    
    cur.execute("SELECT COUNT(*) FROM market_bars;")
    total_bars = cur.fetchone()[0]
    print(f"3. SELECT COUNT(*): {total_bars}")
    
    cur.execute("SELECT MIN(time), MAX(time) FROM market_bars;")
    min_t, max_t = cur.fetchone()
    print(f"4. SELEC MIN(time), MAX(time): {min_t} até {max_t}")
    
    cur.execute("SELECT COUNT(DISTINCT instrument_id) FROM market_bars;")
    dist_inst = cur.fetchone()[0]
    print(f"5. COUNT(DISTINCT instrument_id): {dist_inst}")
    
    cur.execute("SELECT COUNT(*) FROM market_bars WHERE timeframe='1h';")
    tf_1h = cur.fetchone()[0]
    print(f"6. COUNT(*) WHERE timeframe='1h': {tf_1h}")
    
    print("7. 5 LINHAS REAIS (AMOSTRA):")
    cur.execute("SELECT id, instrument_id, time, timeframe, close FROM market_bars LIMIT 5;")
    for r in cur.fetchall():
        print(f"   {r}")
        
    print("\n==================================================")
    print("BLOCO 4 - UNIVERSO / MARKET DATA MATRIX")
    print("==================================================")
    
    query = """
    SELECT i.ticker, COUNT(m.id) as candles, MIN(m.time) as start_time, MAX(m.time) as end_time
    FROM instruments i
    LEFT JOIN market_bars m ON i.id = m.instrument_id
    GROUP BY i.ticker
    ORDER BY i.ticker;
    """
    cur.execute(query)
    rows = cur.fetchall()
    
    ok_count = 0
    fail_count = 0
    print(f"{'TICKER':<10} | {'CANDLES':<10} | {'START':<25} | {'END':<25} | {'STATUS'}")
    print("-" * 80)
    for r in rows:
        ticker, candles, st, end = r
        status = "OK" if candles > 1000 else "FAIL/PARCIAL"
        if status == "OK": ok_count += 1
        else: fail_count += 1
        print(f"{ticker:<10} | {str(candles):<10} | {str(st):<25} | {str(end):<25} | {status}")
        
    print("-" * 80)
    print(f"TOTAL: OK = {ok_count} | FAIL = {fail_count}")

    cur.close()
    conn.close()

if __name__ == "__main__":
    run_blueprint_audit()
