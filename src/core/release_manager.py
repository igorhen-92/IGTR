import os
import shutil
import hashlib
from datetime import datetime
import json
import time

class ReleaseManager:
    """Core framework for Dashboard Backup, Recovery and Rollout Pipeline (V7)"""
    def __init__(self):
        # Resolve path safely from current file execution context
        self.base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../dashboard/templates"))
        self.registry_file = os.path.join(self.base_dir, "release_registry.json")
        self.dash_file = os.path.join(self.base_dir, "app_v7.html")
        
        # Verify if template directory actually exists
        if not os.path.exists(self.base_dir):
            raise RuntimeError(f"[ReleaseManager] Critical Error: Template dir {self.base_dir} not found!")
            
        if not os.path.exists(self.registry_file):
            self._init_registry()

    def _init_registry(self):
        initial = {
            "current_baseline_hash": None,
            "candidate_hash": None,
            "baseline_date": None,
            "modules_status": {
                "release_center": "ACTIVE",
                "setup_viewer": "LOCKED",
                "labs": "LOCKED"
            },
            "snapshots": []
        }
        self._write(initial)

    def _read(self):
        with open(self.registry_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def _write(self, data):
        with open(self.registry_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    def get_hash(self, filepath):
        if not os.path.exists(filepath): return None
        return hashlib.md5(open(filepath, 'rb').read()).hexdigest()[:8]

    def create_snapshot(self, version_name="Auto-Snapshot", author="SYSTEM"):
        """Congela a baseline atual para possivel restore imediato"""
        if not os.path.exists(self.dash_file):
            return {"status": "ERROR", "message": "No V7 dashboard found to snapshot"}

        file_hash = self.get_hash(self.dash_file)
        snap_filename = f"app_v7_baseline_{file_hash}.html"
        snap_path = os.path.join(self.base_dir, snap_filename)
        
        # Perform exact physical file backup
        t0 = time.time()
        shutil.copy2(self.dash_file, snap_path)
        tf = time.time()
        
        reg = self._read()
        snap_record = {
            "version_name": version_name,
            "hash": file_hash,
            "timestamp": datetime.now().isoformat(),
            "author": author,
            "file": snap_filename
        }
        
        reg["snapshots"].append(snap_record)
        # Ao criar snapshot, por padrão ele AINDA NÃO É baseline promovida até explicitamente promovido
        
        # Mas para não quebrar compatibilidade, faremos a submissão de candidate.
        reg["candidate_hash"] = file_hash
        
        self._write(reg)
        return {"status": "OK", "snapshot": snap_record, "backup_ms": round((tf-t0)*1000, 2)}

    def promote(self, target_hash):
        """Promote a specific snapshot hash to become the Official Baseline"""
        reg = self._read()
        target = next((s for s in reg["snapshots"] if s["hash"] == target_hash), None)
        if not target: return {"status": "ERROR", "message": f"Hash {target_hash} not found in snapshots"}
        
        reg["current_baseline_hash"] = target["hash"]
        reg["baseline_date"] = target["timestamp"]
        self._write(reg)
        return {"status": "OK", "message": f"Promoted {target_hash} to Active Baseline."}

    def freeze_module(self, module_name):
        reg = self._read()
        if "modules_status" not in reg: reg["modules_status"] = {}
        reg["modules_status"][module_name] = "FROZEN"
        self._write(reg)
        return {"status": "OK", "message": f"Module {module_name} is now FROZEN"}

    def restore_baseline(self, target_hash=None):
        """Restore the frozen baseline to active production"""
        reg = self._read()
        
        if target_hash is None:
            # Fallback for current baseline
            target_hash = reg.get("current_baseline_hash")
            
        if not target_hash:
            return {"status": "ERROR", "message": "No baseline hash configured!"}
            
        target = next((s for s in reg["snapshots"] if s["hash"] == target_hash), None)
            
        if not target: return {"status": "ERROR", "message": f"Hash {target_hash} not found in history"}

        snap_path = os.path.join(self.base_dir, target["file"])
        if not os.path.exists(snap_path):
            return {"status": "ERROR", "message": "Snapshot file missing from physical disk"}

        # Rollback Físico Exato Real
        t0 = time.time()
        shutil.copy2(snap_path, self.dash_file)
        tf = time.time()
        
        # Reset current state to the restored hash explicitly
        reg["candidate_hash"] = target_hash
        self._write(reg)
        
        return {"status": "OK", "message": f"Restored forcefully to {target['hash']}", "time_taken_ms": round((tf-t0)*1000, 2)}

    def get_status(self):
        reg = self._read()
        try:
            current_hash = self.get_hash(self.dash_file)
        except:
            current_hash = "MISSING"
            
        baseline_hash = reg.get("current_baseline_hash", "NONE")
        
        return {
            "stable_baseline": baseline_hash,
            "candidate_hash": reg.get("candidate_hash", "NONE"),
            "current_ui_hash": current_hash,
            "modules_status": reg.get("modules_status", {}),
            "snapshots_available": len(reg.get("snapshots", [])),
            "history": reg.get("snapshots", []),
            "is_drifted": (current_hash != baseline_hash) if baseline_hash != "NONE" else False
        }
