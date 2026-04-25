"""
IGTR SSOT Validator — V1.0 HARD REALITY
Validates Single Source of Truth compliance.
BLOQUEANTE: If SSOT is violated, system cannot proceed.
"""
import os
import glob
from datetime import datetime
from typing import Dict, List, Any


class SSOTValidator:
    """Valida integridade do SSOT institucional."""

    OFFICIAL_FILES = [
        "contracts_v2.py",
        "contracts.py",
        "contracts_v1.py",
        "institutional_contracts.py",
    ]

    FORBIDDEN_PATTERNS = [
        ".resolved",
        "/brain",
        "\\brain",
    ]

    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    @classmethod
    def validate(cls) -> Dict[str, Any]:
        """Executa validação completa do SSOT."""
        results = {
            "timestamp": datetime.now().isoformat(),
            "official_files": cls._check_official_files(),
            "resolved_check": cls._check_no_resolved(),
            "brain_source_check": cls._check_no_brain_source(),
            "governance_db_audit": cls._check_governance_dbs(),
            "version_check": cls._check_versioning(),
        }

        all_pass = all([
            results["official_files"]["status"] == "PASS",
            results["resolved_check"]["status"] == "PASS",
            results["brain_source_check"]["status"] == "PASS",
        ])

        results["overall_status"] = "COMPLIANT" if all_pass else "VIOLATION"
        results["blocker"] = not all_pass
        return results

    @classmethod
    def _check_official_files(cls) -> Dict:
        """Verifica existência dos 4 arquivos oficiais de contrato."""
        core_dir = os.path.join(cls.PROJECT_ROOT, "src", "core")
        found = []
        missing = []
        for f in cls.OFFICIAL_FILES:
            path = os.path.join(core_dir, f)
            if os.path.exists(path):
                found.append(f)
            else:
                missing.append(f)
        return {
            "status": "PASS" if len(missing) == 0 else "WARN",
            "found": found,
            "missing": missing,
            "total": len(cls.OFFICIAL_FILES),
        }

    @classmethod
    def _check_no_resolved(cls) -> Dict:
        """Verifica ausência total de arquivos .resolved."""
        resolved = glob.glob(os.path.join(cls.PROJECT_ROOT, "**", "*.resolved"), recursive=True)
        return {
            "status": "PASS" if len(resolved) == 0 else "VIOLATION",
            "found_count": len(resolved),
            "files": [os.path.relpath(f, cls.PROJECT_ROOT) for f in resolved[:10]],
        }

    @classmethod
    def _check_no_brain_source(cls) -> Dict:
        """Verifica que /brain não é usado como fonte de dados."""
        violations = []
        src_dir = os.path.join(cls.PROJECT_ROOT, "src")
        for root, dirs, files in os.walk(src_dir):
            for f in files:
                if not f.endswith(".py"):
                    continue
                filepath = os.path.join(root, f)
                try:
                    with open(filepath, "r", encoding="utf-8", errors="ignore") as fh:
                        content = fh.read()
                        for pattern in ["/brain", "\\brain"]:
                            if pattern in content and "# SSOT" not in content:
                                violations.append(os.path.relpath(filepath, cls.PROJECT_ROOT))
                                break
                except:
                    pass
        return {
            "status": "PASS" if len(violations) == 0 else "VIOLATION",
            "violations": violations[:10],
        }

    @classmethod
    def _check_governance_dbs(cls) -> Dict:
        """Audita arquivos .db soltos em governance/."""
        gov_dir = os.path.join(cls.PROJECT_ROOT, "governance")
        if not os.path.exists(gov_dir):
            return {"status": "WARN", "message": "governance/ não encontrado"}
        dbs = glob.glob(os.path.join(gov_dir, "**", "*.db"), recursive=True)
        return {
            "status": "WARN" if len(dbs) > 1 else "PASS",
            "db_count": len(dbs),
            "files": [os.path.relpath(f, cls.PROJECT_ROOT) for f in dbs],
            "recommendation": "Consolidar em único DB institucional" if len(dbs) > 1 else "OK",
        }

    @classmethod
    def _check_versioning(cls) -> Dict:
        """Verifica versionamento correto dos contratos."""
        core_dir = os.path.join(cls.PROJECT_ROOT, "src", "core")
        versions_found = []
        for f in cls.OFFICIAL_FILES:
            path = os.path.join(core_dir, f)
            if os.path.exists(path):
                try:
                    with open(path, "r", encoding="utf-8") as fh:
                        content = fh.read()
                        if "engine_version" in content:
                            import re
                            match = re.search(r'engine_version.*?=.*?"([^"]+)"', content)
                            if match:
                                versions_found.append({"file": f, "version": match.group(1)})
                except:
                    pass
        return {
            "status": "PASS" if versions_found else "WARN",
            "versions": versions_found,
        }


if __name__ == "__main__":
    import json
    result = SSOTValidator.validate()
    print(json.dumps(result, indent=2, ensure_ascii=False))
