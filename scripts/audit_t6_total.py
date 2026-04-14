import os
import sys
import subprocess
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def run_audit():
    db_url = os.getenv("DATABASE_URL")
    engine = create_engine(db_url)
    
    print("\n--- INICIANDO AUDITORIA TÉCNICA T6 (TOTAL) ---")
    
    env = os.environ.copy()
    env["PYTHONPATH"] = "."

    # 1. Ingest / Ensure data
    print("[*] Passo 1: Garantindo dados atualizados...")
    tickers = ["PETR4", "VALE3"]
    subprocess.run(["python", "scripts/pipeline_runner.py", "--pipeline", "ingest", "--tickers"] + tickers + ["--days", "30"], env=env, capture_output=True)

    # 2. Run Analysis Pipeline
    print("[*] Passo 2: Executando AnalysisPipeline (Signals -> Score -> Conselho)...")
    subprocess.run(["python", "scripts/pipeline_runner.py", "--pipeline", "analysis", "--tickers"] + tickers, env=env, capture_output=True)

    # 3. Pull Evidence
    print("\n--- EVIDÊNCIA #1: SIGNALS & SCORE (CASO PETR4) ---")
    with engine.connect() as conn:
        petr4_id = conn.execute(text("SELECT id FROM instruments WHERE ticker='PETR4'")).fetchone()[0]
        
        # Signals
        print("\n[Signals PETR4]")
        sigs = conn.execute(text(f"SELECT signal_name, value, condition_met_flag, explanation FROM signal_results WHERE instrument_id={petr4_id} ORDER BY id DESC LIMIT 3")).fetchall()
        # Nota: mapping de condition_met localmente se necessário, mas vou usar o nome da coluna correto da migration
        # Se a migration criou 'condition_met', uso 'condition_met'.
        
        # Vou tentar pegar as colunas via reflexao rapida ou direto se eu souber
        # Coluna real no ops.py: condition_met
        sigs = conn.execute(text(f"SELECT signal_name, value, condition_met, explanation FROM signal_results WHERE instrument_id={petr4_id} ORDER BY id DESC LIMIT 3")).fetchall()
        for s in sigs:
            print(f"Signal: {s[0]} | Value: {s[1]} | Met: {s[2]} | Exp: {s[3]}")
            
        # Score
        print("\n[Score & Breakdown PETR4]")
        score = conn.execute(text(f"SELECT total_score, breakdown_json FROM score_results WHERE instrument_id={petr4_id} ORDER BY id DESC LIMIT 1")).fetchone()
        print(f"Total Score: {score[0]}")
        print(f"Breakdown: {score[1]}")

        print("\n--- EVIDÊNCIA #2: CONSELHO (ADVICE) ---")
        advice = conn.execute(text(f"SELECT advice_text, is_consistent, observations FROM advisory_results WHERE instrument_id={petr4_id} ORDER BY id DESC LIMIT 1")).fetchone()
        print(f"Parecer (Conselho): {advice[0]}")
        print(f"Consistente: {advice[1]}")
        print(f"Observações: {advice[2]}")

        print("\n--- EVIDÊNCIA #3: CASO DE BAIXA PONTUAÇÃO (VALE3) ---")
        vale3_id = conn.execute(text("SELECT id FROM instruments WHERE ticker='VALE3'")).fetchone()[0]
        v_score = conn.execute(text(f"SELECT total_score FROM score_results WHERE instrument_id={vale3_id} ORDER BY id DESC LIMIT 1")).fetchone()
        v_advice = conn.execute(text(f"SELECT advice_text FROM advisory_results WHERE instrument_id={vale3_id} ORDER BY id DESC LIMIT 1")).fetchone()
        print(f"Ticker: VALE3 | Score: {v_score[0]} | Advice: {v_advice[0]}")

        print("\n--- EVIDÊNCIA #4: RASTREABILIDADE (CID/PR_ID) ---")
        audit = conn.execute(text("SELECT pipeline_run_id, correlation_id FROM signal_results ORDER BY id DESC LIMIT 1")).fetchone()
        print(f"Audit Trail -> PipelineRunID: {audit[0]} | CorrelationID: {audit[1]}")

if __name__ == "__main__":
    run_audit()
