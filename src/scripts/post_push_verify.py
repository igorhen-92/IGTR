import os, psycopg2
from dotenv import load_dotenv

load_dotenv('.env')
conn = psycopg2.connect(os.getenv('DATABASE_URL'))
cur = conn.cursor()

print("=== POST-PUSH VERIFICATION ===")

cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'ingest_runs' ORDER BY ordinal_position")
print(f"Schema ingest_runs: {[c[0] for c in cur.fetchall()]}")

cur.execute("SELECT id, provider_id, status, provider_priority FROM ingest_runs ORDER BY id DESC LIMIT 3")
print("TAIL ingest_runs:")
for r in cur.fetchall():
    print(f"  {r}")

cur.execute("SELECT MAX(time) FROM market_bars")
print(f"MAX time market_bars: {cur.fetchone()[0]}")

cur.execute("SELECT COUNT(*) FROM market_bars")
print(f"COUNT market_bars: {cur.fetchone()[0]}")

cur.close()
conn.close()
print("=== DONE ===")
