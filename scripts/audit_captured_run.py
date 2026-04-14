import subprocess
import os
import sys

def run_and_save():
    # Caminho absoluto para evitar erros
    base_dir = r"c:\Users\igorh\OneDrive\Documentos\IGTR"
    python_exe = os.path.join(base_dir, ".venv", "Scripts", "python.exe")
    runner_script = os.path.join(base_dir, "scripts", "pipeline_runner.py")
    output_file = os.path.join(base_dir, "scripts", "audit_full_proof.log")
    
    env = os.environ.copy()
    env["PYTHONPATH"] = base_dir
    env["DATABASE_URL"] = "postgresql+psycopg://igtr_user:igtr_password@localhost:5432/igtr_db"

    cmd = [
        python_exe,
        runner_script,
        "--pipeline", "ingest",
        "--tickers", "PETR4", "INVALID_TICKER_X", "VALE3",
        "--days", "1"
    ]

    print(f"Running command and saving to {output_file}...")
    
    with open(output_file, "w", encoding="utf-8") as f:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            env=env,
            text=True
        )
        for line in process.stdout:
            sys.stdout.write(line)
            f.write(line)
        process.wait()

    print(f"\nExecution finished with code {process.returncode}")

if __name__ == "__main__":
    run_and_save()
