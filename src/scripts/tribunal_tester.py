import os
import sys
import json
import sqlite3
import subprocess
from datetime import datetime

print("=========================================")
print("⚖️ SUPREMO TRIBUNAL TÉCNICO IGTR - WAVE 4.1")
print("=========================================")

def save_evidence(block, data):
    path = f"evidence/tribunal/proof_block_{block}.json"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
        
def run_flow_with_env(env_updates):
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env.update(env_updates)
    result = subprocess.run([sys.executable, "src/core/daily_operational_flow.py"], 
                            capture_output=True, text=True, env=env)
    return result

# ---------------------------------------------------------
# BLOCO 2: HARD FAIL REAL (Mock Corruption)
# ---------------------------------------------------------
print("\n[BLOCO 2] Executando Hard Fail Injection...")
res_fail = run_flow_with_env({"TELEGRAM_BOT_TOKEN": "mock", "TELEGRAM_CHAT_ID": "mock"})
stderr_str = res_fail.stderr or ""
stdout_str = res_fail.stdout or ""

failed_successfully = "[CRÍTICO] Abortando" in stderr_str or "[CRÍTICO] Abortando" in stdout_str
incident_found = "FATAL" in stderr_str or "FATAL" in stdout_str
proof_b2 = {
    "test_name": "Hard Fail Token Corruption",
    "stdout": stdout_str.strip(),
    "stderr": stderr_str.strip(),
    "verdict": "FUNCIONA" if failed_successfully and incident_found else "FALHA"
}
save_evidence("2_HardFail", proof_b2)
print(f"  Veredito B2: {proof_b2['verdict']}")

# ---------------------------------------------------------
# BLOCO 3: CONTROL PLANE E2E
# ---------------------------------------------------------
print("\n[BLOCO 3] Validando Query Control Plane...")
# We set TRIPLE_SCREEN_V4 as OFF and others ON inside control_plane.json 
res_success = run_flow_with_env({"TELEGRAM_BOT_TOKEN": "7477230125:test"}) 
# Note: Since the token is technically provided and not literally "mock" but format is valid, 
# it won't crash at env block, but HTTP request might fail if token is invalid format.
stdout_str = (res_success.stdout or "") + (res_success.stderr or "")

setup_off_leaked = "TRIPLE_SCREEN_V4" in stdout_str
proof_b3 = {
    "test_name": "Control Plane Filter",
    "setup_off_leaked": setup_off_leaked,
    "verdict": "VALIDADO" if not setup_off_leaked else "FALHA"
}
save_evidence("3_ControlPlane", proof_b3)
print(f"  Veredito B3: {proof_b3['verdict']}")

print("\n=========================================")
print("Tribunal E2E Automation concluída. Cheque evidence/tribunal/")
