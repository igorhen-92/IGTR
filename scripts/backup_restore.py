import os, shutil, zipfile, hashlib
from datetime import datetime

# IGTR Institutional Backup & Restore
PATHS_TO_BACKUP = [
    "src/dashboard/data/prod",
    "src/dashboard/data/hml",
    "../.gemini/antigravity/brain",
    "../.gemini/antigravity/reports" # Exemplo de rotas de relatórios
]

BACKUP_ROOT = "backups/institutional"

def get_hash(file_path):
    hasher = hashlib.md5()
    with open(file_path, 'rb') as f:
        buf = f.read()
        hasher.update(buf)
    return hasher.hexdigest()

def run_backup():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(BACKUP_ROOT, f"IGTR_Backup_{timestamp}.zip")
    os.makedirs(BACKUP_ROOT, exist_ok=True)
    
    with zipfile.ZipFile(backup_path, 'w') as zipf:
        for path in PATHS_TO_BACKUP:
            abs_path = os.path.abspath(path)
            if os.path.exists(abs_path):
                for root, dirs, files in os.walk(abs_path):
                    for file in files:
                        file_full_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_full_path, os.path.dirname(abs_path))
                        zipf.write(file_full_path, arcname)
                        
    print(f"✅ Backup concluído: {backup_path}")
    return backup_path

def run_restore(zip_path):
    if not os.path.exists(zip_path):
        print(f"❌ Backup não encontrado: {zip_path}")
        return
    
    with zipfile.ZipFile(zip_path, 'r') as zipf:
        zipf.extractall(".")
    print(f"✅ Restore concluído a partir de: {zip_path}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        if sys.argv[1] == "--backup":
            run_backup()
        elif sys.argv[1] == "--restore" and len(sys.argv) > 2:
            run_restore(sys.argv[2])
        else:
            print("Uso: python backup_restore.py [--backup | --restore <path>]")
