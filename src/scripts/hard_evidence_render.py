"""
IGTR HARD EVIDENCE AUDIT - Execucao bruta contra Render Postgres.
Sem narrativa. Apenas SQL bruto e saida real.
"""
import os
import psycopg2
from dotenv import load_dotenv

def run():
    load_dotenv(r'C:\Projetos\IGTR\infra\Config\.env')
    load_dotenv('.env')
    db_url = os.getenv('DATABASE_URL')
    if not db_url:
        print("[FATAL] DATABASE_URL nao encontrada.")
        return

    conn = psycopg2.connect(db_url)
    cur = conn.cursor()

    queries = [
        ("BLOCO 2A: SCHEMA ingest_runs",
         "SELECT column_name, data_type FROM information_schema.columns WHERE table_name = 'ingest_runs' ORDER BY ordinal_position;"),

        ("BLOCO 2B: COUNT market_bars",
         "SELECT COUNT(*) FROM market_bars;"),

        ("BLOCO 2C: MIN/MAX time market_bars",
         "SELECT MIN(time), MAX(time) FROM market_bars;"),

        ("BLOCO 2D: DISTINCT instruments in market_bars",
         "SELECT COUNT(DISTINCT instrument_id) FROM market_bars;"),

        ("BLOCO 2E: COUNT ingest_runs",
         "SELECT COUNT(*) FROM ingest_runs;"),

        ("BLOCO 2F: TAIL ingest_runs (5 rows)",
         "SELECT * FROM ingest_runs ORDER BY id DESC LIMIT 5;"),

        ("BLOCO 2G: TAIL market_bars (5 rows)",
         "SELECT instrument_id, time, timeframe, open, high, low, close, volume, source FROM market_bars ORDER BY time DESC LIMIT 5;"),

        ("BLOCO 3A: decision_runs (5 rows)",
         "SELECT * FROM decision_runs ORDER BY id DESC LIMIT 5;"),

        ("BLOCO 3B: decisions (5 rows)",
         "SELECT * FROM decisions ORDER BY id DESC LIMIT 5;"),

        ("BLOCO 3C: ranking_snapshots (5 rows)",
         "SELECT * FROM ranking_snapshots ORDER BY id DESC LIMIT 5;"),

        ("BLOCO 3D: report_snapshots (5 rows)",
         "SELECT * FROM report_snapshots ORDER BY id DESC LIMIT 5;"),

        ("BLOCO 3E: telegram_deliveries (5 rows)",
         "SELECT * FROM telegram_deliveries ORDER BY id DESC LIMIT 5;"),

        ("BLOCO 3F: positions (5 rows)",
         "SELECT * FROM positions ORDER BY id DESC LIMIT 5;"),

        ("BLOCO 3G: closed_trades (5 rows)",
         "SELECT * FROM closed_trades ORDER BY id DESC LIMIT 5;"),

        ("BLOCO 3H: test_runs (5 rows)",
         "SELECT * FROM test_runs ORDER BY id DESC LIMIT 5;"),

        ("BLOCO 3I: validation_reports (5 rows)",
         "SELECT * FROM validation_reports ORDER BY id DESC LIMIT 5;"),

        ("BLOCO EXTRA: setups COUNT",
         "SELECT COUNT(*) FROM setups;"),

        ("BLOCO EXTRA: setup_versions COUNT",
         "SELECT COUNT(*) FROM setup_versions;"),

        ("BLOCO EXTRA: setup_metrics COUNT",
         "SELECT COUNT(*) FROM setup_metrics;"),

        ("BLOCO EXTRA: governance_decisions COUNT",
         "SELECT COUNT(*) FROM governance_decisions;"),

        ("BLOCO EXTRA: system_changes_log COUNT",
         "SELECT COUNT(*) FROM system_changes_log;"),

        ("BLOCO EXTRA: evolution_waves COUNT",
         "SELECT COUNT(*) FROM evolution_waves;"),

        ("BLOCO EXTRA: evolution_variants COUNT",
         "SELECT COUNT(*) FROM evolution_variants;"),

        ("BLOCO EXTRA: ALL TABLES in public schema",
         "SELECT table_name FROM information_schema.tables WHERE table_schema='public' ORDER BY table_name;"),
    ]

    for label, sql in queries:
        print(f"\n{'='*60}")
        print(f"  {label}")
        print(f"  SQL: {sql}")
        print(f"{'='*60}")
        try:
            cur.execute(sql)
            cols = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
            print(f"  COLUMNS: {cols}")
            print(f"  ROWS RETURNED: {len(rows)}")
            for i, row in enumerate(rows):
                print(f"  [{i}] {row}")
        except Exception as e:
            print(f"  [ERROR] {e}")
            conn.rollback()

    cur.close()
    conn.close()
    print(f"\n{'='*60}")
    print("  HARD EVIDENCE AUDIT COMPLETE")
    print(f"{'='*60}")

if __name__ == "__main__":
    run()
