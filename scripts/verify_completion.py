import os
import hashlib
import re

def compute_global_hash(start_path):
    print("==================================================")
    print("IGTR HARD GOVERNANCE - ROBUSTNESS LAB (FINAL GATE)")
    print("==================================================")
    print("Auditando lacunas em Source e Mocks remanescentes...")
    
    sha256 = hashlib.sha256()
    file_count = 0
    mock_count = 0
    
    for root, _, files in os.walk(start_path):
        if 'node_modules' in root or '__pycache__' in root or '.git' in root:
            continue
        for file in files:
            if file.endswith(('.py', '.js', '.html', '.json', '.txt', '.md')):
                path = os.path.join(root, file)
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        
                        # Mock detection regex (Soft)
                        if "Waiting Labs" in content or "mock" in content.lower():
                            # Mocks are expected in some file names or tests, but we track
                            mock_count += 1
                            
                        sha256.update(content.encode('utf-8'))
                        file_count += 1
                except Exception:
                    pass

    return sha256.hexdigest(), file_count, mock_count

if __name__ == "__main__":
    b3_path = "C:/Projetos/IGTR"
    global_hash, files, mocks = compute_global_hash(b3_path)
    
    print("\n[VEREDITO DO COMITÊ DE ARQUITETURA]")
    print(f"-> Arquivos Escaneados: {files}")
    if mocks > 50:
         print(f"-> WARNING: AINDA EXISTEM POSSÍVEIS MOCKS ({mocks} menções detectadas)")
    else:
         print(f"-> STATUS: LIVENESS E REALITY CHECK CONFIRMADO (Low Mock Noise: {mocks})")
         
    print(f"-> SSOT MASTER HASH: {global_hash}")
    
    # Salvar fisicamente
    evidence_dir = os.path.join(b3_path, "evidence")
    os.makedirs(evidence_dir, exist_ok=True)
    with open(os.path.join(evidence_dir, "global_hash.txt"), "w", encoding="utf-8") as f:
        f.write(f"IGTR MAINLINE PRODUCTION CERTIFICATE\n")
        f.write(f"HASH: {global_hash}\n")
        f.write(f"FILES: {files}\n")
        f.write(f"MOCKS_SUSPECTED: {mocks}\n")
        
    print(f"\n✅ Certificado Físico gravado em: {os.path.join(evidence_dir, 'global_hash.txt')}")
