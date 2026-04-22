import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from dotenv import load_dotenv
load_dotenv(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../infra/Config/.env')))

from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager

db = SovereignDatabaseManager()
with db.get_session() as session:
    columns_to_add = [
        "ALTER TABLE quant.setup_types_registry ADD COLUMN trade_type VARCHAR(50) DEFAULT 'Swing';",
        "ALTER TABLE quant.setup_types_registry ADD COLUMN exchange VARCHAR(50) DEFAULT 'B3';",
        "ALTER TABLE quant.setup_types_registry ADD COLUMN initial_capital FLOAT DEFAULT 15000.0;",
        "ALTER TABLE quant.setup_types_registry ADD COLUMN sub_parameters JSONB;"
    ]
    for sql in columns_to_add:
        try:
            session.execute(text(sql))
            session.commit()
            print(f"Sucesso: {sql}")
        except Exception as e:
            session.rollback()
            print(f"Ignorado (já deve existir): {sql.split('ADD COLUMN ')[1].split(' ')[0]}")
