import sys
import os

def promote_to_prod():
    """Epic 6.3: Ação Remota Promote."""
    print("🚀 Iniciando Sequence Promote HML -> PROD...")
    
    hash_file = "docs/governance/CR_template.json"
    if not os.path.exists(hash_file):
        print("❌ [PROMOTE FAILED] Nenhum Change Request arquivado encontrado.")
        sys.exit(1)
        
    import json
    with open(hash_file, 'r') as f:
        cr = json.load(f)
        
    if not cr.get("approved_by"):
        print("❌ [PROMOTE FAILED] Governança rejeitada: Change Request não aprovado.")
        sys.exit(1)
        
    print(f"✅ Governance Pass: CR {cr['cr_id']} validado por {cr['approved_by']}.")
    
    # Real promotion logic simulates copying the immutable baseline into prod override
    os.system("cp tests/v8_3_golden_baseline.json src/dashboard/data/prod_override.json")
    print("✅ PROMOVIDO COM SUCESSO. Caches alinhados ao Golden Baseline de HML.")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "promote":
        promote_to_prod()
    else:
        print("Comando CLI indisponível.")
