import os
import json
import hashlib
from datetime import datetime

class SSOTVersionManager:
    """
    Rastreador Material Soberano de Single Source of Truth (SSOT).
    (Diretiva Institucional V14 - Hard Governance)
    Garante o log assinado em /IGTR/versions/
    """
    def __init__(self, root_dir="C:/Projetos/IGTR"):
        self.root_dir = root_dir
        self.versions_dir = os.path.join(root_dir, "versions")
        self.ssot_docs = [
            "task_principal.txt",
            "historico_execucao.txt",
            "implementation_plan.md",
            "walkthrough.md"
        ]
        os.makedirs(self.versions_dir, exist_ok=True)
        
    def _hash_content(self, content: str) -> str:
        return hashlib.sha256(content.encode('utf-8')).hexdigest()
        
    def execute_snapshot(self):
        print(f"[{datetime.now()}] Iniciando Rastreamento SSOT (Hard Governance)")
        manifest = []
        for doc in self.ssot_docs:
            doc_path = os.path.join(self.root_dir, doc)
            doc_vdir = os.path.join(self.versions_dir, doc.split('.')[0])
            os.makedirs(doc_vdir, exist_ok=True)
            
            if not os.path.exists(doc_path):
                print(f"  [ERRO] Arquivo SSOT ausente: {doc}")
                continue
                
            with open(doc_path, "r", encoding="utf-8") as f:
                content = f.read()
                
            chash = self._hash_content(content)
            
            # Conta os existentes para a vXXXX
            existing = [f for f in os.listdir(doc_vdir) if f.endswith('.json')]
            v_num = len(existing) + 1
            v_name = f"v{v_num:03d}.json"
            
            payload = {
                "doc_type": doc,
                "version": v_name,
                "timestamp": datetime.now().isoformat(),
                "hash_integridade": chash,
                "content": content
            }
            
            out_file = os.path.join(doc_vdir, v_name)
            with open(out_file, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=4, ensure_ascii=False)
                
            print(f"  [SUCESSO] Versionado {doc} -> {v_name} ({chash[:12]})")
            manifest.append({"doc": doc, "version": v_name, "hash": chash})
            
        return manifest

if __name__ == "__main__":
    man = SSOTVersionManager()
    man.execute_snapshot()
