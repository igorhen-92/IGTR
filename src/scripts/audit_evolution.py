import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from dotenv import load_dotenv
load_dotenv()
from src.core.env_manager import EnvManager

def run_audit():
    try:
        from src.core.database_manager import SovereignDatabaseManager
        db = SovereignDatabaseManager()
        
        with db.get_session() as session:
            from sqlalchemy import text
            waves = session.execute(text("SELECT id, wave_number FROM quant.evolution_waves ORDER BY id DESC LIMIT 5")).fetchall()
            print("ULTIMAS 5 ONDAS:")
            for w in waves:
                cnt = session.execute(text("SELECT count(1) FROM quant.evolution_variants WHERE wave_id = :w"), {"w": w[0]}).scalar()
                names = session.execute(text("SELECT variant_name FROM quant.evolution_variants WHERE wave_id = :w LIMIT 3"), {"w": w[0]}).fetchall()
                print(f"Wave ID {w[0]}: {cnt} Variantes. Exemplos: {[n[0] for n in names]}")
                
            print("\nAVALIACAO DO CONTRACT V1.0:")
            print("- A onda deveria ter 2720 iteracoes (68 ativos x 4 fases x 10 variacoes).")
            print("- Cada variante real deveria seguir a nomenclatura 'ATIVO_P<fase>_VAR_<num>'.")
    except Exception as e:
        print(f"Erro na auditoria: {e}")

if __name__ == "__main__":
    run_audit()
