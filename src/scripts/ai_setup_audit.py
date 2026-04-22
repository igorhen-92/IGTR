import os
import json
import psycopg2
from datetime import datetime, timezone
from dotenv import load_dotenv

from src.services.ai.openai_consultant import OpenAIConsultant

def run_ai_institutional_audit():
    load_dotenv('.env')
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        print("[FAIL] DATABASE_URL não configurada.")
        return
        
    print("--- Iniciando Auditoria IA Institucional (Bloco 6) ---")
    
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()
    
    # Busca todas as versões ativas
    cur.execute("""
        SELECT sv.id, s.setup_code, s.nome, s.ativo, sv.status, sv.version
        FROM quant.setup_versions sv
        JOIN quant.setups s ON sv.setup_id = s.id
        WHERE sv.status IN ('PROD', 'LAB');
    """)
    versions = cur.fetchall()
    
    consultant = OpenAIConsultant()
    
    for v in versions:
        v_id, setup_code, name, active, status, version = v
        print(f"[AUDIT] Analisando {setup_code} {version}...")
        
        # Pega as métricas associadas
        cur.execute("SELECT metric_name, metric_value FROM quant.setup_metrics WHERE setup_version_id = %s;", (v_id,))
        metrics = dict(cur.fetchall())
        
        # Gera prompt para auditoria (Bloco 6 exigência: métricas, regimes, perdas)
        prompt = f"""
        CONTEXTO: Auditoria Institucional IGTR.
        SETUP: {name} ({setup_code})
        VERSION: {version}
        STATUS: {status}
        
        MÉTRICAS (D-730):
        {json.dumps(metrics, indent=2)}
        
        REGIMES: Trend-Following (Bull/Bear Adaptive)
        PIORES PERDAS: Drawdown atual de {metrics.get('max_drawdown', 'N/A')}%
        
        TELA: Analise a viabilidade institucional e sugira recomendações para robustez e redução de perdas financeiras.
        """
        
        # Chama o consultor com tratamento de erro e fallback
        try:
            result = consultant._call_audit("VERSION_AUDIT", {"setup_id": setup_code}, prompt)
            verdict = result.get("consultant_verdict", "Veredito ausente")
        except Exception as e:
            verdict = f"[FALHA_PROCESSAMENTO_IA] Erro na comunicacao ou parser: {e}"
            print(verdict)
        
        # Persiste o parecer no log de mudanças conforme schema de governance.py
        log_reason = f"Auditoria IA (Sovereign Engine): {verdict}"
        cur.execute("""
            INSERT INTO governance.system_changes_log (entity_type, entity_id, change_reason, changed_by, created_at, updated_at)
            VALUES (%s, %s, %s, 'IGTR_AUDITOR_AI', NOW(), NOW());
        """, ('setup_version', str(v_id), log_reason[:500]))
        
        conn.commit()

    cur.close()
    conn.close()
    print("--- Auditoria IA Finalizada ---")

if __name__ == "__main__":
    run_ai_institutional_audit()
