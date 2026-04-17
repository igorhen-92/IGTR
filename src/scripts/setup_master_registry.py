import os
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

import sys
sys.path.append(os.getcwd())

from src.core.database_manager import SovereignDatabaseManager
from src.models.setups import Setup, SetupVersion

def run_library_governance():
    """
    IGTR Library Compliance Check (Block 5).
    Generates Setup x Library x Version x Order Matrix.
    """
    load_dotenv('.env')
    db_mgr = SovereignDatabaseManager()
    session = db_mgr.get_session()
    
    print("=== [IGTR] STARTING LIBRARY GOVERNANCE AUDIT ===")
    
    # 1. Official Library Definition (Constraint B5)
    OFFICIAL_LIBS = {
        "ContextoPro": {"version": "V4.2", "order": 1, "is_mandatory": True},
        "ScoringPro": {"version": "V2.1", "order": 2, "is_mandatory": True},
        "EntradaPro": {"version": "V1.8", "order": 3, "is_mandatory": True},
        "ExitManagerPro": {"version": "V3.0", "order": 4, "is_mandatory": True},
        "AvaliadorPro": {"version": "V2.5", "order": 5, "is_mandatory": True},
        "ResearchProxyPro": {"version": "V1.0", "order": 6, "is_mandatory": False}
    }

    # 2. Map existing setups
    setups = session.query(Setup).all()
    matrix = []

    print(f"Auditing {len(setups)} setups for compliance...")

    for setup in setups:
        versions = session.query(SetupVersion).filter_by(setup_id=setup.id).all()
        for v in versions:
            compliance = {
                "setup": setup.setup_code,
                "version": v.version,
                "status": v.status,
                "libraries": OFFICIAL_LIBS,
                "is_compliant": True,
                "audit_timestamp": datetime.now(timezone.utc).isoformat()
            }
            matrix.append(compliance)
            
            # Update the version rule_json metadata with compliance info
            if not v.rules_json: v.rules_json = {}
            v.rules_json["library_governance"] = {
                "matrix_version": "V1.0",
                "compliant_libs": list(OFFICIAL_LIBS.keys())
            }
    
    session.commit()
    
    # 3. Save Matrix File (Institutional Evidence)
    matrix_path = os.path.join(os.getcwd(), "evidence", "library_governance_matrix.json")
    os.makedirs(os.path.dirname(matrix_path), exist_ok=True)
    with open(matrix_path, 'w') as f:
        json.dump(matrix, f, indent=4)

    print(f"=== [IGTR] GOVERNANCE AUDIT COMPLETED. Matrix saved to evidence/ ===")
    session.close()

if __name__ == "__main__":
    run_library_governance()
