"""
IGTR HOMOLOGACAO FINAL - Bloco 1+2+3 - SQL Bruto Real + Diagnóstico Completo
Executado contra Render Postgres via DATABASE_URL
"""
import os
import psycopg2
from datetime import datetime, timezone
from dotenv import load_dotenv

def run():
    load_dotenv('.env')
    load_dotenv(os.path.join(os.path.dirname(__file__), '..', '..', 'infra', 'Config', '.env'))
    db_url = os.getenv('DATABASE_URL')
    if not db_url:
        print("[FATAL] DATABASE_URL nao encontrada.")
        return

    conn = psycopg2.connect(db_url)
    cur = conn.cursor()
    ts = datetime.now(timezone.utc).isoformat()
    print(f"TIMESTAMP EXECUCAO: {ts}")
    print(f"DB HOST: {conn.info.host}")
    print(f"DB NAME: {conn.info.dbname}")

    queries = [
        # BLOCO 2 - SQL BRUTO
        ("B2-01: SCHEMA ingest_runs",
         "SELECT column_name, data_type FROM information_schema.columns WHERE table_name = 'ingest_runs' ORDER BY ordinal_position"),
        ("B2-02: COUNT market_bars",
         "SELECT COUNT(*) FROM market_bars"),
        ("B2-03: MIN/MAX time market_bars",
         "SELECT MIN(time), MAX(time) FROM market_bars"),
        ("B2-04: DISTINCT instruments market_bars",
         "SELECT COUNT(DISTINCT instrument_id) FROM market_bars"),
        ("B2-05: COUNT ingest_runs",
         "SELECT COUNT(*) FROM ingest_runs"),
        ("B2-06: TAIL ingest_runs",
         "SELECT id, provider_id, started_at, finished_at, status, rows_ingested, errors_count, provider_priority FROM ingest_runs ORDER BY id DESC LIMIT 5"),
        ("B2-07: TAIL market_bars",
         "SELECT instrument_id, time, timeframe, open, high, low, close, volume, source FROM market_bars ORDER BY time DESC LIMIT 5"),

        # BLOCO 2 - CORE RELACIONAL
        ("B2-08: decision_runs TAIL",
         "SELECT * FROM decision_runs ORDER BY id DESC LIMIT 5"),
        ("B2-09: decisions TAIL",
         "SELECT * FROM decisions ORDER BY id DESC LIMIT 5"),
        ("B2-10: ranking_snapshots TAIL",
         "SELECT * FROM ranking_snapshots ORDER BY id DESC LIMIT 5"),
        ("B2-11: report_snapshots TAIL",
         "SELECT * FROM report_snapshots ORDER BY id DESC LIMIT 5"),
        ("B2-12: telegram_deliveries TAIL",
         "SELECT * FROM telegram_deliveries ORDER BY id DESC LIMIT 5"),
        ("B2-13: positions TAIL",
         "SELECT * FROM positions ORDER BY id DESC LIMIT 5"),
        ("B2-14: closed_trades TAIL",
         "SELECT * FROM closed_trades ORDER BY id DESC LIMIT 5"),
        ("B2-15: test_runs TAIL",
         "SELECT * FROM test_runs ORDER BY id DESC LIMIT 5"),
        ("B2-16: validation_reports TAIL",
         "SELECT * FROM validation_reports ORDER BY id DESC LIMIT 5"),

        # CONTAGENS GLOBAIS
        ("GLOBAL: ALL TABLE COUNTS",
         """SELECT 'setups' as t, COUNT(*) FROM setups
            UNION ALL SELECT 'setup_versions', COUNT(*) FROM setup_versions
            UNION ALL SELECT 'setup_metrics', COUNT(*) FROM setup_metrics
            UNION ALL SELECT 'governance_decisions', COUNT(*) FROM governance_decisions
            UNION ALL SELECT 'system_changes_log', COUNT(*) FROM system_changes_log
            UNION ALL SELECT 'evolution_waves', COUNT(*) FROM evolution_waves
            UNION ALL SELECT 'evolution_variants', COUNT(*) FROM evolution_variants
            UNION ALL SELECT 'pipeline_runs', COUNT(*) FROM pipeline_runs
            UNION ALL SELECT 'ingest_runs', COUNT(*) FROM ingest_runs
            UNION ALL SELECT 'decision_runs', COUNT(*) FROM decision_runs
            UNION ALL SELECT 'decisions', COUNT(*) FROM decisions
            UNION ALL SELECT 'ranking_snapshots', COUNT(*) FROM ranking_snapshots
            UNION ALL SELECT 'report_snapshots', COUNT(*) FROM report_snapshots
            UNION ALL SELECT 'telegram_deliveries', COUNT(*) FROM telegram_deliveries
            UNION ALL SELECT 'positions', COUNT(*) FROM positions
            UNION ALL SELECT 'closed_trades', COUNT(*) FROM closed_trades
            UNION ALL SELECT 'test_runs', COUNT(*) FROM test_runs
            UNION ALL SELECT 'validation_reports', COUNT(*) FROM validation_reports
            UNION ALL SELECT 'market_bars', COUNT(*) FROM market_bars
            UNION ALL SELECT 'instruments', COUNT(*) FROM instruments
            ORDER BY 1"""),

        # BLOCO 1 - HEALTH CHECK via dados
        ("HEALTH-01: Freshness Check (max time vs now)",
         "SELECT MAX(time) as max_time, NOW() as db_now, NOW() - MAX(time) as staleness FROM market_bars"),
        ("HEALTH-02: Barras por instrumento (top 10)",
         "SELECT i.ticker, COUNT(mb.id) as bar_count, MAX(mb.time) as latest FROM market_bars mb JOIN instruments i ON mb.instrument_id = i.id GROUP BY i.ticker ORDER BY bar_count DESC LIMIT 10"),
        ("HEALTH-03: Barras por instrumento (bottom 10)",
         "SELECT i.ticker, COUNT(mb.id) as bar_count, MAX(mb.time) as latest FROM market_bars mb JOIN instruments i ON mb.instrument_id = i.id GROUP BY i.ticker ORDER BY bar_count ASC LIMIT 10"),
        ("HEALTH-04: Ultimo ingest_run com detalhes",
         "SELECT id, provider_id, started_at, finished_at, status, rows_ingested, errors_count, metadata_json, provider_priority FROM ingest_runs ORDER BY started_at DESC LIMIT 1"),

        # BLOCO 3 - CRON EVIDENCE via dados
        ("CRON-01: Pipeline runs recentes (evidencia de cron)",
         "SELECT id, pipeline_name, started_at, finished_at, status, records_processed, correlation_id FROM pipeline_runs ORDER BY started_at DESC LIMIT 10"),
        ("CRON-02: Ingest runs por dia (evidencia de recorrencia)",
         "SELECT DATE(started_at) as dia, COUNT(*) as runs FROM ingest_runs GROUP BY DATE(started_at) ORDER BY dia DESC LIMIT 10"),

        # TABELAS EXISTENTES
        ("SCHEMA: ALL TABLES",
         "SELECT table_name FROM information_schema.tables WHERE table_schema='public' ORDER BY table_name"),
    ]

    for label, sql in queries:
        print(f"\n{'='*70}")
        print(f"  {label}")
        print(f"  SQL: {sql[:200]}{'...' if len(sql)>200 else ''}")
        print(f"{'='*70}")
        try:
            cur.execute(sql)
            cols = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
            print(f"  COLUMNS: {cols}")
            print(f"  ROWS: {len(rows)}")
            for i, row in enumerate(rows):
                print(f"  [{i}] {row}")
        except Exception as e:
            print(f"  [ERROR] {e}")
            conn.rollback()

    cur.close()
    conn.close()
    print(f"\n{'='*70}")
    print("  HOMOLOGACAO AUDIT COMPLETE")
    print(f"{'='*70}")

if __name__ == "__main__":
    run()
