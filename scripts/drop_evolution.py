import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))
from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text
from dotenv import load_dotenv

infra_env = os.path.abspath(os.path.join(os.path.dirname(__file__), '../infra/Config/.env'))
if os.path.exists(infra_env):
    load_dotenv(infra_env)

def run_genesis_drop():
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        print("[TRUNCATE] Limpando dados legados (Genesis Drop)...")
        session.execute(text("TRUNCATE TABLE quant.evolution_waves CASCADE;"))
        session.execute(text("TRUNCATE TABLE quant.setup_versions CASCADE;"))
        session.execute(text("TRUNCATE TABLE quant.setups CASCADE;"))
        session.execute(text("TRUNCATE TABLE quant.evolution_variants CASCADE;"))
        try:
            # Drop the new granular architecture tables just in case
            session.execute(text("TRUNCATE TABLE quant.evolution_hypotheses CASCADE;"))
            session.execute(text("TRUNCATE TABLE quant.evolution_rejections CASCADE;"))
            session.execute(text("TRUNCATE TABLE quant.evolution_promotions CASCADE;"))
            session.execute(text("TRUNCATE TABLE quant.evolution_variant_reviews CASCADE;"))
            session.execute(text("TRUNCATE TABLE quant.evolution_metric_deltas CASCADE;"))
            session.execute(text("TRUNCATE TABLE quant.evolution_mutations CASCADE;"))
        except Exception:
            pass
        session.commit()
        print("[TRUNCATE] SUCESSO. Base limpa.")

if __name__ == "__main__":
    run_genesis_drop()
