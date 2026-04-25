import os
import glob

def clean_repository():
    print("=========================================================")
    print(" [INIT] INICIANDO REPO CLEANER (SPRINT EPSILON)")
    print("=========================================================")
    
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    
    # 1. Purgando *.resolved na raiz e nas pastas docs/
    resolved_patterns = [
        os.path.join(base_dir, "*.resolved"),
        os.path.join(base_dir, "docs", "*.resolved"),
        os.path.join(base_dir, "tests", "*.resolved")
    ]
    
    # 2. Purgando *.mock* espalhados que viciam testes (mantendo apenas em pastas restritas de teste se houvesse, mas expurgando globais)
    mock_patterns = [
        os.path.join(base_dir, "evidence", "*mock*.json"),
        os.path.join(base_dir, "evidence", "gemini_audit", "*mock*.json"),
        os.path.join(base_dir, "*.mock.json")
    ]
    
    patterns = resolved_patterns + mock_patterns
    deleted_count = 0
    
    for pattern in patterns:
        files = glob.glob(pattern)
        for filepath in files:
            try:
                os.remove(filepath)
                print(f"[PURGED] Deletado artefato morto: {os.path.basename(filepath)}")
                deleted_count += 1
            except Exception as e:
                print(f"[ERROR] Falha ao deletar {filepath}: {e}")
                
    print("=========================================================")
    print(f"[OK] HIGIENE INSTITUCIONAL CONCLUIDA. Total Removidos: {deleted_count}")
    print("=========================================================")

if __name__ == "__main__":
    clean_repository()
