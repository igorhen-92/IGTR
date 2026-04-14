import sqlite3
import os
import json

db_path = "igtr_sovereign.db"
results = {}

if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [r[0] for r in cursor.fetchall()]
    results["tables"] = tables
    
    table_info = {}
    for t in tables:
        try:
            cursor.execute(f"PRAGMA table_info({t})")
            cols = [c[1] for c in cursor.fetchall()]
            ts_cols = [c for c in cols if any(x in c.lower() for x in ['time', 'date', 'ts', 'momento'])]
            
            if ts_cols:
                ts_col = ts_cols[0]
                cursor.execute(f"SELECT MIN({ts_col}), MAX({ts_col}), COUNT(*) FROM {t}")
                res = cursor.fetchone()
                table_info[t] = {"min": res[0], "max": res[1], "count": res[2], "ts_col": ts_col}
            else:
                cursor.execute(f"SELECT COUNT(*) FROM {t}")
                table_info[t] = {"count": cursor.fetchone()[0]}
        except Exception as e:
            table_info[t] = {"error": str(e)}
    results["table_info"] = table_info
    conn.close()
else:
    results["error"] = "DB not found"

print(json.dumps(results, indent=4))
