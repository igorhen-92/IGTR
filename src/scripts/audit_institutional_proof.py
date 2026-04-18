import os
import psycopg2
from dotenv import load_dotenv

def run_proof_audit():
    load_dotenv(r'C:\Projetos\IGTR\infra\Config\.env')
    db_url = os.getenv('DATABASE_URL')
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()
    
    print("--- INICIANDO AUDITORIA DE PROVA INSTITUCIONAL ---")
    
    tables_to_check = [
        'market_bars',
        'pipeline_runs',
        'decision_runs',
        'ranking_snapshots',
        'report_snapshots',
        'setup_versions',
        'test_runs',
        'decisions',
        'asset_states',
        'non_trade_rankings'
    ]
    
    for table in tables_to_check:
        try:
            cur.execute(f"SELECT COUNT(*) FROM {table};")
            count = cur.fetchone()[0]
            print(f"[OK] TABELA {table} EXISTE. Contagem de registros: {count}")
            if count > 0:
                cur.execute(f"SELECT * FROM {table} LIMIT 1;")
                cols = [desc[0] for desc in cur.description]
                print(f"   Colunas: {cols}")
        except psycopg2.errors.UndefinedTable:
            print(f"[FAIL] TABELA {table} NÃO EXISTE (UndefinedTable).")
            conn.rollback()
        except Exception as e:
            print(f"[WARN] ERRO na tabela {table}: {e}")
            conn.rollback()

    cur.close()
    conn.close()

if __name__ == "__main__":
    run_proof_audit()
