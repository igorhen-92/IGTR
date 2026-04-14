import os
import json
import sys
import shutil

# Guarantee path context
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from src.core.contracts import SovereignSetupList
from pydantic import ValidationError

HML_PATH = "src/dashboard/data/setups_hml.json"
PROD_PATH = "src/dashboard/data/setups_prod.json"
BAK_PATH = "src/dashboard/data/setups_prod_fallback.bak"

def promote_to_prod():
    print("====================================")
    print(" IGTR INSTITUTIONAL PROMOTION GATE  ")
    print("====================================")
    
    if not os.path.exists(HML_PATH):
        print("[X] FATAL: Staging payload (HML) not found. Run Autonomous Engine first.")
        sys.exit(1)
        
    print("[1] Loading HML payload...")
    with open(HML_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    print(f"[2] Initiating Pydantic Schema Validation for {len(data)} Setups...")
    try:
        SovereignSetupList(setups=data)
        print("    -> Schema Validation PASSED. Payload is structurally pure.")
    except ValidationError as ve:
        print("    -> [X] FATAL CORRUPTION: HML payload violates Structural Schema.")
        print(f"    -> Details:\n{ve}")
        sys.exit(1)
        
    print("[3] Securing Production Fallback...")
    if os.path.exists(PROD_PATH):
        shutil.copyfile(PROD_PATH, BAK_PATH)
        print("    -> Previous PROD state archived to fallback.bak")
        
    print("[4] Executing Promotion (HML -> PROD)...")
    shutil.copyfile(HML_PATH, PROD_PATH)
    
    print("\n✅ PROMOTION GRANTED. Institutional Dashboard is now live with V8 Engine data.")

if __name__ == "__main__":
    promote_to_prod()
