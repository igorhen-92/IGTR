import sqlite3, json, os

def extract_real_data():
    db_path = 'c:/Users/igorh/OneDrive/Documentos/IGTR/igtr_sovereign.db'
    if not os.path.exists(db_path):
        print(f"❌ Erro: DB não encontrado em {db_path}")
        return
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    assets = ['PETR4', 'VALE3', 'BBAS3', 'ITUB4', 'BBDC4']
    evidence = {}
    
    for a in assets:
        cursor.execute('''
            SELECT timestamp, open, high, low, close, volume 
            FROM market_data 
            WHERE ticker = ? 
            ORDER BY timestamp DESC LIMIT 30
        ''', (a,))
        rows = cursor.fetchall()
        evidence[a] = [dict(zip(['timestamp', 'open', 'high', 'low', 'close', 'volume'], r)) for r in rows]
        print(f"✅ {a}: {len(evidence[a])} rows extracted")
        
    os.makedirs('Docs/evidence', exist_ok=True)
    with open('Docs/evidence/real_market_sample.json', 'w') as f:
        json.dump(evidence, f, indent=2)
    conn.close()
    print("🏁 Extração de dados reais concluída.")

if __name__ == "__main__":
    extract_real_data()
