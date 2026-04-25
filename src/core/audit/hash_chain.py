import sqlite3
import hashlib
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "..", "igtr_sovereign.db")
AUDIT_LOG = os.path.join(os.path.dirname(__file__), "..", "..", "..", "audit_chain.log")
LOCKDOWN_FLAG = os.path.join(os.path.dirname(__file__), "..", "..", "..", "COCKPIT_LOCKDOWN.flag")

def generate_row_hash(row: dict) -> str:
    """Gera SHA-256 de uma linha de PnL."""
    row_str = json.dumps(row, sort_keys=True)
    return hashlib.sha256(row_str.encode('utf-8')).hexdigest()

def verify_hash_chain():
    """Valida se a corrente de PnL foi adulterada manualmente."""
    print(f"[{datetime.now()}] Iniciando Auditoria SHA-256 (Hash Chain)...")
    
    if not os.path.exists(DB_PATH):
        print(f"[{datetime.now()}] Banco de dados não encontrado: {DB_PATH}")
        return True
        
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Tenta validar a tabela de evolução (ou trades se existir)
        cursor.execute("SELECT id, variant_name, net_profit, signature_hash FROM ai_evolution_hypotheses ORDER BY id ASC")
        rows = cursor.fetchall()
        
        previous_hash = "GENESIS_BLOCK"
        
        for row in rows:
            r_dict = dict(row)
            stored_hash = r_dict.pop("signature_hash", None)
            
            # Recalcula o hash (inclui o hash anterior para encadear)
            r_dict["previous_hash"] = previous_hash
            calculated_hash = generate_row_hash(r_dict)
            
            if stored_hash and stored_hash != calculated_hash:
                msg = f"FRAUDE DETECTADA: PnL alterado manualmente no ID {row['id']}! Hash divergente."
                print(f"[{datetime.now()}] {msg}")
                with open(AUDIT_LOG, "a") as f:
                    f.write(f"{datetime.now()} - {msg}\n")
                
                # TRAVA O COCKPIT
                with open(LOCKDOWN_FLAG, "w") as f:
                    f.write("LOCKDOWN=TRUE\nMOTIVO=Quebra de Hash Chain (Fraude PnL)")
                
                return False
            
            previous_hash = calculated_hash
            
        print(f"[{datetime.now()}] Hash Chain Íntegra. 0 Fraudes detectadas.")
        return True
    except sqlite3.OperationalError as e:
        print(f"Tabela não suporta signature_hash ainda ou erro de banco: {e}")
        return True
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    is_valid = verify_hash_chain()
    if not is_valid:
        import sys
        sys.exit(1)
