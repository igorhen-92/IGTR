import os
import sys
import time
from datetime import datetime
from sqlalchemy import text

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from dotenv import load_dotenv
load_dotenv(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../infra/Config/.env')))
from src.core.database_manager import SovereignDatabaseManager

def run_garbage_collector():
    print("==================================================")
    print(f"[PRUNING ENGINE] INICIANDO GARBAGE COLLECTOR ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})")
    print("==================================================")
    
    db = SovereignDatabaseManager()
    
    with db.get_session() as session:
        try:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [PRUNING] Identificando arrays de 'trades_list' gigantescos em variantes nulo-promovidas...")
            # Purgar trades_list pesado se ele existir via JSONB `?` operator e remover via `-` operator
            variants_update = session.execute(text("""
                UPDATE quant.evolution_variants 
                SET parameters_json = (parameters_json::jsonb - 'trades_list')::json
                WHERE is_shortlisted = false AND is_promoted = false AND (parameters_json::jsonb) ? 'trades_list'
            """))
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [PRUNING] > {variants_update.rowcount} Variantes tiveram seus arrays 'trades_list' limpos permanentemente.")
            
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [PRUNING] Limpando payloads obsoletos na Audit Trail ('ai_request_logs')...")
            # Dropar requests pesados falhos/fallback para desonerar a Render
            # Se for apenas 'FAILED' a gente delete tudo, se deu algum fallback, removemos pra não pesar o disco vazio
            ai_log_update = session.execute(text("""
                DELETE FROM ai.ai_request_logs 
                WHERE (status = 'FAILED' OR fallback_occurred = true)
            """))
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [PRUNING] > {ai_log_update.rowcount} logs puramente falhos/vazios foram expelidos da base.")
            
            session.commit()
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [PRUNING] Operações DML consolidadas nativamente.")
            print("==================================================")
            print("[PRUNING ENGINE] ROTINA COM SUCESSO. SISTEMA SAUDÁVEL. LIMITE DO NEON DB ABORDADO.")
            print("==================================================")
        except Exception as e:
            session.rollback()
            print(f"[FATAL GC ERROR] Crash durante expurgo nativo: {e}")

if __name__ == "__main__":
    run_garbage_collector()
