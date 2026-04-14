import sqlite3
import os
import json

def forensic_report():
    report = {}
    
    # Check databases
    # Normalize paths based on the active document location hint
    dbs = ['governance/audit_trail.db', 'market_data_v2.db']
    report['databases'] = {}
    for db in dbs:
        if os.path.exists(db):
            conn = sqlite3.connect(db)
            try:
                # Use raw strings or join to avoid powershell interpretation issues in the script itself if possible
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                tables = [r[0] for r in cursor.fetchall()]
                
                counts = {}
                for t in tables:
                    try:
                        cursor.execute(f"SELECT COUNT(*) FROM {t}")
                        counts[t] = cursor.fetchone()[0]
                    except:
                        counts[t] = "Error"
                
                report['databases'][db] = {
                    "status": "Found",
                    "tables": tables,
                    "counts": counts
                }
            except Exception as e:
                report['databases'][db] = {"status": "Error", "message": str(e)}
            conn.close()
        else:
            report['databases'][db] = {"status": "Not Found"}
            
    # Check for expected artifacts (Root & Evidence)
    expected = [
        "WAVE_3_5_MASTER_EVIDENCE_REAL_ONLY.json",
        "ALL_TRADES_REAL_VALIDATION_MASTER.json",
        "WAVE_3_5_MASTER_EVIDENCE_SUMMARY.md",
        "ALL_TRADES_SUMMARY_BY_SETUP.md",
        "evidence/risk/institutional_stress_report_V3_5_REAL.json",
        "evidence/risk/real_kill_switch_event_V3_5_REAL.json"
    ]
    report['artifacts'] = {}
    for f in expected:
        report['artifacts'][f] = "Found" if os.path.exists(f) else "Not Found"
        
    # Write report to disk for persistence
    with open('tmp_forensic_report.json', 'w') as f:
        json.dump(report, f, indent=4)
    
    print("Forensic report generated: tmp_forensic_report.json")

if __name__ == "__main__":
    forensic_report()
