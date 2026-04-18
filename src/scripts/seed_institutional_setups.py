import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
from datetime import datetime, timezone

from src.models.setups import Setup, SetupVersion

def seed_setups():
    load_dotenv('.env')
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        print("DATABASE_URL não configurada.")
        return
        
    engine = create_engine(db_url)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    print("Iniciando injeção do Setup IGTR_SWING_CORE no core PostgreSQL...")
    
    # Conferir se já existe
    setup = session.query(Setup).filter_by(setup_code='IGTR_SWING_CORE').first()
    if not setup:
        setup = Setup(
            setup_code='IGTR_SWING_CORE',
            nome='IGTR Momentum Swing Core',
            tipo='TREND',
            objetivo='Capturar distorções táticas unificadas em janela 1h',
            ativo=True
        )
        session.add(setup)
        session.flush()
        print(f"Setup base criado com ID {setup.id}")
    else:
        print(f"Setup base já existia com ID {setup.id}")
        
    # Conferir a versão V1
    setup_version = session.query(SetupVersion).filter_by(setup_id=setup.id, version='V1.0').first()
    if not setup_version:
        setup_version = SetupVersion(
            setup_id=setup.id,
            version='V1.0',
            status='PROD',
            execution_mode='LIVE_REAL',
            default_interval='1h',
            min_score_to_enter=0.65,
            min_liquidity_required=5000000.0,
            rules_json={'trend_confirm': True, 'volume_spike': True},
            weights_json={'TAIS': 0.8, 'MACRO': 0.2},
            veto_rules_json={'high_volatility_crash': True}
        )
        session.add(setup_version)
        print("Versão V1.0 instanciada no banco com o status 'PROD'.")
    else:
        print("Versão V1.0 já estava operante.")
        
    try:
        session.commit()
        print("✅ CARGA INICIAL DE SETUPS FINALIZADA COM SUCESSO!")
    except Exception as e:
        session.rollback()
        print(f"Erro: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    seed_setups()
