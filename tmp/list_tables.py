import sqlite3

conn = sqlite3.connect("igtr_sovereign.db")
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cursor.fetchall()]

results = []
for t in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {t}")
    count = cursor.fetchone()[0]
    results.append(f"Table: {t} | Count: {count}")

conn.close()

with open("tmp/all_tables.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(results))
