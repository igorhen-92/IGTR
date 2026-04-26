from dotenv import load_dotenv
load_dotenv()
from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text

db = SovereignDatabaseManager()
session = db.get_session()

cols = [
    ("owner", "VARCHAR(100)"),
    ("baseline", "VARCHAR(100)"),
    ("lineage", "VARCHAR(200)"),
    ("hypothetical_edge", "VARCHAR(1000)"),
    ("product_linked", "VARCHAR(100)"),
    ("capital_target", "FLOAT"),
    ("entry_logic", "VARCHAR(1000)"),
    ("exit_logic", "VARCHAR(1000)"),
    ("maintenance_logic", "VARCHAR(1000)"),
    ("sizing_policy", "VARCHAR(1000)"),
    ("risk_policy", "VARCHAR(1000)"),
    ("target_regimes", "VARCHAR(500)"),
    ("forbidden_regimes", "VARCHAR(500)"),
    ("identified_risks", "VARCHAR(1000)"),
    ("known_flaws", "VARCHAR(1000)"),
    ("libraries_used_json", "JSONB"),
    ("library_integration_map", "JSONB"),
    ("parameters_origin", "JSONB"),
    ("execution_order", "VARCHAR(200)"),
    ("evidence_associated", "VARCHAR(200)"),
    ("compliance_check_status", "VARCHAR(50)")
]

for col_name, col_type in cols:
    try:
        session.execute(text(f"ALTER TABLE quant.setup_versions ADD COLUMN {col_name} {col_type}"))
        session.commit()
        print(f"Added {col_name}")
    except Exception as e:
        session.rollback()
        print(f"Skipped {col_name}")

session.close()
print("Done!")
