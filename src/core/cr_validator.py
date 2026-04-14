import os
import json
import hashlib
from datetime import datetime

CR_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "docs", "governance"))
APPROVAL_LOG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "data", "approval_actions.json"))

def validate_cr(cr_file_path, approver_name):
    """
    Validates a Change Request and registers it in the Approval Actions JSON database.
    Required for Prometheus/Release.
    """
    if not os.path.exists(cr_file_path):
        raise FileNotFoundError("CR not found.")
        
    with open(cr_file_path, "r") as f:
        cr_data = json.load(f)
        
    if cr_data.get("approved_by") is not None:
        print("CR already approved.")
        return False
        
    # Generate signature
    signature_payload = f"{cr_data['cr_id']}_{approver_name}_{datetime.now().isoformat()}"
    cr_hash = hashlib.sha256(signature_payload.encode()).hexdigest()
    
    cr_data["approved_by"] = approver_name
    cr_data["approved_hash"] = cr_hash
    
    # Save back to CR
    with open(cr_file_path, "w") as f:
        json.dump(cr_data, f, indent=4)
        
    # Append to Master Log
    approvals = []
    if os.path.exists(APPROVAL_LOG):
        with open(APPROVAL_LOG, "r") as f:
            approvals = json.load(f)
            
    approvals.append({
        "cr_id": cr_data["cr_id"],
        "approver": approver_name,
        "hash": cr_hash,
        "timestamp": datetime.now().isoformat()
    })
    
    with open(APPROVAL_LOG, "w") as f:
        json.dump(approvals, f, indent=4)
        
    print(f"✅ CR {cr_data['cr_id']} APPROVED by {approver_name}. Hash: {cr_hash[:8]}")
    return True

if __name__ == "__main__":
    test_cr = os.path.join(CR_DIR, "CR_template.json")
    if os.path.exists(test_cr):
        validate_cr(test_cr, "Board_Director_01")
