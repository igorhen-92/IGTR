import os
import glob
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("RepoCleaner")

class RepoHygieneManager:
    """
    Roteiro Institucional de Freshness Automático (Contrato 25_REPO_HYGIENE).
    Elimina artefatos legados, caches e arquivos de sincronização (.resolved)
    para impedir contaminação do Run/Backtesting Engine.
    """
    def __init__(self, target_root="C:\\Projetos\\IGTR"):
        self.target_root = target_root
        
    def sweep_resolved_caches(self):
        """Deleta qualquer arquivo *.resolved e logs sintéticos orfãos."""
        patterns = [
            "**/*.resolved",
            "evidence/**/*_mocked.json",
            "**/*.log_mock"
        ]
        
        destroyed = 0
        for pat in patterns:
            targets = glob.glob(os.path.join(self.target_root, pat), recursive=True)
            for file_path in targets:
                try:
                    os.remove(file_path)
                    logger.info(f"[Higiene] ELIMINADO Orphan: {file_path}")
                    destroyed += 1
                except Exception as e:
                    logger.error(f"[Higiene] Erro removendo {file_path}: {e}")
                    
        logger.info(f"Ciclo RepoCleaner Completo. {destroyed} artefatos eliminados do DB local.")
        return destroyed

if __name__ == "__main__":
    manager = RepoHygieneManager()
    manager.sweep_resolved_caches()
