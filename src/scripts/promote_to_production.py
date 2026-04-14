import os
import shutil
import time
from src.core.env_manager import EnvManager
from src.scripts.production_readiness_gate import run_readiness_checks

def promote():
    print("="*60)
    print("      [ IGTR DEPLOYMENT PROMOTER - HML -> PROD ]")
    print("="*60)
    
    # 1. Run the Gate
    is_ready = run_readiness_checks()
    
    if not is_ready:
        print("\n❌ DEPLOY ABORTADO: Gatilho de Readiness falhou.")
        return False
        
    # 2. Define Silos
    hml_silo = os.path.join(EnvManager.BASE_DIR, "src", "dashboard", "data", "hml")
    prod_silo = os.path.join(EnvManager.BASE_DIR, "src", "dashboard", "data", "prod")
    
    source_file = os.path.join(hml_silo, "setups_prod.json")
    target_file = os.path.join(prod_silo, "setups_prod.json")
    
    if not os.path.exists(source_file):
        print(f"❌ Erro: Artefatos de HML não encontrados em {source_file}")
        return False
        
    # 3. Perform Promotion with Backup
    print(f"\n🚀 Promovendo {source_file} para {target_file}...")
    
    try:
        os.makedirs(prod_silo, exist_ok=True)
        if os.path.exists(target_file):
            backup_file = target_file + f".bak_{int(time.time())}"
            shutil.copy2(target_file, backup_file)
            print(f"   📦 Backup de PROD criado: {os.path.basename(backup_file)}")
            
        shutil.copy2(source_file, target_file)
        print("   ✅ Promoção concluída com sucesso.")
        print("   ✅ O Dashboard em modo PROD agora refletirá os novos setups.")
        return True
    except Exception as e:
        print(f"   ❌ Falha física na promoção: {e}")
        return False

if __name__ == "__main__":
    promote()
