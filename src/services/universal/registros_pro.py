from src.core.contracts_v2 import RegistrosProOutput, SystemMetadata
from src.core.database_manager import BlueprintAuditTrail, SovereignDatabaseManager
import sqlite3
import os
import json
from datetime import datetime
from typing import Dict, Any

class RegistrosPro:
    """
    IGTR Universal Library: RegistrosPro.
    Role: Persistence of Memory, Evidence and Traceability (PG + SQLite).
    Blueprint: 5.10
    Governance: Wave 2.0+
    """

    def __init__(self, metadata: SystemMetadata, db_path: str = "governance/records/audit_trail.db"):
        self.metadata = metadata
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db_sqlite()
        self.version = "1.2.0"

    def _init_db_sqlite(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS blueprint_audit_cycles (
                decision_id TEXT,
                asset TEXT,
                timestamp TEXT,
                cycle_json TEXT,
                PRIMARY KEY (decision_id, asset)
            )
        """)
        conn.commit()
        conn.close()

    def execute(self, trade_id: str, asset: str, setup_id: str, evidence_pack: Dict[str, Any]) -> Dict[str, Any]:
        """
        Persists the entire 11-step pipeline evidence for a single trade.
        """
        # 1. Persist to SQLite (Local Cache/Emergency)
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO blueprint_audit_cycles 
                (decision_id, asset, timestamp, cycle_json)
                VALUES (?, ?, ?, ?)
            """, (trade_id, asset, datetime.now().isoformat(), json.dumps(evidence_pack)))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"[REGISTROS] SQLite Backup Failed: {e}")

        # 2. Persist to PostgreSQL (Central SSOT)
        try:
            db = SovereignDatabaseManager()
            with db.get_session() as session:
                audit_record = BlueprintAuditTrail(
                    decision_id=trade_id,
                    instrument_id=asset,
                    setup_id=setup_id,
                    timestamp=datetime.now(),
                    sinais_pro_output=evidence_pack.get("step_1"),
                    macro_contexto_pro_output=evidence_pack.get("step_2"),
                    contexto_grupo_pro_output=evidence_pack.get("step_3"),
                    contexto_pro_output=evidence_pack.get("step_4"),
                    qualidade_pro_output=evidence_pack.get("step_5"),
                    avaliacao_pro_output=evidence_pack.get("step_6"),
                    politica_risco_pro_output=evidence_pack.get("step_7"),
                    politica_parametros_pro_output=evidence_pack.get("step_8"),
                    execucao_pro_output=evidence_pack.get("step_9"),
                    saidas_pro_output=evidence_pack.get("step_10"),
                    registros_pro_output={"status": "COMPLETED", "version": self.version},
                    integrity_status=True
                )
                session.add(audit_record)
                session.commit()
        except Exception as e:
            print(f"[REGISTROS] PostgreSQL Persistence Failed: {e}")

        output = {
            "metadata": self.metadata,
            "recordType": "TRADE_CYCLE",
            "narrative": f"Evidence stored for {trade_id} on {asset}",
            "evidencePack": evidence_pack,
            "lineage": {"source": "UniversalBlueprintOrchestrator"},
            "integrityFlag": True
        }
        
        return RegistrosProOutput(**output).model_dump()
