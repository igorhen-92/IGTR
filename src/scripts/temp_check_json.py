import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from dotenv import load_dotenv
load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text
import json

def check_keys():
    db = SovereignDatabaseManager()
    with db.get_session() as s:
        row = s.execute(text('SELECT parameters_json FROM quant.evolution_variants WHERE is_promoted = true LIMIT 1')).fetchone()
        if row and row[0]:
            p = json.loads(row[0]) if isinstance(row[0], str) else row[0]
            if isinstance(p, str): p = json.loads(p)
            print('Keys in parameters_json:', list(p.keys()))
        else:
            print('No parameters_json found')

if __name__ == '__main__':
    check_keys()
