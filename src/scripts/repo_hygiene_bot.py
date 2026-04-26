import os
import shutil
import logging
from datetime import datetime

logger = logging.getLogger("RepoHygieneBot")
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

class RepoHygieneBot:
    """
    Blueprint V2 - Repo Hygiene & Documentation Agent
    Scans the repository for dead code, mocks, and obsolete files, moving them to a quarantine directory.
    """
    
    def __init__(self, root_dir: str = "c:/Projetos/IGTR", quarantine_dir: str = "c:/Projetos/IGTR/src/.arquivados"):
        self.root_dir = root_dir
        self.quarantine_dir = quarantine_dir
        self.obsolete_patterns = [
            ".resolved", 
            "mock_", 
            "old_", 
            "backup_", 
            "temp_"
        ]
        
    def scan_and_quarantine(self) -> dict:
        logger.info(f"Iniciando scan de higiene no repositório: {self.root_dir}")
        
        if not os.path.exists(self.quarantine_dir):
            os.makedirs(self.quarantine_dir)
            
        quarantined_files = []
        
        for dirpath, dirnames, filenames in os.walk(self.root_dir):
            # Ignorar dirs indesejados
            if ".git" in dirpath or ".arquivados" in dirpath or "__pycache__" in dirpath or "node_modules" in dirpath:
                continue
                
            for filename in filenames:
                file_lower = filename.lower()
                is_obsolete = any(pattern in file_lower for pattern in self.obsolete_patterns)
                
                # Regra adicional para remover os overview.txt velhos espalhados
                if filename == "overview.txt" and "brain" not in dirpath.lower():
                    # We skip deleting overview.txt since it might belong to antigravity system, let's just stick to the patterns
                    pass
                
                if is_obsolete:
                    source_path = os.path.join(dirpath, filename)
                    dest_path = os.path.join(self.quarantine_dir, filename)
                    
                    # Se já existe no destino, adicionar timestamp
                    if os.path.exists(dest_path):
                        name, ext = os.path.splitext(filename)
                        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
                        dest_path = os.path.join(self.quarantine_dir, f"{name}_{timestamp}{ext}")
                        
                    try:
                        shutil.move(source_path, dest_path)
                        quarantined_files.append({
                            "original_path": source_path,
                            "quarantined_path": dest_path,
                            "reason": "Matched obsolete pattern"
                        })
                        logger.info(f"Arquivo Zumbi movido: {filename} -> Quarantine")
                    except Exception as e:
                        logger.error(f"Erro ao mover {source_path}: {e}")
                        
        # Geração do relatório de higiene
        report = {
            "timestamp": datetime.now().isoformat(),
            "scanned_directory": self.root_dir,
            "files_quarantined": len(quarantined_files),
            "details": quarantined_files
        }
        
        report_path = os.path.join(self.root_dir, "Docs", f"hygiene_report_{datetime.now().strftime('%Y%m%d')}.json")
        try:
            with open(report_path, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=4)
        except Exception as e:
            logger.warning(f"Could not write hygiene report: {e}")
            
        return report

if __name__ == "__main__":
    import json
    bot = RepoHygieneBot()
    res = bot.scan_and_quarantine()
    print(f"Hygiene Scan Complete. Files quarantined: {res['files_quarantined']}")
