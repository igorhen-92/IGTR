import sqlite3

conn = sqlite3.connect("igtr_sovereign.db")
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cursor.fetchall()]

results = []
for t in tables:
    try:
        cursor.execute(f"PRAGMA table_info({t})")
        cols = [c[1] for c in cursor.fetchall()]
        ts_cols = [c for c in cols if any(x in c.lower() for x in ['time', 'date', 'ts', 'momento', 'created_at', 'updated_at'])]
        
        if ts_cols:
            ts_col = ts_cols[0]
            cursor.execute(f"SELECT COUNT(*) FROM {t} WHERE {ts_col} >= '2024-04-03' AND {ts_col} <= '2026-04-03'")
            count = cursor.fetchone()[0]
            if count > 0:
                results.append(f"FOUND TARGET TABLE: {t} with {count} records in window. time_col={ts_col}")
    except Exception as e:
        pass
conn.close()

with open("tmp/table_results.txt", "w") as f:
    f.write("\n".join(results))
