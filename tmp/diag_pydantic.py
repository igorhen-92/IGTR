import json
import sys
import os

# Adiciona o diretório atual ao path para importar contracts
sys.path.append(os.getcwd())

from src.core.contracts import SovereignSetupModel, SovereignSetupList
from pydantic import ValidationError

def diag():
    for filepath in ["src/dashboard/data/setups_prod.json", "src/dashboard/data/setups_prod_fallback.bak"]:
        if not os.path.exists(filepath):
            print(f"SKIPPING: {filepath} not found")
            continue

        print(f"\n--- VALIDATING {filepath} ---")
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        print(f"Total entries: {len(data)}")
        
        errors = []
        for i, entry in enumerate(data):
            try:
                SovereignSetupModel(**entry)
            except ValidationError as e:
                errors.append({
                    "index": i,
                    "id": entry.get("id", "UNKNOWN"),
                    "error": str(e)
                })

        if not errors:
            print(f"SUCCESS: All individual entries in {filepath} are valid.")
            try:
                SovereignSetupList(setups=data)
                print(f"SUCCESS: Full list in {filepath} is valid.")
            except ValidationError as e:
                print(f"ERROR: Full list validation failed for {filepath}:")
                print(e)
        else:
            print(f"FOUND {len(errors)} ERRORS in {filepath}:")
            for err in errors:
                print(f"--- Entry {err['index']} (ID: {err['id']}) ---")
                print(err['error'])

if __name__ == "__main__":
    diag()
