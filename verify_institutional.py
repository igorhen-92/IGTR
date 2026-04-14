import sqlite3
import os

def verify():
    db_path = "igtr_sovereign.db"
    if not os.path.exists(db_path):
        print(f"FAIL: {db_path} not found.")
        return

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    
    print("🏛️ -- RELATÓRIO DE PERSISTÊNCIA INSTITUCIONAL --")
    
    tables = [
        "daily_operational_decisions",
        "evolution_jobs",
        "evolution_wave_results",
        "feedback_results"
    ]
    
    for table in tables:
        try:
            count = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"📊 Tabela {table:25}: {count} registros.")
            if count > 0:
                print(f"   ↳ Amostra: {cur.execute(f'SELECT * FROM {table} LIMIT 1').fetchone()[0]}")
        except Exception as e:
            print(f"❌ Tabela {table:25}: Erro ({e})")
            
    conn.close()

if __name__ == "__main__":
    verify()
