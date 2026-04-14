import json
import os
from datetime import datetime

RUN_LOG_FILE = os.path.join(os.path.dirname(__file__), "..", "pytest_run_log.json")
REPORT_FILE = os.path.join(os.path.dirname(__file__), "..", "validation_report.md")

def generate_report():
    if not os.path.exists(RUN_LOG_FILE):
        print("No pytest run logs found to generate report.")
        return

    with open(RUN_LOG_FILE, "r") as f:
        history = json.load(f)

    if not history:
        return

    last_run = history[-1]
    
    total = len(last_run["tests"])
    passed = sum(1 for t in last_run["tests"] if t["outcome"] == "passed")
    failed = total - passed

    md = f"# IGTR Executive Validation Report\n\n"
    md += f"**Run ID:** {last_run['run_id']}\n"
    md += f"**Timestamp:** {last_run['timestamp']}\n"
    md += f"**Readiness Status:** {'APPROVED (GREEN)' if failed == 0 else 'REJECTED (RED)'}\n"
    md += f"\n## Summary\n"
    md += f"- **Total Tests:** {total}\n"
    md += f"- **Passed:** {passed}\n"
    md += f"- **Failed:** {failed}\n\n"
    
    md += "## Test Details\n"
    for t in last_run["tests"]:
        md += f"- `{t['nodeid']}`: **{t['outcome'].upper()}** ({t['duration']:.2f}s)\n"
        if t["outcome"] == "failed" and "trace_file" in t:
            md += f"  - Traceback dumped to: `{os.path.basename(t['trace_file'])}`\n"
    
    with open(REPORT_FILE, "w") as f:
        f.write(md)
        
    print(f"Validation report generated at {REPORT_FILE}")

if __name__ == "__main__":
    generate_report()
