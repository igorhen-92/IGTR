"""
IGTR Blueprint 3.0 - Reliability Layer (Watchdog)
Módulo projetado para auto-healing, destravamento de zumbis e checks físicos.
"""
import logging
from datetime import datetime, timedelta
from typing import List

from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager
from src.models.governance import ComponentHealthCheck

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("IGTRWatchdog")

class IGTRWatchdog:
    """
    Mantém a integridade física do IGTR Blueprint 3.0.
    Procura por locks abandonados e conexões caídas.
    """
    
    def __init__(self, db_manager: SovereignDatabaseManager = None):
        if not db_manager:
            self.db = SovereignDatabaseManager()
        else:
            self.db = db_manager

    def hunt_stale_locks(self, max_minutes_allowed: int = 45) -> int:
        """
        Bússola para jobs 'Zumbis'.
        Um "PipelineExecutionLock" que exceda max_minutes_allowed sem finish_time é dropado.
        Retorna quantidade de locks healados (auto-killed).
        """
        healed_count = 0
        threshold_time = datetime.utcnow() - timedelta(minutes=max_minutes_allowed)
        
        with self.db.get_session() as session:
            try:
                # Localizamos locks abertos (sem finish_time) e mais velhos que threshold
                query = text("""
                    SELECT id, lock_hash, created_at 
                    FROM ops.pipeline_execution_locks 
                    WHERE finish_time IS NULL AND created_at < :thresh
                """)
                zombies = session.execute(query, {"thresh": threshold_time}).fetchall()
                
                for z in zombies:
                    lock_id, lock_hash, c_time = z
                    logger.warning(f"WATCHDOG: CAÇANDO STALE LOCK ZUMBIE - ID={lock_id} HASH={lock_hash}")
                    
                    # Forçando desbloqueio lógico. (Podemos deletar ou setar finish_time)
                    upd = text("""
                        UPDATE ops.pipeline_execution_locks 
                        SET finish_time = :now, 
                            status = 'KILLED_BY_WATCHDOG'
                        WHERE id = :id
                    """)
                    session.execute(upd, {"now": datetime.utcnow(), "id": lock_id})
                    
                    # Grava evidência na govervance
                    safe_hash = lock_hash[:8] if lock_hash else str(lock_id)
                    chk = ComponentHealthCheck(
                        component_name=f"OPS_LOCK_{safe_hash}",
                        status="HEALED",
                        details=f"Lock preso desde {c_time}. Destruído pelo Watchdog."
                    )
                    session.add(chk)
                    healed_count += 1
                
                session.commit()
            except Exception as e:
                logger.error(f"Erro no Watchdog (hunt_stale_locks): {e}")
                session.rollback()
                
        return healed_count

    def perform_system_health_check(self) -> dict:
        """
        Roda o diag de DB Latency, Lock Queues e Broker Integritiy.
        """
        status = {"db_status": "UKNOWN", "ops_backlog": 0, "zombies_killed": 0}
        
        # 1. DB Ping
        try:
            with self.db.get_session() as session:
                session.execute(text("SELECT 1"))
            status["db_status"] = "OK"
        except Exception:
            status["db_status"] = "FAILED"
            
        # 2. Kill Zombies
        killed = self.hunt_stale_locks(max_minutes_allowed=60)
        status["zombies_killed"] = killed
        
        # Opcional: Adicionar mais checks reais (como checar api_key do render, make)
        
        with self.db.get_session() as session:
            chk = ComponentHealthCheck(
                 component_name="SYSTEM_HEALTH_CHECK",
                 status="OK" if status["db_status"] == "OK" else "DEGRADED",
                 details=f"Auto-Heal result: Killed {killed} zombie locks."
            )
            session.add(chk)
            session.commit()
            
        return status

if __name__ == '__main__':
    wdog = IGTRWatchdog()
    res = wdog.perform_system_health_check()
    print("Watchdog Report:", res)
