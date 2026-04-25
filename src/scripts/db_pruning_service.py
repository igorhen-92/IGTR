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
    print(f"[PRUNING ENGINE] INICIANDO GARBAGE COLLECTOR (D-730) ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})")
    print("==================================================")
    
    db = SovereignDatabaseManager()
    
    # BLINDAGEM INSTITUCIONAL:
    # A liderança VETOU limpar `evolution_variants` (backtest trades). Market Data apenas.
    
    # 1. DML
    with db.get_session() as session:
        try:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [PRUNING] Varrimento D-730 Market Data OHLCV...")
            market_update = session.execute(text("""
                DELETE FROM market.market_bars 
                WHERE time < NOW() - INTERVAL '730 days'
            """))
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [PRUNING] > {market_update.rowcount} Candles de Market Data antigos (< 2 anos) triturados.")
            
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [PRUNING] Limpando payloads obsoletos na Audit Trail ('ai_request_logs')...")
            ai_log_update = session.execute(text("""
                DELETE FROM ai.ai_request_logs 
                WHERE status = 'FAILED' OR fallback_occurred = true
            """))
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [PRUNING] > {ai_log_update.rowcount} logs puramente falhos expelidos.")
            
            session.commit()
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [PRUNING] Delets transacionais consolidados.")
        except Exception as e:
            session.rollback()
            print(f"[FATAL GC ERROR] Crash durante deletes do GC: {e}")
            return
            
    # 2. Infraestrutura VACUUM FULL
    print(f"[{datetime.now().strftime('%H:%M:%S')}] [HARD VACUUM] Iniciando shrink fisico do NeonDB (Reescrita OS)...")
    try:
        conn = db.engine.connect().execution_options(isolation_level="AUTOCOMMIT")
        conn.execute(text("VACUUM FULL market.market_bars;"))
        conn.execute(text("VACUUM FULL ai.ai_request_logs;"))
        print(f"[{datetime.now().strftime('%H:%M:%S')}] [HARD VACUUM] Armazenamento AWS liberado e tabela encolhida fisicamente com sucesso!")
        conn.close()
    except Exception as e:
        print(f"[FATAL GC ERROR] Falha no comando de encolhimento físico Vacuum: {e}")
        
    print("==================================================")
    print("[PRUNING ENGINE] ROTINA COM SUCESSO. SISTEMA SAUDÁVEL. LIMITE DO NEON DB ABORDADO.")
    print("==================================================")

if __name__ == "__main__":
    run_garbage_collector()
