import json
import os
import sys

# Adicionar o diretório raiz ao PYTHONPATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))
from src.core.contracts import SovereignSetupModel

def diagnose():
    path = "src/dashboard/data/hml/setups_prod.json"
    if not os.path.exists(path):
        print(f"File not found: {path}")
        return

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"Total setups in JSON: {len(data)}")
    
    validated = 0
    errors = {}

    for i, s in enumerate(data):
        try:
            SovereignSetupModel(**s)
            validated += 1
        except Exception as e:
            err_str = str(e)
            # Group errors to find the pattern
            error_type = err_str.split('\n')[0]
            if error_type not in errors:
                errors[error_type] = {"count": 1, "example_id": s.get("id"), "full_msg": err_str}
            else:
                errors[error_type]["count"] += 1

    print(f"Validated: {validated}/{len(data)}")
    print("\n--- Errors Found ---")
    for err, info in errors.items():
        print(f"Error: {err}\nCount: {info['count']}\nExample ID: {info['example_id']}\nDetails: {info['full_msg'][:500]}\n")

if __name__ == "__main__":
    diagnose()
