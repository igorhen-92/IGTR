import time
import os
import sys
import uuid
from datetime import datetime

def main():
    print(f"[{datetime.now()}] [WORKER] IGTR Background Worker Iniciado.")
    print(f"[{datetime.now()}] [WORKER] Escopo: Trilha assíncrona, heartbeats, callbacks.")
    
    # Tentativa de injetar Heartbeat table se não existir
    try:
        from src.core.database_manager import SovereignDatabaseManager
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            from sqlalchemy import text
            session.execute(text("""
                CREATE TABLE IF NOT EXISTS worker_heartbeats (
                    id VARCHAR(50) PRIMARY KEY,
                    worker_name VARCHAR(50),
                    status VARCHAR(50),
                    last_seen_at TIMESTAMP
                )
            """))
            session.commit()
    except Exception as e:
        print(f"[WORKER] Falha ao iniciar DB Heartbeat: {e}")
        db = None

    worker_instance_id = f"WRK-{uuid.uuid4().hex[:6].upper()}"

    while True:
        try:
            current = datetime.now()
            print(f"[{current}] [WORKER] {worker_instance_id} | Status: ALIVE_AND_POLLING | Loop Daily: BLOQUEADO")
            
            if db:
                try:
                    with db.get_session() as session:
                        from sqlalchemy import text
                        session.execute(text("""
                            INSERT INTO worker_heartbeats (id, worker_name, status, last_seen_at)
                            VALUES (:id, :name, :status, :ts)
                            ON CONFLICT (id) DO UPDATE SET 
                            status = EXCLUDED.status, last_seen_at = EXCLUDED.last_seen_at
                        """), {
                            "id": worker_instance_id,
                            "name": "igtr-main-worker",
                            "status": "RUNNING",
                            "ts": current
                        })
                        session.commit()
                except Exception as db_err:
                    print(f"[{current}] [WORKER] Falha de Heartbeat Ping: {db_err}")

            time.sleep(60)
            
        except KeyboardInterrupt:
            print("[WORKER] Recebido sinal de parada.")
            break
        except Exception as e:
            print(f"[WORKER] Erro assíncrono profundo: {e}")
            time.sleep(60)

if __name__ == "__main__":
    main()
