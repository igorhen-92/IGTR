from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import inspect

def check_schema():
    db = SovereignDatabaseManager()
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()
    
    print("\n" + "="*40)
    print("SCHEMA AUDIT - IGTR SOVEREIGN")
    print("="*40)
    print(f"Engine: {db.engine.url}")
    print(f"Total Tables: {len(tables)}")
    print("\nTables Found:")
    for t in sorted(tables):
        print(f"  - {t}")
    print("="*40)

if __name__ == "__main__":
    check_schema()
