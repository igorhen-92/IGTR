import pytest
import json
import os
from datetime import datetime

RUN_LOG_FILE = os.path.join(os.path.dirname(__file__), "pytest_run_log.json")
RESULTS_DIR = os.path.join(os.path.dirname(__file__), "test_results")

if not os.path.exists(RESULTS_DIR):
    os.makedirs(RESULTS_DIR)

run_session_data = {
    "run_id": datetime.now().strftime("%Y%m%d_%H%M%S"),
    "timestamp": datetime.now().isoformat(),
    "tests": []
}

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    
    if report.when == "call":
        test_data = {
            "nodeid": item.nodeid,
            "outcome": report.outcome,
            "duration": report.duration,
        }
        
        if report.failed:
            trace_path = os.path.join(RESULTS_DIR, f"{item.name}_trace.txt")
            with open(trace_path, "w") as f:
                f.write(report.longreprtext)
            test_data["trace_file"] = trace_path
            
        run_session_data["tests"].append(test_data)

def pytest_sessionfinish(session, exitstatus):
    run_session_data["exitstatus"] = int(exitstatus)
    # Append to run log
    history = []
    if os.path.exists(RUN_LOG_FILE):
        try:
            with open(RUN_LOG_FILE, "r") as f:
                history = json.load(f)
        except Exception:
            history = []
            
    history.append(run_session_data)
    
    # Keep only last 10 runs
    history = history[-10:]
    
    with open(RUN_LOG_FILE, "w") as f:
        json.dump(history, f, indent=4)
