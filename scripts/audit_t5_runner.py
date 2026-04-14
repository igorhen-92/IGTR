import subprocess
import os

def run_audit():
    env = os.environ.copy()
    env["PYTHONPATH"] = "."
    env["DATABASE_URL"] = "postgresql+psycopg://igtr_user:igtr_password@localhost:5432/igtr_db"
    
    cmd = [
        "python", 
        "scripts/pipeline_runner.py", 
        "--pipeline", "ingest", 
        "--tickers", "PETR4", "INVALID_TICKER_X", "VALE3", 
        "--days", "1"
    ]
    
    print(f"Executing: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True, env=env)
    
    print("\n--- STDOUT ---")
    print(result.stdout)
    print("\n--- STDERR ---")
    print(result.stderr)

if __name__ == "__main__":
    run_audit()
