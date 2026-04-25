import sys
import json
import logging
from src.services.ai.gemini_consultant import ReviewerAgent

logging.basicConfig(level=logging.INFO, format="[CI REVIEW BOARD] %(message)s")

def evaluate_pull_request(metrics_file: str, montecarlo_file: str):
    """
    Injeta arquivos JSON da Pull Request na Agent Factory.
    Se a Factory VETAR, estoura um SystemExit(1) destruindo o pipeline.
    """
    logging.info(f"Carregando {metrics_file} e {montecarlo_file}...")
    
    try:
        import psutil
        import os
        process = psutil.Process(os.getpid())
        mem_mb = process.memory_info().rss / 1024 / 1024
        
        # Log to Soverign Database
        try:
            from src.core.database_manager import SovereignDatabaseManager
            db = SovereignDatabaseManager()
            with db.get_session() as session:
                from src.core.database_manager import SystemHealth
                sh = SystemHealth(
                    node_name="CI_REVIEWER_WORKER",
                    memory_rss_mb=mem_mb,
                    alert_level="CRITICAL" if mem_mb > 500 else "INFO",
                    cpu_percent=process.cpu_percent(interval=0.1)
                )
                session.add(sh)
                session.commit()
        except Exception as e:
            logging.warning(f"Nao foi possivel salvar SystemHealth: {e}")

        if mem_mb > 500:
            logging.critical(f"⚠️ [AUTO-HEALING] Memory Overflow detectado: {mem_mb:.2f} MB. Limit = 500MB. Abortando Worker Saudável.")
            sys.exit(0) # Graceful shutdown para PM2 Docker
    except ImportError:
        pass
    
    try:
        with open(metrics_file, "r") as f:
            metrics = json.load(f)
        with open(montecarlo_file, "r") as f:
            mc = json.load(f)
    except FileNotFoundError:
        logging.error("Arquivos de Métrica não achados. Failing-safe (Veto).")
        sys.exit(1)
        
    reviewer = ReviewerAgent()
    logging.info("Submetendo ao Oráculo Gemini (gemini-1.5-pro-latest).")
    
    try:
        verdict = reviewer.appraise_promotion(metrics, mc)
        decision = verdict.get("vote", "REPROVADO")
        reason = verdict.get("reasoning", "Sem justificativa.")
        
        logging.info(f"Voto: {decision}")
        logging.info(f"Sentença: {reason}")
        
        if decision != "APROVADO":
            logging.error("❌ VETO INSTITUCIONAL. Promoção Bloqueada.")
            sys.exit(1)
        else:
            logging.info("✅ APROVADO. Pull Request liberada.")
            sys.exit(0)
            
    except Exception as e:
        logging.critical(f"Falha Magna na AI: {e}. Aplica-se Veto Conservador.")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        logging.error("Uso: python ci_reviewer_agent.py <metrics.json> <montecarlo.json>")
        sys.exit(1)
        
    evaluate_pull_request(sys.argv[1], sys.argv[2])
