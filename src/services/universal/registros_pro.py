import sqlite3
import os
import json
from datetime import datetime
from typing import Dict, Any

class RegistrosPro:
    """
    IGTR Universal Library: RegistrosPro.
    Role: Persistence of Memory, Evidence and Traceability (SQLite-Backed).
    Blueprint: 5.10
    Governance: Wave 2.0+
    """

    def __init__(self, db_path: str = "governance/records/audit_trail.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()
        self.version = "1.1.0"

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trade_cycles (
                trade_id TEXT PRIMARY KEY,
                timestamp TEXT,
                asset TEXT,
                strategy TEXT,
                cycle_json TEXT,
                governance_version TEXT
            )
        """)
        conn.commit()
        conn.close()

    def log_trade_cycle(self, trade_id: str, asset: str, strategy: str, cycle_data: Dict[str, Any]):
        """
        Persists the entire 11-step pipeline evidence for a single trade (SQLite).
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO trade_cycles 
            (trade_id, timestamp, asset, strategy, cycle_json, governance_version)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (trade_id, timestamp, asset, strategy, json.dumps(cycle_data), self.version))
        conn.commit()
        conn.close()
        
        print(f"📖 [REGISTROS] Evidence stored for {trade_id} in {self.db_path}")
        return self.db_path

    def update_evidence_mapping(self, trade_id: str, file_path: str):
        """
        Appends the new record to the evidence mapping master artifact.
        """
        mapping_path = "governance/evidence_mapping.md"
        with open(mapping_path, "a") as m:
            m.write(f"- [x] Trade {trade_id}: [Evidence Link]({file_path})\n")
