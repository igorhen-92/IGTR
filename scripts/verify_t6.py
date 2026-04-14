import os
import sys
import subprocess
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def run_proof():
    db_url = os.getenv("DATABASE_URL")
    engine = create_engine(db_url)
    
    print("\n--- INICIANDO PROVA DE EXECUÇÃO T6 ---")
    
    # 1. Ingest Data (Ensure we have enough bars)
    print("[*] Passo 1: Ingestão de Dados (30 dias para garantir sinais)...")
    tickers = ["PETR4", "VALE3", "ITUB4"]
    env = os.environ.copy()
    env["PYTHONPATH"] = "."
    
    # Setup instruments if needed
    subprocess.run(["python", "scripts/audit_t5_setup.py"], env=env)
    # Add ITUB4 to setup
    with engine.connect() as conn:
        m_id = conn.execute(text("SELECT id FROM markets WHERE code='B3'")).fetchone()[0]
        conn.execute(text(f"INSERT INTO instruments (ticker, name, asset_class, market_id) VALUES ('ITUB4', 'ITUB4', 'STOCKS', {m_id}) ON CONFLICT DO NOTHING"))
        conn.commit()

    subprocess.run(["python", "scripts/pipeline_runner.py", "--pipeline", "ingest", "--tickers"] + tickers + ["--days", "35"], env=env)

    # 2. Run Analysis
    print("\n[*] Passo 2: Execução do AnalysisPipeline...")
    subprocess.run(["python", "scripts/pipeline_runner.py", "--pipeline", "analysis", "--tickers"] + tickers, env=env)

    # 3. Query Results
    print("\n--- RESULTADOS NO BANCO DE DADOS ---")
    with engine.connect() as conn:
        print("\n[Latest Score Results]")
        scores = conn.execute(text("""
            SELECT i.ticker, s.total_score, s.breakdown_json 
            FROM score_results s
            JOIN instruments i ON s.instrument_id = i.id
            ORDER BY s.id DESC LIMIT 3
        """)).fetchall()
        for s in scores:
            print(f"Ticker: {s[0]} | Score: {s[1]}")
            print(f"Breakdown: {s[2]}")
            print("-" * 20)

        print("\n[Example Signals for One Ticker]")
        signals = conn.execute(text("""
            SELECT signal_name, value, condition_met, explanation 
            FROM signal_results 
            WHERE instrument_id = (SELECT id FROM instruments WHERE ticker='PETR4')
            ORDER BY id DESC LIMIT 3
        """)).fetchall()
        for sig in signals:
            print(f"Signal: {sig[0]} | Value: {sig[1]} | Met: {sig[2]} | Exp: {sig[3]}")

if __name__ == "__main__":
    run_proof()
