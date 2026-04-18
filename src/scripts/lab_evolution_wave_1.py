import os
import time
import random
import concurrent.futures
from datetime import datetime, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

from src.models.setups import Setup, SetupVersion, SetupMetric
from src.models.execution import TestRun

def run_lab_variant(variant_name, setup_id, db_url):
    """
    Simula o processamento pesado de uma variante de setup.
    """
    load_dotenv('.env')
    engine = create_engine(db_url)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        print(f"[LAB] Iniciando Variante: {variant_name}")
        # Simula tempo de processamento pesado (backtest/evolução)
        time.sleep(random.uniform(2, 5))
        
        # Persiste a versão no banco como LAB
        new_version = SetupVersion(
            setup_id=setup_id,
            version=variant_name,
            status='LAB',
            execution_mode='BACKTEST',
            default_interval='1h',
            min_score_to_enter=0.7,
            rules_json={"momentum": random.random()},
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        session.add(new_version)
        session.flush()
        
        # Simula métricas geradas
        metric = SetupMetric(
            setup_version_id=new_version.id,
            metric_name="sharpe_ratio",
            metric_value=random.uniform(1.2, 2.5),
            metric_window="D-730",
            metric_status="VALIDATED",
            calculated_at=datetime.now(timezone.utc)
        )
        session.add(metric)
        session.commit()
        print(f"[LAB] Variante {variant_name} finalizada e persistida.")
        return True
    except Exception as e:
        session.rollback()
        print(f"[LAB] Erro na variante {variant_name}: {e}")
        return False
    finally:
        session.close()

def main():
    load_dotenv('.env')
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        print("[FAIL] DATABASE_URL não configurada.")
        return

    print("=== IGTR LAB EVOLUTION - WAVE 1 ===")
    
    engine = create_engine(db_url)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    # Garantir Setup Base
    setup = session.query(Setup).filter_by(setup_code='IGTR_SWING_CORE').first()
    if not setup:
        print("[FAIL] Setup base não encontrado. Rode o seed primeiro.")
        return

    # Log de Test Run
    test_run = TestRun(
        suite_name="LAB Evolution Wave 1",
        started_at=datetime.now(timezone.utc),
        run_status="running",
        environment="LAB_LOCAL",
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )
    session.add(test_run)
    session.commit()
    test_run_id = test_run.id

    variants = [f"V1.1_VAR_{i}" for i in range(1, 6)]
    
    print(f"Executando {len(variants)} variantes em paralelo...")
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = {executor.submit(run_lab_variant, v, setup.id, db_url): v for v in variants}
        results = []
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())

    # Finalizar Test Run
    success_count = sum(1 for r in results if r)
    test_run.run_status = "PASSED" if success_count == len(variants) else "PARTIAL"
    test_run.finished_at = datetime.now(timezone.utc)
    session.commit()
    
    print(f"\n=== LAB WAVE 1 CONCLUÍDA ===")
    print(f"Variantes processadas: {len(variants)}")
    print(f"Sucesso: {success_count}")
    print(f"TestRun ID: {test_run_id} | Status: {test_run.run_status}")
    
    session.close()

if __name__ == "__main__":
    main()
