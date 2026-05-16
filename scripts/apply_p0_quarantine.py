import sys
import os

# Add src to python path if run from root
sys.path.insert(0, os.path.abspath(os.path.dirname(os.path.dirname(__file__))))

from sqlalchemy import text
from dotenv import load_dotenv
load_dotenv()
from src.core.database_manager import SovereignDatabaseManager

def apply_quarantine():
    print("Initiating P0 Quarantine Script...")
    db = SovereignDatabaseManager()
    
    with db.get_session() as session:
        vid = 'v1.2.3-ITUB4'
        print(f"Applying P0 Quarantine to {vid}...")
        
        # Force quarantine status
        session.execute(text(
            "UPDATE igtr.setup_versions SET status = 'PROMOTION_QUARANTINED' WHERE version_id = :vid"
        ), {"vid": vid})
        
        # Delete fake seeds
        session.execute(text("DELETE FROM igtr.metric_snapshots WHERE setup_version_id = :vid"), {"vid": vid})
        session.execute(text("DELETE FROM igtr.setup_trades WHERE version_id = :vid"), {"vid": vid})
        
        session.commit()
        print(f"Quarantine applied and fake seeds deleted for {vid}.")

if __name__ == "__main__":
    apply_quarantine()
