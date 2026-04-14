import sqlite3
import glob

results = []
for db in glob.glob("*.db") + glob.glob("governance/*.db"):
    try:
        conn = sqlite3.connect(db)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [r[0] for r in cursor.fetchall()]
        results.append(f"\n--- DB: {db} ---")
        for t in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {t}")
            count = cursor.fetchone()[0]
            if count > 0:
                results.append(f"{t}: {count} rows")
        conn.close()
    except Exception as e:
        results.append(f"Error on {db}: {e}")

with open("tmp/all_dbs_tables.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(results))
