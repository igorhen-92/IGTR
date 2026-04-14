import sqlite3
import os
import json
from datetime import datetime

DB_PATH = "igtr_sovereign.db"
START_DATE = "2024-04-03 00:00:00"
END_DATE = "2026-04-03 23:59:59"
OUTPUT_DIR = "evidence/saneamento_probatorio"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "WAVE_3_5_SOURCE_OF_TRUTH.json")

def dict_factory(cursor, row):
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d

def extract_source_of_truth():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    if not os.path.exists(DB_PATH):
        print(json.dumps({"error": f"Sovereign DB not found at {DB_PATH}"}))
        return

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = dict_factory
    cursor = conn.cursor()
    
    # Identify the time column for signals_v2 table
    cursor.execute("PRAGMA table_info(signals_v2)")
    cols = [c["name"] for c in cursor.fetchall()]
    ts_col = "updated_at" if "updated_at" in cols else "timestamp" if "timestamp" in cols else "created_at"
    
    # Query all signals within the 2-year window (D-1)
    query = f"""
        SELECT * FROM signals_v2
        WHERE {ts_col} >= ? AND {ts_col} <= ?
        ORDER BY {ts_col} ASC
    """
    
    cursor.execute(query, (START_DATE, END_DATE))
    signals = cursor.fetchall()
    
    # Filter for real B3 items only (no mocks) if specific columns exist
    real_signals = []
    skipped = 0
    for s in signals:
        is_mock = str(s.get("mock_flag", "")).lower() == "true" or str(s.get("asset", "")).endswith("_MOCK")
        is_synthetic = "synthetic" in str(s).lower()
        
        if is_mock or is_synthetic:
            skipped += 1
            continue
            
        real_signals.append(s)

    conn.close()
    
    output_data = {
        "metadata": {
            "mandate": "Wave 3.5 Institutional Closure - Block 2",
            "extraction_timestamp": datetime.now().isoformat(),
            "window_start": START_DATE,
            "window_end": END_DATE,
            "total_signals_extracted": len(real_signals),
            "skipped_mocks": skipped,
            "source": DB_PATH
        },
        "data": real_signals
    }
    
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=4, ensure_ascii=False)
        
    print(json.dumps(output_data["metadata"], indent=4))

if __name__ == "__main__":
    extract_source_of_truth()
